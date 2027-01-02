"""Oasis street trades. Surveyed locations, Z up, outward along +Y."""
from math import atan2, cos, sin, pi, tau, dist, ceil
from random import Random
import json
import shapely as sh
from shapely.geometry import shape, Point, Polygon
from mesh import Frame, shade
from trades_stock import rod, disk, rim, leaf, jug, seat, box

KINDS = {'rug','rug_b','rug_g','sr_spice','awning','awning_g','awning_b',
         'st_spice','st_fruit','st_cloth','st_pickle','st_lamp'}
KINDS.update(f'{name}_{i}' for name in ('awl','aws') for i in range(8))
wood, dark, palm, reed, linen = '815432','5a4030','aa8252','cdab72','ead6aa'
turq, clay, copper, indigo = '417978','b7653d','c8814e','40576c'
dyes=['a24c35','b0743f','637369','994b40','648389','87412d','b08a49','996635']
spice=['c74023','e5981e','92382b','a99a52','e5b445','824730']
_layout=[]
_link={}
_goods=set()
_blocks=[]
_stands=[]
_road=None


def setup(D):
    def data(name):return json.loads((D/'地图'/name).read_bytes())
    global _road
    _layout[:]=[m for m in data('街上的造型.json')['东西'] if m['名字'] in ('棕榈枝棚','香料席子')]
    _road=sh.union_all([shape(v['geometry']).buffer(0) for v in data('路面.geojson')['features'] if '柏油' in v['properties']['material']])
    sh.prepare(_road)
    _link.clear()
    _stands.clear()
    _goods.clear()
    levels={k:r for k,*r in data('房子高度.json')['房子']}
    houses=data('房子.geojson')['features']
    shapes=[shape(v['geometry']) for v in houses]
    tree=sh.STRtree(shapes)
    _blocks[:]=[Polygon(v['边']) for v in _layout if v['名字']=='香料席子']
    for item in data('小物件.geojson')['features']:
        p=item['properties']
        xy=tuple(item['geometry']['coordinates'])
        pt=Point(xy)
        kind=p['kind']
        if kind not in KINDS:
            if kind in ('gdoor','bstep','lamp','bench','cgate_w1','cgate_w2','barrel','pot','sacks','basket','palm','crate'):
                _blocks.append(pt.buffer(.97 if kind=='gdoor' else .5))
            continue
        i=tree.nearest(pt)
        if not kind.startswith('aw') and kind!='sr_spice':
            if p.get('scale',1)>.8:
                t=Frame(*xy,0,p['angle'])
                a,b=(1.073,.344) if kind.startswith('rug') else (1.587,1.123)
                _stands.append(Polygon([t.at(a*i,b*j)[:2] for i,j in ((1,1),(-1,1),(-1,-1),(1,-1))]))
            _blocks.append(pt.buffer(.887 if p.get('scale',1)<.8 else 1.43))
            if pt.distance(shapes[i])<1.65:_goods.add(houses[i]['properties']['id'])
            continue
        if pt.distance(shapes[i])>1.74:continue
        hp=houses[i]['properties']
        k=hp['id']
        # Flat returns sometimes have an awning on the second (side) entrance.
        geom=sh.orient_polygons(shapes[i],exterior_cw=True)
        edges=[]
        for part in sh.get_parts(geom):
            points=list(part.exterior.coords)
            for a,b in zip(points,points[1:]):
                if dist(a,b)<1.49:continue
                angle=atan2(b[1]-a[1],b[0]-a[0])
                edge=sh.LineString([a,b])
                edges.append((pt.distance(edge)+abs(sin(angle-p['angle']))*.564,angle,edge))
        if not edges:continue
        _,ang,edge=min(edges,key=lambda r:r[0])
        w=min(edge.length-.157,(3.5 if kind.startswith('aws_') else 5.)*p.get('scale',1))
        u=max(w*.5+.07,min(edge.project(pt),edge.length-w*.5-.07))
        f=Frame(*edge.interpolate(u).coords[0],levels[k][0],ang,'Props')
        door=hp.get('door') or (f.x,f.y)
        dx=(door[0]-f.x)*f.c+(door[1]-f.y)*f.s
        _link[xy]=(f,w,dx,hp)


