"""Sun-dried earth buildings. All dimensions in survey metres. +Y faces out."""
from math import ceil, cos, dist, pi, sin, tau
from random import Random

import shapely as sh
from shapely.geometry import Point, LineString, Polygon
from mesh import Frame, shade
import architecture as site
from architecture import along, layer, quad, trim, cut, free

CLAY=('c79c6a','cb9e70','cdab7c','ca9963','c89767','cfa975','d5ad7c','cd986b','caa174')
LIME='ead7ae'
WOOD='5a4030'
SKIP={'tower','ruin','temple','station','footbridge','canopy','ware','pdeck','stone'}
TRADE={'地毯铺','香料铺','茶馆','布店','楼下店铺，楼上住家','椰枣铺','杂货店','铜器铺',
       '水果铺','餐厅','陶器铺','店铺','修理铺','房屋行'}


def is_shop(p):
    return p.get('use') in TRADE or p['id'] in (2292,2305)


def configure(houses,objects):
    site.configure(houses,objects)


def frontage(p,g,levels):
    """Shared with market. x extents in door frame, clear of garage fixtures."""
    k=p['id']
    if k==2403:
        p=dict(p,door=[14138.9,7636.7])
    i=site.frontage(p,g,levels)
    wall=i['edge']
    x=wall.project(Point(i['f'].at(0,0)[:2]))
    shop=is_shop(p)
    want={2403:3.92,17359:2.015,2237:2.07,13509:2.8,2265:1.85,13365:1.87}.get(
        k,1.58 if shop or p.get('use')=='客栈' else 1.01 if p['kind']=='shed' else 1.104)
    w=min(want,max(.72,2*min(x,wall.length-x)-.48))
    live=shop and (p.get('name') or k%13!=1)
    i.update(left=-x,right=wall.length-x,width=w,shop=shop,open=bool(live),reach=.40)
    del i['reserved']
    i['reserved']=site.fixture_runs(p,site.edges(g),i)
    for lo,hi,aux in i['reserved'][wall]:
        if not aux:continue
        if hi<x:i['left']=max(i['left'],hi-x+.048)
        if lo>x:i['right']=min(i['right'],lo-x-.048)
    i['bays']=[(a,b) for a,b in ((i['left']+.25,-w/2-.19),(w/2+.19,i['right']-.25)) if b-a>.55]
    return i


def batter(z):
    # 1 in 23 batter. Reveal depths below are *behind* this sloping face.
    return -.043*max(z,0)


def panel(f,l,r,b,t,col,solid=True):
    if r-l>.0001 and t-b>.0001:
        f.q((l,batter(b),b),(l,batter(t),t),(r,batter(t),t),(r,batter(b),b),col,solid)


def reveal(f,path,d,c):
    for (x,z),(u,v) in zip(path,path[1:]):
        f.q((x,batter(z),z),(x,d,z),(u,d,v),(u,batter(v),v),c,True)


def lattice(f,w,b,t,c,tone):
    h=t-b
    d=-.337
    l,r=-w/2,w/2
    reveal(f,[(l,b),(l,t),(r,t),(r,b),(l,b)],d,shade(c,.79))
    quad(layer(f,'Windows'),0,d,(t+b)/2,w,h,'463730',True)
    wood=layer(f,'Timber')
    trim(wood,0,d,b-.011,w+.118,.076,.373,tone)
    trim(wood,0,-.143,t+.038,w+.146,.087,.121,WOOD)
    for j in range(4):
        x=w*(j/3-.5)*.94
        trim(wood,x,-.193,(t+b)/2,.047,h,.051,shade(tone,.94))
    n=round(h/.198)
    for j in range(n):
        z=b+(j+.6)*h/n
        quad(wood,0,-.108,z,w,.047,tone)


def threshold(f,w,z,shop=False,back=False):
    if not shop:
        site.landing(f,w,z,back=back)
        return
    dh=f.h-z(*f.at(0,.4)[:2])
    base=layer(f,'Walls')
    width=w+.30
    if abs(dh)>.31:
        site.landing(f,w,z,shop=True)
        return
    n=max(2,round(width/.58))
    for j in range(n):
        base.b(width*((j+.5)/n-.5),.17,-.131,width/n-.005,.46,.264,
               shade('ddbd90',.975+.04*sin(4.82*j)),True)


