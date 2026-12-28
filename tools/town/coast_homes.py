"""Coastal town exteriors. Frame coordinates are metres from the door sill.
Positive local Y faces the street. Shop stock is added by a separate pass.
"""
from math import atan2, ceil, cos, dist, hypot, pi, sin, tau
from random import Random

import shapely as sh
from shapely.geometry import Point, Polygon
from mesh import Frame, shade
import architecture as site
from architecture import along, edges, layer, quad, trim, cut, free

PAINT=('2f6f86','3f7a5e','a5452f','d9a03c','e8e0cc')
LIME=('e6d3b0','e3c79c','dfb58c','e8cfac','e4c297','ebd8b8','e5be9a')
TILES=('b5714a','ac6744','b96d48','b87350','b36b4d')
CLOTH=('dfcdb1','a95b43','547d90','e8dfcc','d3ac56','80a18e')
WHITE='f4e8d2'
IRON='414e4e'
SKIP={55,56,57,58,59,63,16606,13470,13471,13472,13473}
TRADE={'餐厅','花店','面包店','泳具店','杂货店','渔具店','咖啡馆','鱼铺','贝壳铺','冰淇淋店',
       '楼下店铺，楼上住家','店铺','食堂','房屋行','咖啡座','手工作坊','药房','修理铺'}
changes={}
_steps={}
_seeds={}


def paint(k):
    return _seeds.get(k,PAINT[Random(71*k).randrange(5)])


def is_shop(p):
    return p.get('use') in TRADE or p['id']==2277 or p['kind']=='shop'


def configure(houses,objects):
    site.configure(houses,objects)
    changes.clear()
    _seeds.clear()
    _steps.clear()
    for p,g in sorted(houses,key=lambda row:row[0]['id']):
        k=p['id']
        near=site._footprints.query(g,predicate='dwithin',distance=2.1)
        used={_seeds.get(site._owners[i])for i in near}
        colour=Random(71*k).choice([c for c in PAINT if c not in used] or PAINT)
        _seeds[k]={2399:PAINT[0],64:PAINT[1],2289:PAINT[1],2421:PAINT[0]}.get(k,colour)


def frontage(p,g,levels):
    """Common shop/door datum including projected garage and rear thresholds."""
    k=p['id']
    base=levels[k][0]
    rows=edges(g)
    part=p['parts'][0]
    pivot=Frame(part['x'],part['y'],base,part['angle'])
    target=Point(p.get('door',pivot.at(0,part['d']/2)[:2]))
    if k==2277:target=Point(6352.5,11108.5)
    if k==2303:target=Point(pivot.at(-part['w']/2,0)[:2])
    wall=min((e for e in rows if e.length>1.53),key=target.distance,default=max(rows,key=lambda e:e.length))
    x=wall.project(target) if p.get('door') else wall.length*.5
    f=along(wall,base,'Timber').sub(x,0)
    shop=is_shop(p)
    want={2232:2.346,2277:2.72,2289:1.858,2303:5.10,2399:3.64,60:1.73}.get(
        k,1.36 if shop else .892 if p['kind'] in ('shed','temple') else 1.086)
    w=min(want,max(.67,2*min(x,wall.length-x)-.201))
    info=dict(f=f,edge=wall,base=base,color=paint(k),width=w,shop=shop,
              left=-x,right=wall.length-x,open=False,reach=.69)
    reserved=site.fixture_runs(p,rows,info)
    info['reserved']=reserved
    for l,r,aux in reserved[wall]:
        if not aux:continue
        if r<x:info['left']=max(info['left'],r-x+.048)
        if l>x:info['right']=min(info['right'],l-x-.048)
        if l<=x<=r:
            if aux[1]<x:info['left']=-w*.5-.16
            else:info['right']=w*.5+.16
    bays=[]
    for left,right in ((info['left']+.188,-w*.5-.136),(w*.5+.136,info['right']-.188)):
        if right-left<.524:continue
        n=ceil((right-left)/3.811)
        for j in range(n):
            bays.append((left+(right-left)*j/n+.038,left+(right-left)*(j+1)/n-.038))
    # On the two very narrow shops a wicket sits within the folding door.
    info['bays']=[(a,b)for a,b in bays if all(not aux or b+x<=l or a+x>=r for l,r,aux in reserved[wall])]
    return info