def ground(f,x,y,z,a=0):
    return f.sub(x,y,z(*f.at(x,y)[:2])-f.h,a)


def pole(t,x,y,top,r=.048,foot=-.22):
    t.rod((x,y,foot),(x,y,top),r*1.223,wood,r,7)
    for i in range(2):disk(t,x,y,top-.188+.058*i,r*1.215,.047,reed,7)


def fronds(f,w,d,base,key,market=False):
    # Sections of dried palm split up the light, with gaps between battens.
    rng=Random(key)
    n=round(w/(.229 if market else .156))
    h=base
    for j in range(n):
        x=w*((j+.5)/n-.5)
        width=w/n*rng.uniform(.49,.95)
        if rng.random()<.074:continue
        ends=[-d/2+rng.uniform(-.046,.092),d/2+rng.uniform(-.078,.088)]
        c=shade(palm,.791+rng.random()*.51)
        layers=5 if market else 2
        def at(i,s):
            u=i/layers
            return (x+width*s+.045*sin(j+u*6),ends[0]*(1-u)+ends[1]*u,h+.041*sin(j+3.1*u)+.037*s)
        for i in range(layers):
            f.q(at(i,-.5),at(i,.5),at(i+1,.5),at(i+1,-.5),shade(c,.93+.081*sin(i*4.2)))
            if market and j%2:
                rod(f,at(i,0.),at(i+1,0.),.019,wood,4)
    if market:
        for i in range(18):
            x=rng.uniform(-w/2+.238,w/2-.238)
            y=rng.uniform(-d/2+.5,d/2-.5)
            s=rng.choice([-1,1])
            for a in range(5):
                u=y-.437+.192*a
                f.tri((x,u,h+.042),(x+.012,u+.15,h+.052),(x+.221*s,u+.194,h-.137),shade(palm,.8+.071*a))
    if key%3==1 or (market and key%2):
        t=f.sub(w*.135*cos(key),.08*d*sin(key),h+.076,.077)
        fabric(t,min(1.532,w*.53),min(2.67,d*.82),0,-.024,key,True)


def fabric(t,w,d,high,low,key,patch=False,striped=False):
    count=max(3,round(w/.541))
    rng=Random(key)
    cloth=shade(['d4ba81','c89c53','af6845','d4c197','b79669'][key%5],rng.uniform(.846,1.122))
    def pv(i,j):
        u=j/4
        return (w*(i/count-.5),d*(u-.5),
                high*(1-u)+low*u-(.065 if patch else .184)*sin(pi*u)+.023*sin(i*2.21+u))
    for j in range(count):
        c=('c75137' if j%2 else linen) if striped else shade(cloth,.95+.061*cos(4*j))
        for i in range(4):
            t.q(pv(j,i),pv(j+1,i),pv(j+1,i+1),pv(j,i+1),c)
        if not patch:
            a,b=pv(j,4),pv(j+1,4)
            drop=rng.uniform(.093,.154)
            t.q(a,b,(b[0],b[1]+.019,b[2]-drop),(a[0],a[1]+.012,a[2]-drop*.873),shade(c,.901))
        if j==0 or j==count-1:
            k=0 if j==0 else count
            for i in range(4):rod(t,pv(k,i),pv(k,i+1),.013,reed,4)


def canopy(f,w,d,key,bottom,top,z):
    h=bottom+.088+.116*(.5+.5*sin(3.113*key))
    for s in [-1,1]:
        x=s*(w/2-.28)
        rod(f,(x,-d/2,h),(x,d/2,h),.085,wood,7)
        for q in [-1,1]:
            y=q*(d/2-.18)
            x=s*(w/2-.28)
            # Move the support along its bearer if a carpet stand or a
            # narrow stall sits under the corner. Keep the surveyed eaves.
            for step in range(15):
                test=x-s*.144*step
                pt=Point(f.at(test,y)[:2])
                if all(not pad.intersects(pt) for pad in _stands):break
            x=test
            pole(f,x,y,h+.118,.076,z(*f.at(x,y)[:2])-f.h-.11)
            rod(f,(x,y,h-.701),(x,y-.676*q,h),.044,wood)
            rod(f,(x,y,h-.786),(x-.772*s,y,h+.088),.046,wood)
    for j in range(5):
        y=(j-2)*(d/4-.114)
        rod(f,(-w/2,y,h+.127),(w/2,y,h+.127),.062,dark,6)
    for j in range(1,4):
        x=w*(j/4-.5)
        rod(f,(x,-d/2,h+.038),(x,d/2,h+.038),.046,wood)
    fronds(f,w,d,min(top-.125,h+.211),key,True)