def gate(f,w,c,tone,h=2.57):
    r=w/2
    reveal(f,[(-r,0),(-r,h),(r,h),(r,0)],-.22,shade(c,.73))
    f.q((-r,-.22,0),(r,-.22,0),(r,0,0),(-r,0,0),shade(c,.934),True)
    q=layer(f,'Timber')
    quad(q,0,-.219,h/2,w,h,'38291f',True)
    n=ceil(w/.215)
    for j in range(n):
        quad(q,w*((j+.5)/n-.5),-.197,h/2,w/n-.012,h-.016,shade(tone,.94+.07*cos(4*j)))
    for s in (1,-1):
        for z in (.325,h-.32):
            trim(q,s*w/4,-.19,z,r-.03,.127,.071,WOOD)
        q.rod((s*(r-.102),-.173,.39),(s*.098,-.173,h-.38),.067,WOOD,n=4)
        trim(layer(f,'Iron'),s*.138,-.17,1.21,.047,.284,.04,'4d3d2f')
    trim(q,0,-.19,h+.084,w+.26,.17,.241,WOOD)


def portal(f,w,col,tone,style):
    """Continuous clay arch with a splayed plaster lip around plank doors."""
    r=w/2
    open_front=style in ('stall','bazaar')
    peak=2.85 if style=='bazaar' else 2.628 if open_front else 2.421
    rise=min(.87,r*1.02)
    spring=peak-rise
    d=-.342 if style=='bazaar' else -.94 if open_front else -.215
    arc=[(-r*cos(pi*i/12),spring+rise*sin(pi*i/12)) for i in range(13)]
    path=[(-r,0),*arc,(r,0)]
    for (x,z),(u,v) in zip(arc,arc[1:]):
        f.q((x,batter(z),z),(x,batter(3),3),(u,batter(3),3),(u,batter(v),v),col,True)
    reveal(f,path,d,shade(col,.795))
    if style=='bazaar':return
    f.q((-r,d,0),(r,d,0),(r,0,0),(-r,0,0),shade(col,1.089),True)
    if style not in ('back','stall'):
        # Narrow limewash edge built in two rounded strips.
        previous=None
        for j,(x,z) in enumerate(path):
            u=x/r
            v=max(0,(z-spring)/rise)
            profile=[(x+u*a,batter(z)+b,z+v*a) for a,b in ((0,0),(.05,.061),(.132,-.004))]
            if previous:
                for t in (0,1):
                    f.q(previous[t],previous[t+1],profile[t+1],profile[t],LIME)
            previous=profile
    timber=layer(f,'Timber')
    quad(timber,0,d,peak/2,w,peak,'30221a',True)
    if open_front:
        for sign in (-1,1):
            for j in range(3):
                x=sign*(r-.06-.037*j)
                trim(timber,x,d+.07,.82,.05,1.64,.57,shade(tone,.91+.08*j))
        for i in range(4):
            quad(timber,0,d+.006,.28+i*.394,w,.046,WOOD)
        return
    n=8
    def h(x):
        return spring+rise*max(0,1-(x/r)**2)**.5
    for j in range(n):
        l=-r+w*j/n+.006
        u=l+w/n-.012
        timber.q((l,d+.014,0),(l,d+.014,h(l)),(u,d+.014,h(u)),(u,d+.014,0),
                 shade(tone,.972+.078*sin(j*4.42)))
    for t in (.337,1.331):
        for s in (1,-1):
            trim(timber,s*r/2,d+.021,t,r-.036,.061,.045,shade(tone,.79))
    lock=layer(f,'Iron')
    lock.rod((.107,d+.021,1.01),(.107,d+.105,1.01),.047,'a07946',.039,n=7)