def heights(p,levels):
    k=p['id']
    base,shown,h,total,_=levels[k]
    a=p['parts'][0]
    floors=shown
    street=p.get('street','')
    if p['kind']=='house' and k not in (62,64,2421,8758):
        v=Random(k*1231).random()
        if street.startswith('码头路'):
            floors=2+(v>.29)+(v>.784 and base<5.1)
        elif (street.startswith('贝壳街') and p.get('use','') not in ('住宅','住家')) or street in ('灯塔石阶','海星石阶') or (street in ('渔网巷','鱼市坡','船木巷') and base<9):
            floors=2+int(v>.69 and base<10.54)
        elif street in ('灯光街','帆布巷','盐罐巷','潮汐巷') and base<7:
            floors=1+int(v>.39)
        floors=max(floors,shown)
    if p['kind']=='house' and k not in (62,64,2421,8758) and floors>shown:
        h=3*floors+.2
        pitch=.376+.041*cos(k*3.482)
        rise=min(total-levels[k][2],max(.398,pitch*min(a['w'],a['d'])*.5))
        total=round(h+rise,3)
    if abs(total-levels[k][3])>.01:
        changes[k]=dict(x=a['x'],y=a['y'],survey_floors=shown,floors=floors,
                        survey_height=levels[k][3],height=total)
    return floors,h,total


def linen(f,l,r,h,rng,count,drop=.157,slope=0):
    """Short cotton pieces folded over a sagging line, not vertical billboards."""
    rope=layer(f,'Timber')
    def at(u):
        return l+(r-l)*u,0,h+slope*u-drop*4*u*(1-u)
    for i in range(8):
        rope.rod(at(i/8),at((i+1)/8),.013,'74604c',n=4)
    cloth=layer(f,'Props')
    for i in range(count):
        length=rng.uniform(.41,.93)
        center=(i+rng.uniform(.396,.61))/count
        width=min(.78/(r-l),rng.uniform(.48,.811)/count)
        col=rng.choice(CLOTH)
        old=None
        for j in range(6):
            x,y,z=at(center+width*(j/5-.5))
            v=(x,.012,z+.022)
            w=(x+.116*length,.154*length+.039*sin(j*2.23+i),z-length+.014*cos(j*1.65))
            if old:
                a,b=old
                cloth.q(a,v,w,b,shade(col,1+.042*cos(j*2.388)))
            old=v,w


def ropes(z):
    """Cross-stair lines terminate on real facades, clear of ground and carts."""
    for a,b in ((8744,8753),(8747,8756),(8751,8760),(8791,8802),(8793,8804),(8800,8811)):
        if a not in _steps or b not in _steps:continue
        l,t=_steps[a],_steps[b]
        x,y,_=l.at(0,-.06)
        u,v,_=t.at(0,-.06)
        width=hypot(u-x,v-y)
        high=l.h+5.576
        slope=t.h-l.h
        if high+.5*slope-z((x+u)/2,(y+v)/2)<3.93:continue
        f=Frame(x,y,high,atan2(v-y,u-x),'Iron')
        for at,lift in ((0,0),(width,slope)):
            f.rod((at,0,lift),(at,0,lift+.14),.055,IRON,n=5)
        linen(f,0,width,0,Random(a),min(8,round(width*.766)),.289,slope)