def tray(t,r,var,seed):
    t.rod((0,0,0),(0,0,.086),r*.894,palm,r,16)
    disk(t,0,0,.069,r*1.016,.028,reed,16)
    disk(t,0,0,.097,r*.899,.012,spice[var],16)
    rng=Random(seed)
    if var in (0,2):
        for i in range(16):
            a=i*2.4
            d=.651*r*(i/16)**.5
            u=t.sub(d*cos(a),d*sin(a),.111,rng.random()*tau)
            c=['af331f','df5121','892d1f'][i%3]
            u.rod((-.041,0,.009),(.019,0,.013),.018,c,.015,5)
            u.rod((.019,0,.013),(.066,.021,.008),.015,c,.003,5)
            rod(u,(-.041,0,.012),(-.061,-.009,.021),.005,'5d6339',4)
    else:
        for i in range(22):
            a=i*2.401
            d=.805*r*(i/22)**.5
            x,y=d*cos(a),d*sin(a)
            t.tri((x-.021,y,.11),(x+.019,y,.111),(x+.018,y+.021,.126),shade(spice[var],rng.uniform(.72,1.364)))


def spice_mat(f,w,d,k,z):
    # Warp the reed mat with the local pavement. The trays stay level.
    def pt(x,y,h):return x,y,z(*f.at(x,y)[:2])-f.h+h
    n=23
    for i in range(n):
        y=d*(i/n-.5)
        for j in range(6):
            x=w*(j/6-.5)
            u=x+w/6
            v=y+d/n
            f.q(pt(x,y,.023),pt(u,y,.023),pt(u,v,.023),pt(x,v,.023),shade(reed,.806+.121*sin(2*i+k)+.039*cos(j)))
    for s in [-1,1]:
        for i in range(3):
            x=s*(w*.5-.17-.045*i)
            rod(f,pt(x,-d*.5,.029),pt(x,d*.5,.029),.017,wood if i==1 else linen,4)
        for i in range(12):
            y=d*(i/12-.451)
            rod(f,pt(s*w*.49,y,.029),pt(s*w*.511,y+.009,.012),.014,palm,4)
    count=3 if k%3 else 4
    for i in range(count):
        x=(i-(count-1)/2)*(w-.412)/count
        y=.201*sin(i*2.75+k)
        t=ground(f,x,y,z).sub(0,0,.028)
        tray(t,.281+.047*cos(k+2.3*i),(i+2*k)%6,k*7+i)
    q=ground(f,-1.309,.4,z)
    if k%4==0:
        jug(q,.572,.168,clay)
        rim(q,.108,0,.346,.104,clay,.021,9,True)
    else:
        q.ball(0,0,.087,.234,dyes[k%8],.834,.354,8)
        q.ball(0,0,.139,.177,shade(dyes[k%8],1.21),.863,.169,7)


def street(z):
    totals={}
    for i,v in enumerate(_layout):
        a,b,c,d=v['边']
        x,y=(a[0]+c[0])/2,(a[1]+c[1])/2
        f=Frame(x,y,z(x,y),atan2(b[1]-a[1],b[0]-a[0]),'Props')
        w,h=dist(a,b),dist(b,c)
        typ=v['名字']
        if typ=='棕榈枝棚':canopy(f,w,h,i,v['底'],v['顶'],z)
        else:spice_mat(f,w,h,i,z)
        totals[typ]=totals.get(typ,0)+1
    return totals