def parapet(f,l,r,c,holes):
    """Perforations are open through the parapet, including sill and soffit."""
    t=3.742
    y=batter(t)
    rear=-.384
    inner=shade(c,.87)
    def band(a,b,h,j):
        panel(f,a,b,h,j,c,False)
        if j>3.18:
            low=max(3.18,h)
            f.q((a,rear,low),(b,rear,low),(b,rear,j),(a,rear,j),inner)
    if holes:
        n=max(1,round((r-l)/.58))
        low,high=3.316,3.586
        band(l,r,3,low)
        band(l,r,high,t)
        left=l
        for i in range(n):
            x=l+(r-l)*(i+.5)/n
            a,b=x-.119,x+.119
            band(left,a,low,high)
            left=b
            p=[(a,low),(x,high),(b,low),(a,low)]
            reveal(f,p,rear,shade(c,.67))
            for u,v in ((b,x),(a,x)):
                f.tri((u,batter(low),low),(u,batter(high),high),(v,batter(high),high),c)
                f.tri((u,rear,low),(v,rear,high),(u,rear,high),inner)
        band(left,r,low,high)
    else:band(l,r,3,t)
    f.q((l,y,t),(l,y-.056,3.8),(r,y-.056,3.8),(r,y,t),c)
    f.q((l,rear,3.8),(r,rear,3.8),(r,y-.056,3.8),(l,y-.056,3.8),shade(c,1.034))
    f.q((l,rear,t),(r,rear,t),(r,rear,3.8),(l,rear,3.8),inner)


def round_join(a,b,l,r,c,foot):
    """Quadratic return between two shortened walls; a and b are wall frames."""
    end=l+dist(a.at(l,0),b.at(0,0))
    def strip(y,z):
        u=a.at(l,y,z)
        v=b.at(r,y,z)
        x=a.at(end,y,z)
        w=b.at(0,y,z)
        # Keep the outer curve tangent to both walls at ground level.
        mid=tuple((X+Y)/2 for X,Y in zip(x,w))
        return [tuple((1-t)**2*U+2*(1-t)*t*M+t*t*V for U,V,M in zip(u,v,mid))
                for t in (0,.333,.667,1)]
    f=Frame(key='Walls')
    prev=None
    for y,z,tone,solid in [(0,foot,c,False),(0,0,shade(c,.84),True),
                         (batter(3.742),3.742,c,True),(batter(3.742)-.056,3.8,c,False),
                         (-.384,3.8,shade(c,1.034),False),(-.384,3.18,shade(c,.87),False)]:
        row=strip(y,z)
        if prev:
            for j in range(3):f.q(prev[j],row[j],row[j+1],prev[j+1],tone,solid)
        prev=row


def limits(edge,spots):
    l,r=.44,edge.length
    for x,w,kind in spots:
        l=min(l,x-w*.5-.033)
        r=min(r,edge.length-x-w/2-.033)
    return min(l,edge.length*.24),min(.44,r,edge.length*.24)