def balcony(f,w,rng):
    # The two diagonal brackets meet the underside of the projecting slab.
    iron=layer(f,'Iron')
    half=w*.5
    f.b(0,.392,-.081,w+.108,.824,.158,'e6d1ad',True)
    for s in (-1,1):
        x=s*(half-.144)
        iron.rod((x,.018,-.59),(x,.73,-.146),.042,IRON,n=4)
    for edge,length in ((iron.sub(-half,.742),w),(iron.sub(-half,0,0,pi/2),.742),
                        (iron.sub(half,0,0,pi/2),.742)):
        edge.b(length/2,0,.941,length+.04,.05,.053,IRON)
        quad(edge,length/2,0,.147,length,.03,IRON)
        for j in range(ceil(length/.164)+1):
            x=j*length/ceil(length/.164)
            quad(edge,x,.011,.457,.03,.941,IRON)
    if rng.random()<.47:
        for x in (-half,half):iron.rod((x,.73,.85),(x,.73,1.676),.022,IRON,n=4)
        linen(f.sub(0,.73),-half,half,1.64,rng,3)
    else:
        q=f.sub(half-.224,.46)
        q.rod((0,0,0),(0,0,.241),.115,'ac5940',.17,n=8)
        q.rod((0,0,.233),(0,0,.296),.18,'cd8054',.18,n=8)
        leaf=layer(q,'Shrubs')
        for j in range(7):
            r=leaf.sub(0,0,.277,tau*j/7)
            tip=(0,.237,.133+.08*sin(j*2.76))
            r.tri((-.08,0,0),(0,.106,.171),tip,'698446')
            r.tri((.08,0,0),(0,.106,.171),tip,'91a652')
        for j in range(3):
            layer(q,'Paint').ball(.124*cos(j*2.1),.124*sin(j*2.1),.503+.063*sin(j*3.85),
                                  .088,'ce654d' if j else 'f2bd85',n=4)


def casement(f,w,h,tone,lit,mode,large=False):
    """Origin at centre of the sill. Reveal is stepped behind the lime trim."""
    q=layer(f,'Paint')
    u=h/2
    panes=layer(q,'Windows') if lit else q
    quad(q,0,.013,u,w+.178,h+.192,'80654e')
    quad(q,0,.026,u,w+.14,h+.157,WHITE)
    quad(panes,0,.043,u,w,h,'789692' if lit else '597783')
    count=max(2,round(w/.561))
    for j in range(1,count):
        quad(q,w*(j/count-.5),.062,u,.043,h+.033,WHITE)
    quad(q,0,.069,.601*h,w+.047,.044,WHITE)
    if mode:
        trim(f,0,.003,-.102,w+.262,.091,.19,'e4cba4')
        if mode>=2:
            trim(f,0,.002,h+.094,w+.232,.075,.103,'ead6b2')
    if large or not mode:return
    sw=.382*w
    for s in (-1,1):
        leaf=q.sub(s*(w*.5+.09+sw/2),.09,0,-.093*s)
        quad(leaf,0,.004,u,sw,h+.118,shade(tone,.755))
        quad(leaf,0,.018,u,sw-.038,h+.087,tone)
        # Sun-bleached edges, inset boards and the occasional mended lower stile.
        for x in (-.425,.425):
            quad(leaf,x*sw,.028,u,.041,h+.08,shade(tone,1.117))
        for y in (.14,.36,.63,.85):
            quad(leaf,0,.027,y*h,sw-.082,.018,shade(tone,.72))
        if mode>1 and int(q.x*7+q.y*5+q.h*10+s)%73==0:
            leaf.b(0,.06,.086,sw*.99,.043,.105,shade(tone,1.29))
            for x in (-.37,.37):leaf.b(x*sw,.088,.086,.025,.016,.025,'534537')
        if mode>=2:
            for j in (-1,1):
                quad(leaf,0,.034,u+j*h*.388,sw-.017,.073,shade(tone,1.143))
            quad(leaf,0,.031,u,.014,h+.086,shade(tone,.83))
            leaf.q((-s*sw*.5,.004,-.049),(-s*sw*.5,.004,h+.049),
                   (-s*sw*.5,.04,h+.049),(-s*sw*.5,.04,-.049),shade(tone,.652))