def carpet(f,w,h,k,colour):
    # Wool warp, stepped central medallions, alternating short tassels.
    c=shade(colour,.78+.134*sin(k))
    contrast=[linen,'cb9259','e2b978'][k%3]
    accent=indigo if colour!=indigo else 'a04b35'
    t=f.sub(0,0,2.214-h)
    def panel(x,y,z,l,r,dye):
        t.q((x-l,y,z-r),(x+l,y,z-r),(x+l,y,z+r),(x-l,y,z+r),dye)
    panel(0,0,h/2,w/2,h/2,c)
    panel(0,.005,h/2,w*.469,h*.471,contrast)
    panel(0,.008,h/2,w*.438,h*.441,colour)
    panel(0,.012,h/2,w*.357,h*.388,c)
    for s in [-1,1]:
        for i in range(13):
            z=h*(.092+i*.068)
            panel(w*.402*s,.013,z,w*.031,h*.021,accent if i%2 else contrast)
    for i in range(3):
        z=h*(.252+.247*i)
        for j in range(-3,4):
            dx=4-abs(j)
            panel(0,.015,z+h*.034*j,w*.051*dx,h*.0172,contrast)
            if dx>1:panel(0,.018,z+h*.034*j,w*.043*(dx-1),h*.0174,accent)
        panel(0,.021,z,w*.057,h*.032,colour)
    for j in range(19):
        x=w*(j/18-.5)
        t.tri((x-.013,0,.006),(x+.013,0,.006),(x+.011*sin(j),0,-.082+.023*cos(j+k)),linen)
    for s in (-1,1):
        x=s*(w*.5+.062)
        pole(f,x,0,2.312,.034)
        foot=.22 if w>.85 else .119
        rod(f,(x,-foot,.029),(x,foot,.029),.039,dark)
    rod(f,(-w*.5-.119,0,2.222),(w*.5+.119,0,2.222),.035,dark)
    for i in range(6):
        x=w*(i/5-.5)*.941
        rod(f,(x,.019,2.162),(x,.019,2.252),.015,reed,5)


def archway(t,w,d,dx,c):
    # A pair of earth arches; keep the door centred on an open span.
    u=w*.5-.176
    centre=-1.09 if dx>=0 else 1.09
    spans=[-u,centre,u] if min(u-abs(centre),abs(dx-centre))>1.015 else [-u,u]
    for x in spans:
        t.b(x,d,1.226,.35,.428,3.061,c,True)
        t.b(x,d,.153,.409,.466,.49,shade(c,.917))
        t.b(x,d,1.887,.422,.497,.161,shade(c,1.045))
    t.b(0,d*.5,3.051,w,d+.068,.203,c)
    for i in range(ceil(w/.381)):
        x=-w/2+(i+.5)*w/ceil(w/.381)
        rod(t,(x,0,2.929),(x,d+.222,2.929),.066,wood,6)
    for a,b in zip(spans,spans[1:]):
        def arc(i,v):
            return (a+.161+(b-a-.322)*(.5-.5*cos(i*pi/14)),d+v,1.926+.759*sin(i*pi/14))
        for i in range(14):
            for v in (-.218,.218):
                l,r=arc(i,v),arc(i+1,v)
                t.q(l,r,(*r[:2],3.113),(*l[:2],3.113),c)
            t.q(arc(i,.218),arc(i+1,.218),arc(i+1,-.218),arc(i,-.218),shade(c,.95))
        t.b((a+b)/2,d,3.138,b-a,.461,.086,shade(c,1.038))


def screen(f,w,k,dx=0,arc=False,free=False):
    d=1.482+.13*cos(k)
    if not free:
        h=2.538 if k%5 in (1,3) else 2.817
        rod(f,(-w*.49,-.112,h),(w*.49,-.112,h),.122,wood,7)
    if arc and w>4.6 and abs(dx)<w*.5-1.219:
        archway(f,w,d+.137,dx,shade('d0ac77',.931+.107*sin(k)))
        return
    straw=k%5 in (1,3)
    for s in [-1,1]:
        x=s*(w/2-.091)
        if abs(x-dx)>1.051 or free:
            pole(f,x,d,2.639,.043,-.571)
        else:rod(f,(x,0,2.164),(x,d,2.548),.034,wood)
        if free:pole(f,x,0,2.985,.043)
        rod(f,(x,0,2.827 if not straw else 2.523),(x,d,2.516),.045,wood)
    rod(f,(-w/2-.047,d,2.514),(w/2+.047,d,2.514),.044,wood)
    if straw:
        rod(f,(-w/2,.059,2.523),(w/2,.059,2.523),.046,wood)
        fronds(f.sub(0,d*.5),w,d+.06,2.565,k)
    else:fabric(f.sub(0,d*.5),w,d,2.853,2.569,k)