def storey(p,g,base,z,col,tone,info,rng,upper=False):
    k=p['id']
    # The school has an actual interior court. Only its inner ring gets windows.
    deck=Frame(h=base,key='Walls')
    floor=g.buffer(-.295,quad_segs=3,join_style='mitre')
    if k==17359:
        door=info['f']
        court=Polygon([door.at(x,y)[:2] for x,y in ((-1,-5),(1,-5),(1,-7),(-1,-7))])
        floor=floor.difference(court)
        for a,b in zip(court.exterior.coords,list(court.exterior.coords)[1:]):
            deck.q((*a,2.98),(*b,2.98),(*b,3.32),(*a,3.32),col)
    deck.flat(floor,3.2,shade(col,1.046),True)
    for part in sh.get_parts(g):
        if part.geom_type!='Polygon':continue
        ring=sh.orient_polygons(part.simplify(.057),exterior_cw=True)
        for n,outline in enumerate([ring.exterior,*ring.interiors]):
            loop=[]
            for a,b in zip(outline.coords,list(outline.coords)[1:]):
                if dist(a,b)<.017:continue
                e=LineString((a,b))
                main=info and e==info['edge']
                slots=[]
                if info:
                    for l,r,aux in info['reserved'].get(e,()):
                        if aux:
                            tag,x,w=aux
                            slots.append((x,w,tag))
                        else:
                            x=(l+r)/2
                            if k==17359:
                                slots.extend((x+u,2.015,'bazaar') for u in (-2.32,0,2.32))
                            else:
                                style='gate' if k==2403 else 'stall' if info['open'] else 'door'
                                slots.append((x,info['width'],style))
                l,r=limits(e,slots)
                loop.append((e,along(e,base),max(.012,l),e.length-max(.012,r),slots,main))
            if not loop:continue
            foot=-.065 if upper else min(-.367,min(z(f.x,f.y)-base for _,f,*_ in loop)-.38)
            for ei,(edge,f,l,r,slots,main) in enumerate(loop):
                _,prev,_,end,_,_=loop[ei-1]
                round_join(prev,f,end,l,col,foot)
                f.q((l,0,foot),(l,0,0),(r,0,0),(r,0,foot),shade(col,.84),True)
                length=r-l
                visible=(main or n or free(f,(l+r)/2,.442,k))
                detail=main or n or abs(f.c*cos(p['parts'][0]['angle'])+f.s*sin(p['parts'][0]['angle']))>.91
                vents=(length>2.11 and detail and visible and (k==17359 or k%6 in (0,4) or k==2237))
                parapet(f,l,r,col,vents)
                if detail and visible and not vents and k%6 in (1,2,5) and length>1.72:
                    wood=layer(f,'Timber')
                    count=max(2,round(length/1.184))
                    for i in range(count):
                        x=l+length*(i+.5)/count
                        if not free(f,x,.38,k):continue
                        dz=rng.uniform(-.025,.025)
                        wood.rod((x,-.2,2.969),(x,rng.uniform(.19,.367),2.97+dz),.084,
                                 shade(WOOD,rng.uniform(.88,1.12)),.077,n=5)
                spans=[(l+.29,r-.29)]
                for x,w,tag in slots:
                    spans=cut(spans,x-w/2-.476,x+w/2+.476)
                if (n or k!=2237) and k!=17359:
                    for a,b in spans:
                        if b-a<1.134:continue
                        if main and info['open'] and b-a>1.76 and (k%4!=0 or p.get('name')):
                            # Shaded arcade behind the outside counter. Stay clear of
                            # the marked pedestrian door, even at asymmetric shops.
                            x=(a+b)*.5
                            w=min(1.976,(b-a)-.245)
                            if free(f,x,.31,k):
                                slots.append((x,w,'stall'))
                            continue
                        count=max(1,round((b-a+1)/(3.495 if main or n else 4.934)))
                        for j in range(count):
                            x=a+(j+.5)*(b-a)/count
                            if not free(f,x,.692,k):continue
                            width=min(.936,(b-a)/count-.262,rng.uniform(.536,.738) if not n else .922)
                            slots.append((x,width,'window'))
                a=l
                for x,w,tag in sorted(slots):
                    u,v=x-w/2,x+w/2
                    panel(f,a,u,0,3,col)
                    q=f.sub(x,0)
                    if tag=='window':
                        b,t=(1.936,2.52) if k==2265 else (1.284,2.19) if n else (1.389,2.126)
                        panel(f,u,v,0,b,col)
                        panel(f,u,v,t,3,col)
                        lattice(q,w,b,t,col,tone if rng.random()<.37 else WOOD)
                    elif tag in ('gdoor','gate'):
                        h=2.8 if tag=='gate' else 2.47
                        gate(q,w,col,'924331' if tag=='gate' else '785233',h)
                        panel(f,u,v,h,3,col)
                    else:
                        portal(q,w,col,tone,'back' if tag=='bstep' else tag)
                        if tag=='bstep':threshold(q,w,z,back=True)
                    a=v
                panel(f,a,r,0,3,col)


def spice_room(f):
    # Clay floor, a deep lintel over the counter and walls ready for jar racks.
    f=layer(f,'Walls')
    for i in range(16):
        for j in range(7):
            x,y=(i-8)*.44,-(j+1)*.44
            f.q((x,y,0),(x+.44,y,0),(x+.44,y+.44,0),(x,y+.44,0),
                shade('cfaf82',1+.057*cos(i*37+j*105)),True)
    for s in (-1,1):
        f.b(s*3.558,-1.674,1.573,.09,2.78,3.17,'dab683',True)
    f.b(0,-3.05,1.57,7.13,.1,3.16,'dbb688',True)
    f.b(0,-1.692,3.121,7.12,2.88,.145,'ca9e68')
    for x in (-2.32,-1.16,0,1.16,2.32):
        layer(f,'Timber').b(x,-1.689,3.036,.129,2.852,.109,WOOD)