def entry(f,w,tone,shop=False):
    q=layer(f,'Paint')
    h=2.338 if shop else 2.186
    trim(q,0,.009,h*.5,w+.16,h+.122,.07,'805e43')
    quad(q,0,.084,h*.5,w,h,tone,True)
    span=w/2 if w>1.48 else w
    for j in range(round(w/span)):
        x=(j+.5)*span-w/2
        for y,t,d in ((.496,.627,.156),(1.506,1.126,.142)):
            quad(q,x,.098,y,span-d,t,shade(tone,.791))
            if shop and y>1:
                quad(layer(q,'Windows'),x,.107,y,span-d-.071,t-.08,'73908b')
                quad(q,x,.115,y+.112,span-d,.042,tone)
            else:
                quad(q,x,.108,y,span-d-.073,t-.088,shade(tone,1.046))
        layer(q,'Iron').rod((x+span*.333,.091,.99),(x+span*.333,.18,.99),.049,'bd9153',n=6)
    trim(f,0,0,h+.066,w+.292,.115,.203,'f0dcb7')
    for s in (1,-1):trim(f,s*(.5*w+.067),0,h*.5,.118,h,.112,'ecd7b5')


def gate(f,w,h,tone,l,r):
    """Leave the pedestrian wicket intact when it shares a garage threshold."""
    q=layer(f,'Paint')
    trim(f,0,.006,h+.079,w+.192,.16,.139,'e0c7a0')
    for a,b in ((-w*.5,l),(r,w*.5)):
        if b-a<.04:continue
        n=ceil((b-a)/.212)
        quad(q,(a+b)/2,.011,h/2,b-a,h,'614837')
        for j in range(n):
            x=a+(b-a)*(j+.5)/n
            quad(q,x,.031,h/2,(b-a)/n-.009,h-.017,shade(tone,1+.036*sin(j*4.26)))
            quad(layer(q,'Paint'),x,.041,h*.754,(b-a)/n-.029,.332,'68858b')
        for z in (.203,h*.61,h-.185):
            quad(q,(a+b)*.5,.058,z,b-a,.082,shade(tone,.816))


def showcase(f,w,tone):
    """Clear space for stock behind genuine display glazing."""
    half=.5*w
    timber=layer(f,'Timber')
    timber.b(0,-.39,.543,w,.917,.101,'b98658')
    timber.b(0,-.406,2.433,w,.904,.092,'a37650')
    quad(timber,0,-.856,1.47,w,1.987,'735742',True)
    for s in (-1,1):
        x=s*half
        timber.q((x,0,.518),(x,-.869,.518),(x,-.869,2.423),(x,0,2.423),'8e6b49')
        trim(timber,x,.001,1.261,.084,2.522,.121,tone)
    trim(timber,0,0,.297,w,.594,.069,tone)
    trim(timber,0,.02,.576,w+.061,.072,.144,'ead1ad')
    trim(timber,0,.002,2.425,w+.086,.144,.138,tone)
    quad(layer(f,'Glass'),0,.026,1.48,w,1.783,'b1ccca',True)
    quad(timber,0,.052,2.071,w,.046,tone)
    n=max(1,round(w/1.322))
    for j in range(1,n):quad(timber,w*(j/n-.5),.061,1.485,.052,1.804,tone)


def plinth(f,l,r,h,low,col,rng):
    """Wind-worn whitewash following the top course on the stone base."""
    if r-l<=.003:return
    quad(layer(f,'Stone'),(l+r)/2,0,(low+.383)*.5,r-l,.383-low,'b2a58f',True)
    quad(f,(l+r)/2,0,(h+.383)*.5,r-l,h-.383,col,True)
    if r-l<1.284:return
    quad(f,(l+r)/2,.009,.415,r-l,.068,shade(col,.878))
    # Small irregular broken areas of wash, with a lighter edge on the plaster.
    n=min(5,ceil((r-l)/3.84))
    for j in range(n):
        x=l+(r-l)*(j+rng.uniform(.27,.71))/n
        span=rng.uniform(.224,.704)
        h1=.432+rng.uniform(.056,.168)
        a=(x-span*.53,.016,.394)
        b=(x-span*.24,.016,h1-.039)
        c=(x+.041,.016,h1)
        d=(x+span*.39,.016,.394)
        f.q(a,b,c,d,'b6a48b')
        f.tri(c,(x+.168,.017,h1-.018),d,'c5b295')