def lamp(t,r=.14):
    disk(t,0,0,0,r*.822,r*.279,copper,8)
    t.sub(0,0,key='PorchLight').ball(0,0,r*1.198,r,'ffbc65',1,1.201,8)
    t.rod((0,0,r*2.116),(0,0,r*2.811),r*.96,copper,r*.334,9)
    rim(t,0,0,r*2.761,r*.449,dark,.011,8,True,pi)
    for i in range(4):
        x,y=r*.863*sin(i*pi/2),r*.863*cos(i*pi/2)
        rod(t,(x*.792,y*.792,r*.174),(x,y,r*2.181),.009,copper,4)


def pyramid(t,r,c):
    t.rod((0,0,0),(0,0,.273*r),r*.756,dark,r,14)
    disk(t,0,0,.215*r,r*1.03,.103*r,copper,14)
    t.rod((0,0,.328*r),(0,0,1.488*r),r*.948,c,r*.094,16)
    t.ball(0,0,r*1.439,r*.12,c,1,.733,7)


def folded(t,k):
    for i in range(4+(k%3)):
        q=t.sub(0,0,.063*i,.112*sin(k*i))
        c=dyes[(i+k)%8]
        q.b(0,0,.033,.507,.357,.062,c)
        rod(q,(-.252,.175,.033),(.252,.175,.033),.031,c,6)
        for s in [-1,1]:q.b(s*.176,.206,.032,.022,.006,.044,linen)


def cargo(t,kind,w,k):
    n=max(1,int(w/.607))
    for i in range(n):
        q=t.sub((i-(n-1)*.5)*w/n,0)
        if kind=='cloth':folded(q,k+i)
        elif kind=='lamp':lamp(q,.153+.033*sin(i+k))
        elif kind=='pickle':
            jug(q,.51+.114*sin(i*3+k),.198,[clay,turq,reed][i%3])
            disk(q,0,0,.504+.114*sin(i*3+k),.119,.048,linen)
        elif kind=='spice':pyramid(q,.24+.033*sin(i+k),spice[(k+i)%6])
        elif kind=='fruit':box(q,'fruit',k+i)


def booth(t,kind,scale,k):
    if scale<.75:
        seat(t,1.477,.538,wood)
        cargo(t.sub(0,0,.538),kind,1.339,k)
        return
    w,d=2.723*scale,1.873*scale
    if (t.x,t.y)==(13939.8,7725.0):w=1.767  # keep #9463 entrance free
    for s in [-1,1]:
        x=s*(w/2-.084)
        for a in [-1,1]:
            y=a*(d/2-.086)
            pole(t,x,y,2.549-.133*a)
            rod(t,(x,y,1.986),(x-.372*s,y,2.412-.139*a),.028,dark)
        rod(t,(x,-d/2,2.626),(x,d/2,2.354),.041,dark)
        rod(t,(-w/2,d*s/2,2.476-.135*s),(w/2,d*s/2,2.476-.135*s),.047,wood)
    fabric(t,w+.072,d+.087,2.656,2.382,k)
    q=t.sub(0,d*.5-.284)
    seat(q,w-.392,.776,wood)
    q.b(0,0,.679,w-.359,.531,.117,wood,True)
    for i in range(7):
        x=(i-3)*(w-.415)/7
        q.b(x,.224,.423,(w-.437)/7-.011,.033,.601,shade(palm,.882+.127*sin(k+i)))
    cargo(q.sub(0,0,.776),kind,w-.411,k)
    t.b(0,-.573,.157,1.117,.451,.357,dark)
    t.b(0,-.573,.32,1.18,.471,.069,wood)
    if kind=='cloth':folded(t.sub(-.273,-.574,.357),k+1)
    else:jug(t.sub(-.273,-.574,.357),.489,.163,turq if k%2 else clay)