def dome(a,base,h,total,col,z,door=None):
    """Round occupied drum and hand-built hemispherical shell."""
    f=Frame(a['x'],a['y'],base,a['angle'],'Walls')
    r=a['w']/2
    start=min(-.354,z(f.x,f.y)-base-.52)
    if door:
        target=Point(door)
        from math import atan2
        f=Frame(f.x,f.y,base,atan2(target.y-f.y,target.x-f.x)-pi/2,'Walls')
    n=30 if r>5 else 22
    def ring(radius,height):
        return [(radius*sin((i+.5)*tau/n),radius*cos((i+.5)*tau/n),height)for i in range(n)]
    previous=ring(r,start)
    for radius,height,mul in [(r,.285,.88),(r-.18,h-.57,1),(r-.134,h-.52,1.046),
                              (r-.134,h-.31,1.04),(r-.26,h-.21,.902),(r-.282,h,1.016)]:
        row=ring(radius,height)
        for j in range(n):
            if j==0 and door and height<h-.56:
                continue
            f.q(previous[j-1],row[j-1],row[j],previous[j],shade(col,mul),height<=h)
        previous=row
    if door:
        d=f.sub(0,r*cos(pi/n))
        w=2*r*sin(pi/n)
        portal(d,w,col,WOOD,'door')
        # Tie the flat portal to the narrowing drum with a pair of returns.
        u=(r-.18)*sin(pi/n)
        v=-.18*cos(pi/n)
        d.q((-w/2,batter(3),3),(-u,v,h-.57),(u,v,h-.57),(w/2,batter(3),3),col,True)
        for s in (1,-1):
            d.tri((s*w/2,0,.285),(s*w/2,batter(3),3),(s*u,v,h-.57),col,True)
            d.tri((s*w/2,0,0),(s*w/2,batter(3),3),(s*w/2,0,.285),col,True)
        panel(d,-w/2,w/2,start,0,shade(col,.88))
        threshold(d,w,z)
    for i in range(1,10):
        a=i*pi/18
        row=ring((r-.282)*cos(a),h+(total-h)*sin(a))
        for j in range(n):
            if i==9:f.tri(previous[j-1],row[j],previous[j],col)
            else:f.q(previous[j-1],row[j-1],row[j],previous[j],shade(col,.967+.04*sin(.719*i)))
        previous=row
    if h>5:
        for j in range(0,n,2):
            q=f.sub(0,0,0,-(j+1)*tau/n).sub(0,(r-.138)*cos(pi/n),h-1.374)
            quad(layer(q,'Windows'),0,.009,0,.372,.719,'60402c')
            for u in (-.133,0,.133):
                trim(layer(q,'Timber'),u,.02,0,.033,.726,.036,WOOD)
            trim(q,0,0,-.387,.524,.067,.08,col)


def wind(f,c):
    """A wind catcher, hollow on all four faces, divided by clay fins."""
    f.b(0,0,.631,1.456,1.456,1.262,c)
    f.b(0,0,1.262,1.541,1.541,.093,shade(c,1.042))
    for i in range(4):
        e=f.sub(0,0,0,i*pi/2)
        e.b(.642,.642,1.896,.176,.176,1.221,c)
        e.b(0,.337,1.866,.117,.707,1.224,shade(c,.896))
        for x in (-.296,.296):
            e.b(x,.652,1.903,.069,.129,1.202,c)
    f.b(0,0,2.501,1.582,1.582,.15,shade(c,1.067))
    f.b(0,0,2.619,1.433,1.433,.096,c)


def drying(f,rng):
    wood=layer(f,'Timber')
    for s in (-1,1):
        wood.rod((s*1.61,0,0),(s*1.61,0,1.578),.045,WOOD,n=5)
        wood.rod((s*1.61,0,1.52),(0,0,1.376),.014,WOOD,n=4)
        wood.b(s*.768,-.796,.047,1.238,.615,.086,'af7844')
        for j in range(8):
            x=s*.768-.527+j*.152
            wood.rod((x,-1.05,.117),(x,-.542,.117),.063,
                     rng.choice(('905123','964926','944020','ac6b33')),n=5)
    for s,tone in ((1,'aa6342'),(-1,'e1bf84')):
        for j in range(7):
            def rail(i):
                x=s*(.133+i*.176)
                z=1.381+abs(x)*.09
                return (x,0,z),(x,.12+.067*cos(i*2.85),z-.814+.057*sin(i))
            u,v=rail(j)
            a,b=rail(j+1)
            layer(f,'Props').q(u,a,b,v,tone)