def slots_for(info,edge,k):
    # All positions below are measured from the start of this oriented edge.
    blocked=[]
    slots=[]
    origin=edge.project(Point(info['f'].x,info['f'].y))
    for l,r,aux in info['reserved'].get(edge,()):
        if aux:
            kind,x,w=aux
        else:
            kind='gate' if k in (2303,2399) else 'entry'
            x,w=origin,info['width']
        blocked.append((l-.123,r+.123))
        slots.append((kind,x,w))
    if edge==info['edge']:
        if k==2399:
            slots.append(('gate',origin+5.12,3.64))
            blocked.append((origin+2.967,origin+7.211))
        if info['shop']:
            for a,b in info['bays']:
                slots.append(('display',origin+(a+b)/2,b-a))
                blocked.append((origin+a-.142,origin+b+.142))
    return slots,blocked


def wall(p,f,edge,info,floors,h,col,z,rng):
    k=p['id']
    tone=info['color']
    main=edge==info['edge']
    L=edge.length
    low=min(-.42,min(z(*f.at(x,0)[:2])for x in (0,L/2,L))-f.h-.198)
    slots,blocked=slots_for(info,edge,k)
    spans=[(0,L)]
    for kind,x,w in slots:
        q=f.sub(x,0)
        if kind=='display':
            spans=cut(spans,x-w/2,x+w/2)
            quad(q,0,0,low/2,w,-low,'afa188',True)
            quad(q,0,0,(h+2.394)/2,w,h-2.394,col,True)
            showcase(q,w,tone)
        elif kind in ('gate','gdoor'):
            door=next(((u,v)for name,u,v in slots if name=='entry'),None)
            l=r=-w/2
            if door and abs(x-door[0])<w/2:
                l=door[0]-x-door[1]/2-.121
                r=door[0]-x+door[1]/2+.121
            gate(q,w,4.90 if k==2303 else 2.826 if k==2399 else 2.519,tone,l,r)
        else:
            entry(q,w,tone,kind=='entry' and info['shop'])
            if kind=='bstep':site.landing(q,w,z,back=True)
    for a,b in spans:
        if slots:
            quad(layer(f,'Stone'),(a+b)/2,0,low/2,b-a,-low,'afa188',True)
            quad(f,(a+b)/2,0,h/2,b-a,h,col,True)
        else:plinth(f,a,b,h,low,col,rng)
    if L<1.293 or p['kind'] in ('temple','shed'):return
    busy=p['kind'] in ('school','hospital') or k in (2277,2421,62)
    hut=p['kind']=='ware'
    for floor in range(floors):
        spans=[(.124,L-.124)]
        if not floor or k==2303:
            for l,r in blocked:spans=cut(spans,l,r)
        for a,b in spans:
            if b-a<1.089:continue
            wide=busy or hut
            pitch=2.596 if busy else 3.117 if main else 4.074
            n=max(1,round((b-a)/pitch))
            cell=(b-a)/n
            for j in range(n):
                x=a+(j+.5)*cell
                if not free(f,x,.522,k):continue
                if not main and not busy and not free(f,x,1.197,k):continue
                detail=2 if main else 1 if free(f,x,2.7,k) else 0
                if not floor and main and info['shop']:continue
                bal=(main and floor and not wide and j==(k+floor)%n and
                     (k+floor*7)%5 in (1,3) and cell>2.24 and
                     all(free(f,x+offset,.867,k) for offset in (-1,0,1)))
                w=min(1.077,cell*.438)
                if wide:w=min(cell-.28,2.39 if busy else 1.667)
                if not wide and w<.66:
                    detail=0
                    w=cell*.61
                height=2.294 if bal else 1.746 if busy else 1.363+.087*sin(.163*k)
                if hut:height=.934
                sill=.129 if bal else .744 if busy else 1.393 if hut else .927
                q=f.sub(x,0,3*floor+sill)
                casement(q,w,height,tone,(j+floor+k+round(f.a*3))%2,detail,wide)
                if bal:balcony(f.sub(x,0,3*floor),min(cell-.129,2.694),rng)