def spice_house(f):
    # Red and undyed calico outside the triple arch, two tiers of shallow pans.
    fabric(f.sub(0,1.096),7.316,2.197,2.968,2.711,7,striped=True)
    rod(f,(-3.711,-.087,2.953),(3.711,-.087,2.953),.109,dark)
    rod(f,(-3.711,2.192,2.677),(3.711,2.192,2.677),.046,dark)
    for s in [-1,1]:
        pole(f,s*3.582,2.179,2.889,.049,-.542)
        rod(f,(s*3.582,0,2.91),(s*3.582,2.182,2.665),.038,wood)
        for row in range(2):
            t=f.sub(2.319*s,.846-.579*row)
            h=.369+.348*row
            t.b(0,0,h*.5-.092,1.943,.597,h+.184,'d8bc89',True)
            t.b(0,0,h-.033,1.984,.614,.066,'e4cc9b')
            for j in range(3):
                q=t.sub(.596*(j-1),0,h)
                pyramid(q,.247+.026*sin(j*2+row+s),spice[(2*j+row+2*s)%6])
        for i in range(3):
            u=f.sub(s*3.383,-1.612,.881+.531*i)
            u.b(0,0,0,.374,2.159,.071,wood)
            for j in range(5):jug(u.sub(0,(j-2)*.41,.036),.351+.098*cos(i+j),.13,[clay,turq,reed,indigo][(j+2*i+s)%4],8)
        u=f.sub(s*1.391,-1.735,2.119)
        rod(u,(0,0,.48),(0,0,.86),.013,dark)
        lamp(u,.153)
        for j in range(4):
            x=s*(1.562+.139*j)
            rod(f,(x,-.527,2.33),(x,-.527,2.937),.007,reed)
            for i in range(7):
                h=2.884-i*.075-.051*cos(j)
                f.rod((x,-.527,h),(x+.065*sin(i*5),-.47,h-.109),.042,spice[(i+j)%2*2],.009,6)
    f.b(0,-2.316,.469,3.179,.622,.944,linen,True)
    f.b(0,-2.316,.963,3.281,.669,.076,wood)
    for j in (-1,0,1):jug(f.sub(.513*j,-2.317,1.005),.314,.122,[turq,clay,reed][j])


def fixture(p,f):
    kind=p['kind']
    if kind not in KINDS:return False
    xy=f.x,f.y
    k=round(f.x*7.27+f.y*13.59)
    scale=p.get('scale',1.)
    if kind=='sr_spice':
        a=_link.get(xy)
        spice_house(a[0] if a else f)
    elif kind.startswith('aw'):
        if xy in _link:
            a,w,dx,hp=_link[xy]
            arch=hp['id']==3575 or (hp.get('street')=='香料大街' and hp['id']%4 in (0,1))
            screen(a,w,hp['id'],dx,arch)
        else:screen(f.sub(0,-.761),4.826,k,free=True)
    elif kind.startswith('rug'):
        w=min(1.655,1.438*scale)
        # Keep both end-of-market rugs fully off the carriageway.
        if _road is not None and _road.distance(Point(xy))<.93:
            w=min(w,1.092 if f.y<7700 else .698)
        carpet(f,w,1.542+scale*.356,k,{'rug_b':indigo,'rug_g':turq}.get(kind,'a54b32'))
    else:booth(f,kind[3:],scale,k)
    return True

def kettle(t,c=copper):
    disk(t,0,0,0,.097,.042,dark,11)
    t.ball(0,0,.133,.141,c,1,.846,10)
    disk(t,0,0,.213,.082,.043,c,11)
    t.ball(0,0,.266,.029,dark,1,1,7)
    rim(t,-.119,0,.126,.085,c,.014,13,True)
    t.rod((.079,0,.098),(.183,0,.136),.042,c,.023,9)
    t.rod((.183,0,.136),(.238,0,.238),.026,c,.018,9)