def terrace(p,g,base,z,col,tone,rng,solar):
    a=p['parts'][0]
    f=Frame(a['x'],a['y'],base+3.2,a['angle'],'Walls')
    if a['w']>a['d']:f=f.sub(0,0,0,pi/2)
    w,d=min(a['w'],a['d']),max(a['w'],a['d'])
    split=.051*d if not solar else .5*d-.60
    def lot(y0,y1):
        return Polygon([f.at(x,y)[:2] for x,y in ((-.5*w+.55,y0),(.5*w-.55,y0),
                                                  (.5*w-.55,y1),(-.5*w+.55,y1))])
    upper=lot(-d*.5+.55,split).intersection(g.buffer(-.506))
    upper=max(sh.get_parts(upper),key=lambda s:s.area)
    edge=min(site.edges(upper),key=lambda e:e.distance(Point(f.at(0,split)[:2])))
    x=edge.length/2
    info=dict(edge=edge,reserved={edge:[(x-.496,x+.496,None)]},open=False,width=.992)
    storey(p,upper,base+3.,z,shade(col,1.045),tone,info,rng,True)
    if not solar:
        yard=f.sub(0,d*.28)
        if g.covers(lot(split+.02,d*.5-.51)):drying(yard,rng)


def solar_panel(p,pt,base):
    f=Frame(pt.x,pt.y,base,p['angle'],'Iron')
    for x in (-1.711,1.711):
        for y in (-.71,.71):
            h=.341+y*.194
            f.b(x,y,h*.5,.081,.081,h,'786c57')
        f.rod((x,-.924,.159),(x,.924,.52),.054,'786c57',n=4)
    for j in range(6):
        x=(j-3)*.698
        f.q((x,-.91,.219),(x+.682,-.91,.219),(x+.682,.91,.574),(x,.91,.574),'465a68')
        for i in range(1,5):
            y=1.82*i/5-.91
            h=.221+.355*i/5
            f.q((x,y,h),(x+.682,y,h),(x+.682,y+.013,h+.003),(x,y+.013,h+.003),'899397')


def build(p,g,levels,z):
    if p['kind'] in SKIP:return
    k=p['id']
    rng=Random(287*k+1469)
    base,floors,h,total,_=levels[k]
    a=p['parts'][0]
    col=LIME if k in (2292,2293) or rng.random()<.078 else rng.choice(CLAY)
    if k in (103,104,105,106):col='c79d6a'
    if k in (2265,2266,2267):col='d2ac7e'
    if k==17359:col='dcbd8c'
    tone='2f6f8f' if rng.random()<.109 or k==2292 else rng.choice((WOOD,'765137','69452e'))
    if a['roof']=='dome':
        dome(a,base,h,total,col,z,p.get('door'))
        return
    if k in (2403,2424):
        g=max(sh.get_parts(g),key=lambda s:s.area)
        dome(p['parts'][1],base,2.82,total,col,z)
    if k==2424:
        b=p['parts'][1]
        lamp=Frame(b['x'],b['y'],base+total,b['angle'],'Iron')
        lamp.rod((0,0,-.094),(0,0,.236),.346,'63483a',.257,n=8)
        layer(lamp,'PorchLight').rod((0,0,.218),(0,0,.841),.233,'ffd987',.29,n=8)
        for j in range(4):
            q=lamp.sub(0,0,0,j*pi/2)
            q.rod((0,.239,.204),(0,.298,.841),.027,'573d31',n=5)
        lamp.rod((0,0,.831),(0,0,1.048),.441,'6a4937',.071,n=8)
    info=frontage(p,g,levels)
    storey(p,g,base,z,col,tone,info,rng)
    if k!=2403:
        threshold(info['f'],info['width'],z,info['shop'])
    solar=[(pr,pt)for pr,pt in site._fixtures.get(k,()) if pr['kind']=='roofsun']
    if k==17359:spice_room(info['f'])
    if floors==2:
        terrace(p,g,base,z,col,tone,rng,bool(solar))
    for prop,pt in solar:
        solar_panel(prop,pt,base+3.2 if floors==1 else base+6.2)
    if not solar and floors==1 and p['kind']=='adobe' and not p.get('name'):
        roof=Frame(a['x'],a['y'],base+3.2,a['angle'],'Walls')
        if k%23==4 and min(a['w'],a['d'])>4.7:
            wind(roof.sub(a['w']*.169,-a['d']*.188),col)
        elif k%11==1 and min(a['w'],a['d'])>5.21:
            drying(roof,rng)