def step(f,w,z,shop):
    dh=f.h-z(*f.at(0,.631)[:2])
    if not shop or abs(dh)>.282:
        site.landing(f,w,z,shop)
        return
    layer(f,'Stone').b(0,.229,-.16,w+.398,.526,.319,'c4b39a',True)


def special(k,a,info,h,total):
    f=info['f']
    q=Frame(a['x'],a['y'],f.h,a['angle'],'Iron')
    if k==2232:
        roof=layer(f,'Roofs')
        roof.b(0,.816,2.931,5.045,1.792,.192,'ab6645')
        for x in (-2.337,2.337):
            layer(f,'Walls').b(x,1.502,1.412,.204,.208,2.824,WHITE,True)
            f.rod((x,.126,2.862),(x,1.478,2.017),.078,WHITE,n=5)
    elif k==2233:
        # Anemometer on the school weather room.
        q.rod((0,0,total-.453),(0,0,total+.974),.041,IRON,n=6)
        for i in range(3):
            vane=q.sub(0,0,total+.873,tau*i/3)
            vane.rod((0,0,0),(0,.519,0),.026,IRON,n=5)
            vane.rod((-.069,.519,0),(.068,.519,0),.039,'b47348',.124,n=8)
    elif k==2303:
        layer(f,'Iron').b(0,.207,5.19,6.61,.403,.186,IRON)
        for x in (-2.782,2.782):f.b(x,.118,2.507,.153,.189,5.014,IRON)
    elif k==2277:
        for x in (-8.74,-4.73,0,4.73,8.74):
            f.rod((x,.038,5.968),(x,0,6.344),.092,IRON,n=4)
    elif k==2399:
        for x in (0,5.12):
            layer(f,'Paint').rod((x,.183,2.933),(x,.183,3.038),.122,'b74e39',.071,n=8)


def watchhouse(p,base,levels,z):
    a=p['parts'][0]
    x,y=p['door']
    f=Frame(a['x'],a['y'],base,atan2(y-a['y'],x-a['x'])-pi/2,'Roofs')
    half=4.5*cos(pi/8)
    w=9*sin(pi/8)
    for i in range(8):
        e=f.sub(0,0,0,i*pi/4).sub(0,half,key='Walls')
        low=min(-.32,z(e.x,e.y)-base-.25)
        quad(e,0,0,(3.2+low)/2,w,3.2-low,'ebd6b1',True)
        if not i:
            entry(e,1.08,paint(p['id']))
            site.landing(e,1.08,z)
        else:casement(e.sub(0,0,.729),w-.367,1.949,WHITE,i%2,1,True)
        trim(e,-w/2,0,1.579,.139,3.217,.123,WHITE)
        r=layer(e,'Roofs')
        r.tri((-w*.538,.315,3.13),(0,-half,levels[p['id']][3]),(w*.538,.315,3.13),'ae6746')
        quad(e,0,.316,3.075,w*1.076,.146,'8e523c')