def tea(t,w,mint=False):
    disk(t,0,0,-.092,.19,.446,wood,9)
    disk(t,0,0,.351,.326,.053,dark,13)
    disk(t,0,0,.401,.299,.021,copper,16)
    kettle(t.sub(-.057,-.087,.423),turq if mint else copper)
    for i in [-1,1]:
        x=i*.139
        t.rod((x,.128,.423),(x,.128,.541),.043,linen,.062,8)
        disk(t,x,.128,.542,.053,.008,'84481e',8)
        if mint:
            for j in range(3):leaf(t,(x,.129,.551),(x+.038*cos(2.1*j),.13+.041*sin(2.1*j),.58),.397,'53844a')
    if w>1.23:
        t.ball(w*.333,0,.091,.221,'946048',1,.459,7)
        disk(t,w*.333,0,.172,.131,.02,reed,8)


def counter(t,w,k,use):
    if use=='茶馆':
        tea(t,w,k==102)
        return
    if use=='地毯铺':
        carpet(t,min(1.672,w-.239),1.762,k,indigo if k%2 else '964327')
        return
    if use=='餐厅' and k==3598:
        # Low charcoal pan and alternating chunks threaded on skewers.
        h=.683
        for s in (-1,1):
            for a in (-1,1):disk(t,s*.493,a*.161,-.087,.028,.757,dark,6)
        t.b(0,0,h-.08,1.111,.422,.179,dark)
        for i in range(9):
            x=(i-4)*.113
            t.ball(x,0,h+.014,.06,'5e3429',1.849,.65,5)
            rod(t,(x,-.174,h+.082),(x,.325,h+.082),.009,reed,4)
            for j in range(4):t.b(x,(j-1.5)*.076,h+.084,.084,.069,.061,['ad603b','7b3623','ca793e'][j%3],rot=.21*cos(i+j))
        return
    if k==2305:
        disk(t,-.458,0,-.066,.201,.512,wood,8)
        disk(t,-.458,0,.431,.216,.086,dark,10)
        rod(t,(-.528,.144,.546),(-.389,-.165,.583),.022,wood)
        t.b(-.399,-.141,.588,.214,.061,.068,'57423a')
        t.rod((.076,0,.016),(.076,0,.317),.156,copper,.283,15)
        disk(t,.076,0,.313,.284,.026,'8d4927',15)
        rim(t,.076,0,.338,.278,copper,.017,16)
        t.b(.678,0,.226,.211,.377,.489,wood)
        t.ball(.678,0,.492,.254,'733e27',.69,.64,9)
        for i in [-1,1]:
            rod(t,(.678,.159*i,.558),(.683,.228*i,.236),.019,dark)
            rim(t,.682,.231*i,.185,.066,copper,.012,9,True)
        return
    if use=='陶器铺':
        for i in (-1,0,1):
            r=min(w/7.63,.169)
            jug(t.sub(i*w*.314,0),.639+.188*cos(i*2+k),r,[turq,clay,reed][i])
        return
    if use in ('客栈','商队驿站'):
        for i in (-1,1):
            q=t.sub(i*.225,0)
            q.rod((0,0,.025),(0,0,.504),.176,reed,.224,11)
            q.ball(0,0,.488,.219,reed,1,.618,9)
            disk(q,0,0,.592,.077,.058,wood,8)
            for j in range(2):disk(q,0,0,.104+j*.22,.191+.019*j,.023,dark,11)
        return
    h=.411+.037*sin(k)
    seat(t,w,h,wood)
    t=t.sub(0,0,h)
    if k==2292:
        for i in range(5):
            u=t.sub((i-2)*.274,0)
            jug(u,.265+.113*cos(i),.096,[clay,turq,linen][i%3])
            for j in range(5):
                a=j*2.4
                leaf(u,(0,0,.191),(.103*cos(a),.112*sin(a),.439+.169*cos(i+j)),.327,'7e854b')
    elif k==3576:
        disk(t,0,0,0,.225,.04,copper,16)
        for j in range(5):
            q=t.sub(.022*sin(j*4),.018*cos(j*3),.038+.046*j)
            disk(q,0,0,0,.179,.053,shade('df9e50',1-.045*j),13)
            if j==4:
                for i in range(14):q.ball(.122*sin(i*2.39),.136*cos(i*2.34),.054,.013,dark,1,.579,4)
    elif use=='餐厅':
        for i in (-1,1):
            q=t.sub(i*w*.233,0)
            q.rod((0,0,0),(0,0,.181),.116,turq,.188,12)
            disk(q,0,0,.182,.17,.006,'a4562d',12)
            for j in range(6):
                x=.052*sin(j*2.2)
                rod(q,(x-.083,.086*cos(j),.189),(x,.083*sin(j),.192),.009,linen,4)
            if k==3590:
                for j in range(3):q.ball(.075*cos(j*2.2),.071*sin(j*2.2),.208,.029,dark,.638,.657,5)
    elif use=='铜器铺':
        for i in range(1+int(w>1.216)):kettle(t.sub((i-.5)*.554 if w>1.216 else 0,0))
    elif use=='椰枣铺':
        n=max(1,int(w/.443))
        for i in range(n):
            q=t.sub((i-(n-1)/2)*w/n,0)
            q.rod((0,0,0),(0,0,.105),.147,reed,.196,11)
            disk(q,0,0,.094,.194,.031,wood,11)
            for j in range(13):
                a=j*2.4
                r=.138*(j/13)**.5
                q.ball(r*cos(a),r*sin(a),.173-r*.283,.036,shade('7f3824',1+.18*sin(j+i)),.678,1.121,5)
    elif use in ('香料铺','水果铺','布店'):cargo(t,{'香料铺':'spice','水果铺':'fruit','布店':'cloth'}[use],w,k)
    elif use=='房屋行':
        for i in range(4):rod(t,(-.151,(i-2)*.078,.036),(.193,(i-2)*.078,.036),.034,linen,7)
    else:
        jug(t.sub(-.174,0),.481,.136,clay)
        jug(t.sub(.153,0),.296,.125,reed)


def build(p,g,levels,z):
    import adobe
    k=p['id']
    use=p.get('use')
    if k==17359:return True  # Becomes the mapped sr_spice fixture.
    inn=use in ('客栈','商队驿站')
    if not (adobe.is_shop(p) or inn):return False
    info=adobe.frontage(p,g,levels)
    if not info['open'] and not inn:return True
    f=info['f'].sub(0,0,key='Props')
    use={101:'地毯铺',9466:'布店'}.get(k,use)
    if k in (101,102,2305):
        width=min(3.381,-info['left']-.339,info['right']-.339)
        screen(f,width*2,k,0)
    # Leave a portion of shopfronts quiet, especially those already selling
    # from the survey's freestanding counters and hanging carpet stands.
    if k in _goods or (not p.get('name') and k%5==0):return True
    for a,b in sorted(info['bays'],key=lambda pair:pair[0]-pair[1]):
        w=min(1.972,b-a-.046)
        if w<(.988 if use=='地毯铺' else .763):continue
        for x in [(a+b)/2,a+w/2+.019,b-w/2-.019]:
            t=ground(f,x,.504,z)
            area=Polygon([t.at(s*w*.5,v*.321)[:2] for s,v in ((1,1),(-1,1),(-1,-1),(1,-1))])
            if _road.intersects(area) or any(area.intersects(obstacle) for obstacle in _blocks):continue
            counter(t,w,k,use)
            if k==9466:
                for s in [-1,1]:pole(t,.821*s,-.248,2.116,.034)
                rod(t,(-.856,-.248,2.064),(.856,-.248,2.064),.026,dark)
                for j in range(4):
                    u=(j-1.5)*.369
                    for a in range(4):
                        l=u+(a-2)*.078
                        h=1.169+.114*cos(j+2)
                        t.q((l,-.24,2.072),(l+.078,-.24,2.072),(l+.078,-.218+.019*sin(a+1),h),(l,-.218+.019*sin(a),h),shade(dyes[j],.924+.124*sin(a)))
            return True
    return True