def build(p,g,levels,z):
    k=p['id']
    if k in SKIP:return
    base=levels[k][0]
    if k==16129:return abandoned_shed(p['parts'][0],base,z)
    if k==2421:return watchhouse(p,base,levels,z)
    rng=Random(k*713)
    info=frontage(p,g,levels)
    floors,h,total=heights(p,levels)
    col=rng.choice(LIME) if k%12 else 'cf8a5c'
    if k in (2289,2232,2233,64):col='ecdbbe'
    if k==2399:col='d7936e'
    material='Timber' if p['kind']=='shed' and k%3 else 'Walls'
    if material=='Timber':col=rng.choice(('b4936c','b69168','b79b78'))
    if p.get('street') in ('海星石阶','灯塔石阶'):_steps[k]=info['f']
    for edge in edges(g):
        wall(p,along(edge,base,material),edge,info,floors,h,col,z,rng)
    if k not in (2303,2399) and p['kind'] not in ('shed','temple'):
        step(info['f'],info['width'],z,info['shop'])
    tiles=rng.choice(TILES)
    wings=[dict(a,color=shade(tiles,1-.037*i))for i,a in enumerate(p['parts'])]
    site.roofs(dict(p,parts=wings),base,h,total,dict(info,shop=False),material,col,rng)
    special(k,wings[0],info,h,total)
    site.fixtures(k,total,base)

def _unfinished_dinghy(f):
    """Keel, steamed frames and staggered lapstrake planks on two cradles."""
    for x in (-.586,.586):
        for sign in (-1,1):
            f.rod((x,sign*.423,.068),(x,sign*.138,.476),.062,'756046',n=4)
        f.b(x,0,.418,.113,.806,.091,'986644',True)
        f.b(x,0,.292,.072,.623,.088,'8b673d')
    def at(t,j,lip=0):
        r=abs(j)
        x=(1.032+.094*r)*t
        y=(.032+.373*(1-t*t)*(.52+.48*r))*sin(j*1.44)
        z=.508+.45*r**1.79+.157*t*t+.06*t
        return x,y+(lip if j>0 else -lip),z
    rail='45827f'
    for i in range(12):
        t,u=i/6-1,(i+1)/6-1
        f.rod(at(t,0),at(u,0),.054,'a86c42',n=5)
        for side in (-1,1):
            for j in range(4):
                # No top two strakes on the open face, so the ribs show.
                if side>0 and (j==3 or j==2 and i<8):continue
                lo,hi=side*j/4,side*(j+1)/4
                a,b=at(t,lo,.016),at(u,lo,.016)
                c,d=at(u,hi,.023),at(t,hi,.023)
                f.q(a,b,c,d,('b86c43','d9945f','efbd80','d8975f')[j],True)
                f.rod(d,c,.013,'915337',n=4)
            if side<0 or i<4 or i>=8:
                f.rod(at(t,side),at(u,side),.028,rail if side<0 else 'eeb477',n=5)
    for i in range(11):
        for j in range(-4,4):
            f.rod(at(i/5-1,j/4),at(i/5-1,(j+1)/4),.023,'f0bc79',n=4)
    f.b(-.307,0,.837,.182,.722,.037,'d8995a')
    f.b(.615,0,.862,.158,.568,.034,'dca469')


def _tin(f,x0,x1,tip,high,end,tone):
    """Corrugated iron strips, rolled tips and orange salt rust at the torn edge."""
    n=round((x1-x0)/.122)
    previous=None
    for i in range(4*n+1):
        t=i/(4*n)
        x=x0+(x1-x0)*t
        wave=.018*(1-cos(i*pi/2))
        z=high+wave
        tail=end+wave+.018*sin(17*t)
        y=tip+.012*cos(23*t)
        rust=.058+.053*sin(i*.87)
        profile=[(x,0,z),(x,y*(1-rust),tail+(z-tail)*rust),
                 (x,y,tail),(x,y,tail-.025)]
        if previous:
            for j in range(3):
                c=tone if j==0 else 'b6663f' if (i//3)%4 else 'c28258'
                f.q(previous[j],profile[j],profile[j+1],previous[j+1],shade(c,.985+.054*sin(i*1.571)))
        previous=profile


def abandoned_shed(a,base,z):
    """Survey 16129. Open towards the park. Broken end hangs below the tin."""
    f=Frame(a['x'],a['y'],base,a['angle']+pi,'Timber')
    rng=Random(16129)
    old='7d573e'
    wood=('9a7459','ac805a','ad8466','97735d','77908a','91a69a')
    # Four shoes follow the local grade. No solid box across the open bay.
    root=min(-.32,min(z(*f.at(x,y)[:2])-base for x in (-1.19,1.19)for y in (-.995,.995))-.183)
    layer(f,'Stone').b(0,0,(root+.06)/2,2.55,2.159,.06-root,'b5a892',True)
    for j in range(11):
        f.b(0,(j-5)*.19,.083,2.518,.187,.043,rng.choice(wood[:4]))
    for sign in (-1,1):
        x=1.196*sign
        for y in (-.986,.986):
            height=2.693 if y<0 else 2.217 if sign<0 else 1.914
            f.b(x,y,height/2,.156,.157,height,old,True)
            layer(f,'Iron').b(x,y,.246,.174,.176,.201,'a76443')
        f.b(x,0,1.164,.106,1.992,.098,'986846',True)
        f.b(x,0,1.752,.152,.169,3.46,old,True)
        f.rod((x,-1.107,2.616),(x,0,3.394),.098,'9a6544',n=4)
        f.rod((x,.011,3.394),(x,.934,1.931 if sign>0 else 2.142),.091,old,n=4)
        for j in range(7):
            y=-.879+j*.251
            if j==5 and sign<0:continue
            h=rng.uniform(1.618,2.334) if j<4 else rng.uniform(.793,1.46)
            f.b(x+sign*.079,y,.086+h/2,.048,.225,h,rng.choice(wood))
    # Planks at the back have shrunk away from one another. Two are missing.
    for j in range(13):
        if j in (3,10):continue
        x=(j-6)*.192
        h=rng.uniform(2.357,2.621) if j!=8 else 1.13
        f.b(x,-1.021,.091+h/2,.17,.056,h,rng.choice(wood))
    for h in (.273,1.749,2.554):
        f.b(0,-.942,h,2.551,.086,.108,old,h<2)
    f.rod((-1.135,-.877,.269),(.991,-.877,1.739),.064,'b38d64',n=4)
    f.b(0,0,3.37,2.712,.134,.153,'73513b')
    # Surviving ridge and broken front lintel, with exposed splinters.
    ends=[((-1.243,.986,2.132),(-.224,.961,1.957)),((1.223,.986,1.848),(.144,1.006,1.533))]
    for j,(u,v) in enumerate(ends):
        f.rod(u,v,.124,old,n=4)
        for m in range(7):
            x,y,h=v
            s=1 if j==0 else -1
            f.rod((x-s*.088,y+.06*sin(m),h+.056*cos(m)),
                  (x+s*rng.uniform(.024,.162),y+.073*sin(m),h+.105*cos(m)),
                  .031,'d59b61',.003,n=4)
    _tin(layer(f,'Iron'),-1.341,1.349,-1.166,3.451,2.656,'73949a')
    _tin(layer(f,'Iron'),-.128,1.341,1.137,3.435,1.769,'849fa1')
    _tin(layer(f,'HingeTin'),-1.349,-.161,1.169,3.47,2.257,'629299')
    for x in (-1.169,-.425):
        layer(f,'Iron').rod((x-.066,0,3.47),(x+.066,0,3.47),.053,'a1603e',n=7)
    _unfinished_dinghy(f.sub(0,-.021,.036))
    # Beach grass and young vine leaves at the damp feet of the posts.
    plants=layer(f,'Shrubs')
    for x,y in ((-1.153,1.036),(.991,.958),(-1.199,-.878),(.88,-.745)):
        for j in range(14):
            q=plants.sub(x,y,.062,j*2.413)
            h=rng.uniform(.158,.534)
            leaf=rng.choice(('738e46','aab850','89a448','77954f'))
            q.tri((-.048,0,0),(.041,0,.004),(.021,.172,h),leaf)
        for j in range(6):
            q=plants.sub(x,y,.121+j*.055,j*2.375)
            q.q((0,0,0),(-.083,.078,.092),(.011,.162,.105),(.082,.073,.064),'8aad53')
