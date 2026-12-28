"""Open tropical houses, with a clear path to the woven bedroom screen."""
from math import ceil, cos, dist, pi, sin, tau
from random import Random
import shapely as sh
from shapely.geometry import Polygon, Point, LineString
import architecture as site
from architecture import along, edges, free, layer, mix, quad, trim
from mesh import Frame, shade

WOOD='7a5b3c'
POST='795338'
OPEN={120,2074,2306,2384,2406,2426,13181,13366,13570,16693}
REED=('c79a58','d3ab6c','b19769','ae8550')
ROOF=('a89d88','b7aa93','a39786','b7ac96','b1a699','a59a89')
WASH=('e9e0cd','e8d5c2','dfe0cb','eee1cc')
CUSHIONS=('4e8f87','ddae5e','bb6148','657e93','dd9b6f','7a9f6d')


def hip(f,w,d,h,top,tone,vent):
    """Overlapping split shakes. A smaller separate cap shades the vent."""
    if w<d:
        f=f.sub(0,0,0,pi/2)
        w,d=d,w
    ridge=max(.013,w-d)
    wood=layer(f,'Timber')
    def tier(X,Y,z,U,V,H,upper):
        slope=H-z
        for i in range(4):
            if i%2:l,r,b,c=Y,X,V,U
            else:l,r,b,c=X,Y,U,V
            a=f.sub(0,0,0,pi*.5*i)
            q=layer(a,'Timber')
            bottom=shade(tone,.691)
            left=(-l,r,z)
            right=(l,r,z)
            p=(-b,c,H)
            t=(b,c,H)
            n=max(2,min(18,round(dist((0,r,z),(0,c,H))/.347)))
            for j in range(n):
                l0,r0=mix(left,p,j/n),mix(right,t,j/n)
                l1,r1=mix(left,p,(j+1)/n),mix(right,t,(j+1)/n)
                sink=.021 if j+1<n else .009
                l1,r1=(*l1[:2],l1[2]-sink),(*r1[:2],r1[2]-sink)
                a.q(l0,l1,r1,r0,shade(tone,.974+.038*cos(j*7.462+i)))
                a.q(l0,r0,(*r0[:2],r0[2]-.025),(*l0[:2],l0[2]-.025),shade(tone,.773))
            q.q((-l,r,z-.107),(l,r,z-.107),(b,c,H-.107),(-b,c,H-.107),bottom)
            quad(q,0,r+.001,z-.058,l*2,.113,'8d6947')
            a.rod(left,p,.066,shade(tone,.917),.045,n=5)
            if upper and slope>.84:
                for j in range(-1,2):
                    q.rod((l*.53*j,r-.139,z-.109),(b*.53*j,c,H-.113),.056,WOOD,n=4)
    if vent:
        upper=h+(top-h)*.614
        y=d*.392
        x=ridge+y
        tier(w,d,h,x,y,upper,False)
        for s in (-1,1):
            for t in (-1,1):
                wood.b(s*(x-.078),t*(y-.078),upper+.031,.114,.114,.83,POST)
            wood.b(0,s*y,upper-.046,x*2,.141,.162,WOOD)
            wood.b(s*x,0,upper-.046,.141,2*y,.162,WOOD)
        tier(x+.296,y+.296,upper+.324,ridge,.001,top,True)
    else:tier(w,d,h,ridge,.001,top,True)
    f.b(0,0,top-.051,ridge*2+.096,.153,.102,shade(tone,.91))


def water_jar(f,rng):
    clay=layer(f,'Props')
    r=rng.uniform(.264,.343)
    tone=shade('a8643f',rng.uniform(.926,1.108))
    rings=[(0,.67),(.067,.713),(.357,1),(.566,.905),(.693,.534),(.731,.601),(.767,.58),(.757,.446),(.652,.411)]
    for i,((z,a),(h,b)) in enumerate(zip(rings,rings[1:])):
        # No cylinder caps: the top is hollow up to the surface of the water.
        def point(j,radius,height):
            return r*radius*cos(j*pi/6),r*radius*sin(j*pi/6),height*r/.304
        for j in range(12):
            clay.q(point(j,a,z),point(j+1,a,z),point(j+1,b,h),point(j,b,h),
                   shade(tone,(.873,1,1.037,1,.821,.947,1.163,.654)[i]))
    clay.rod((0,0,r*2.122),(0,0,r*2.157),r*.421,'548582',n=12)


def hanging_bed(f,length,tint):
    # The ropes share a load-bearing post with the edge of the screen.
    for s in (-1,1):
        x=s*length/2
        f.b(x,0,1.44,.116,.132,2.891,POST,True)
        f.rod((x,0,1.77),(x*.772,0,1.19),.026,'e5c790',n=5)
        f.rod((x,0,1.725),(x,0,1.8),.098,'be9960',n=7)
    cloth=layer(f,'Props')
    def at(t,s):
        return t*.386*length,s*(.04+.405*(1-t*t)),.512+.674*t*t+.164*s*s*(1-t*t)
    for i in range(10):
        u,v=i/5-1,(i+1)/5-1
        for j in range(6):
            l,r=j/3-1,(j+1)/3-1
            col='f1d7a1' if j in (1,4) else tint
            cloth.q(at(u,l),at(v,l),at(v,r),at(u,r),col)
        for s in (-1,1):f.rod(at(u,s),at(v,s),.016,'dfb881',n=4)


def cushion(f,x,y,a,tone):
    p=f.sub(x,y,.015,a,key='Props')
    def ring(z,w):
        return [(i*w,j*w,z)for i,j in ((-.76,-1),(.76,-1),(1,-.76),(1,.76),(.76,1),(-.76,1),(-1,.76),(-1,-.76))]
    a,b,c=ring(0,.263),ring(.075,.318),ring(.143,.28)
    for j in range(8):
        p.q(a[j-1],a[j],b[j],b[j-1],shade(tone,.786))
        p.q(b[j-1],b[j],c[j],c[j-1],tone)
        p.tri(c[j-1],c[j],(0,0,.112),shade(tone,1.077))


def pendant(f,drop):
    f.rod((0,0,2.914),(0,0,drop+.223),.017,WOOD,n=4)
    f.rod((0,0,drop+.061),(0,0,drop+.237),.29,'b28a50',.096,9)
    f.rod((0,0,drop+.054),(0,0,drop+.091),.303,'745032',.286,9)
    layer(f,'PorchLight').ball(0,0,drop,.119,'ffd68b',rz=1.08,n=6)


def screen(f,w,tone):
    """Woven partition, narrower than the house where the rear room steps in."""
    q=layer(f,'Timber')
    quad(q,0,0,1.346,w,2.69,tone,True)
    for j in range(15):
        z=.084+j*.179
        quad(q,0,.014,z,w,.089,shade(tone,1.062 if j%2 else .899))
    n=ceil(w/.207)
    for j in range(n):
        x=w*((j+.5)/n-.5)
        quad(q,x,.019,1.346,.031,2.692,shade(tone,.856 if j%2 else 1.079))
    for s in (-1,1):
        q.b(s*w*.5,0,1.444,.093,.102,2.895,WOOD,True)
        q.b(0,0,1.348+s*1.279,w,.077,.118,POST)


def living(p,g,info,rng):
    """Use the actual wall depth along the doorway for the front room."""
    f=info['f']
    def ray(u):
        line=LineString([f.at(u,v)[:2]for v in (-.04,-42)])
        hit=line.intersection(g)
        return next((l.length for l in sh.get_parts(hit)if l.distance(Point(f.at(u,-.05)[:2]))<.02),0)
    def limits(y):
        line=LineString([f.at(u,y)[:2]for u in (-40,40)])
        pieces=sh.get_parts(g.intersection(line))
        hit=min(pieces,key=lambda x:x.distance(Point(f.at(0,y)[:2])),default=None)
        if hit is None:return 0.,0.
        a,b=sorted([(x-f.x)*f.c+(v-f.y)*f.s for x,v in hit.coords])
        return a+.159,b-.159
    d=ray(0)
    if d<2.84:return
    depth=d*rng.uniform(.506,.627)
    left,right=limits(-depth)
    if p['id']!=2426:
        for a,b in ((left,-.555),(.555,right)):
            if b-a>.289:screen(f.sub((a+b)*.5,-depth),b-a,rng.choice(REED))
    near,far=limits(-.622)
    l,r=max(left,near),min(right,far)
    side=1 if r>-l else -1
    # A bed runs down one side, leaving a straight walk through the front room.
    length=min(3.626,depth-.43)
    if length>1.74:
        ux=l+.581 if side>0 else r-.581
        if abs(ux)<1.029:ux=r-.581 if side>0 else l+.581
        enclosure=Polygon([f.at(x,y)[:2] for x,y in ((ux-.48,-.24),(ux+.48,-.24),
                            (ux+.48,-length-.24),(ux-.48,-length-.24))])
        if g.covers(enclosure) and abs(ux)>.933:
            hanging_bed(f.sub(ux,-length/2-.24,0,pi/2),length,rng.choice(CUSHIONS))
    if p['id']==2426:return
    x=side*min(2.024,max(-l,r)*.524)
    y=-depth*.52
    f0=f.sub(x,y)
    if abs(x)>1.042 and depth>2.45:
        f0.b(0,0,.386,1.07,.702,.081,'ab7f50',True)
        for u in (-.422,.422):f0.b(u,0,.179,.089,.486,.357,POST)
        for s in (-1,1):cushion(f0,rng.uniform(-.15,.15),s*.806,.148*s,rng.choice(CUSHIONS))
        layer(f0,'Props').rod((0,0,.428),(0,0,.473),.141,'89a393',.163,n=10)
        for u in (-1,1):f0.rod((u*.285,.062*u,.437),(u*.285,.062*u,.554),.057,'b5673d',.064,7)
    f.b(0,y,2.946,max(.35,r-l),.117,.133,WOOD)
    pendant(f0,2.15)


def deck(f,z,p,survey,overwater):
    floor=Frame(h=f.h,key='Timber')
    floor.flat(survey,0,'b38558',True)
    if overwater:floor.flat(survey,-.147,'835c40')
    # Anchor to independent piles in the lagoon. At grade the trim hides the
    # change in height, keeping the floor horizontal on a sloping garden.
    for e in edges(survey):
        q=along(e,f.h,'Timber')
        n=ceil(e.length/2.631)
        quad(q,e.length*.5,0,-.089,e.length,.178,WOOD)
        if overwater:
            for j in range(n):
                x=e.length*j/n
                b=min(-.53,z(*q.at(x,0)[:2])-f.h-.313)
                if f.h<2:b=min(-f.h-.433,b)
                q.rod((x,0,b),(x,0,-.08),.132,'7a5841',.122,7,True)
                q.rod((x,0,-.298),(x,0,-.197),.143,'b88654',n=7)
        else:
            low=min(-.487,min(z(*q.at(x,0)[:2]) for x in (0,e.length*.5,e.length))-f.h-.23)
            quad(layer(q,'Stone'),e.length*.5,0,(low-.178)*.5,e.length,-low-.178,'ac9a7c',True)


def flank(k,f,length,opening,col,shutters,clear,spans,rng):
    q=layer(f,'Timber')
    q.b(length*.5,0,2.848,length+.098,.159,.264,WOOD)
    def post(x):
        q.b(x,0,1.54,.128,.139,3.081,POST,True)
        q.b(x,0,2.681,.162,.169,.108,'ac8051')
    post(0)
    if opening:
        # Covered market fronts and the mechanic's shed have unobstructed bays.
        n=ceil(length/(7.966 if k==2306 else 5.311))
        for j in range(1,n):
            x=length*j/n
            if abs(x-opening)>.98:post(x)
        return
    for a,b in spans:
        if b-a<.121:continue
        if a>.045:post(a)
        if b<length-.045:post(b)
        n=max(1,round((b-a)/2.971))
        for j in range(n):
            w=(b-a)/n
            l=a+j*w
            x=l+w/2
            if j:post(l)
            f.b(x,-.034,.47,w,.139,.94,col,True)
            q.b(x,-.019,.967,w,.18,.078,'986e48')
            if w<.663 or not clear(x):
                quad(q,x,0,1.842,w,1.714,rng.choice(REED))
                for z in (1.331,1.837,2.346):quad(q,x,.031,z,w,.052,WOOD)
            else:
                X,Y,H=f.at(x,.101,2.67)
                shutters.append([k,X,Y,H,-f.s,f.c,w-.111,1.654])


def damaged(p,base,z):
    """The hit piling still carries its load via two pale, recent braces."""
    a=p['parts'][0]
    q=Frame(a['x'],a['y'],base,a['angle'],'Timber')
    h=1.14
    for x in (-1.478,1.478):
        for y in (-1.223,1.223):
            bent=x>0 and y>0
            tx=x-.481 if bent else x
            ty=y-.203 if bent else y
            low=min(-.264,z(*q.at(x,y)[:2])-base-.394)
            q.rod((x,y,low),(tx,ty,h),.128,'785841',.116,8,True)
            q.rod((x,y,low),(x,y,-.018),.134,'57705b',n=8)
    q.b(0,0,h,3.38,2.755,.178,'916a4b',True)
    for j in range(13):
        q.b((j-6)*.253,0,h+.11,.25,2.686,.065,'bd956a')
    for s in (-1,1):
        q.b(0,s*1.167,h-.134,3.344,.174,.181,'78523b')
        q.b(s*1.452,0,h-.145,.186,2.682,.173,'775641')
        for t in (-1,1):
            q.b(s*1.43,t*1.171,2.078,.125,.124,1.96,POST)
    for u,v in (((.303,1.28,-.077),(1.447,1.265,1.042)),
                ((1.544,.043,-.13),(1.525,1.157,1.037))):
        q.rod(u,v,.093,'e4be7e',.097,5,True)
        layer(q,'Iron').rod((v[0],v[1]-.07,v[2]),(v[0],v[1]+.08,v[2]),.034,'667c79',n=6)
    for j in range(4):q.b(0,-1.191,1.341+.244*j,2.968,.071,.217,'948876')
    hip(layer(q,'Roofs'),1.879,1.565,2.978,4.,'a19684',False)


def build(p,g,levels,z,info,shutters,surfaces):
    k=p['id']
    a=p['parts'][0]
    base,_,h,total,_=levels[k]
    kind=p['kind']
    rng=Random(k*471)
    if k==3703:return damaged(p,base,z)
    if kind=='pdeck':
        q=Frame(a['x'],a['y'],base,a['angle'],'Stone')
        q.b(0,0,-.137,a['w'],a['d'],.264,'baa78c',True)
        return
    if kind=='silo':
        q=Frame(a['x'],a['y'],base,a['angle'],'Iron')
        q.rod((0,0,-.586),(0,0,h),a['w']/2,'7fa8a0',n=28,solid=True)
        for j in range(5):
            b=j*h*.243
            q.rod((0,0,b),(0,0,b+.127),a['w']/2+.089,'627c79',n=28)
        site.round_roof(q,a['w'],a['d'],h,total,'8aaba5')
        return
    if (kind in ('shed','temple','ware') and k not in OPEN) or k==16694:
        r=dict(p,parts=[dict(u,color='a99b82') for u in p['parts']])
        return site.build(r,g,levels,z)
    f=info['f']
    col=rng.choice(WASH)
    trade=info['shop']
    water='水上' in p.get('use','') or k in (2074,2294)
    deck(f,z,p,g,water)
    for e in edges(g):
        q=along(e,base,'Walls')
        main=e==info['edge']
        x=e.project(Point(f.x,f.y)) if main else 0
        exposed=k in OPEN or kind=='canopy' or (main and trade) or (k in (119,2075) and not main)
        slots=[(0,x-.686),(x+.686,e.length)] if main else [(0,e.length)]
        flank(k,q,e.length,(x or -3) if exposed else None,col,shutters,
              lambda x:free(q,x,1.37,k) and not g.contains(Point(q.at(x,1.319)[:2])),slots,rng)
    if not trade and k not in OPEN and kind in ('hut','hospital'):
        living(p,g,info,rng)
    elif k==2426:
        b=Frame(a['x'],a['y'],base,a['angle'],'Timber')
        hanging_bed(b,3.572,'8aa99f')
    elif kind=='school':
        b=Frame(a['x'],a['y'],base,a['angle'],'Timber')
        for x in (-2.58,0,2.58):
            for y in (-1.37,.53):
                b.b(x,y,.681,1.656,.683,.071,'c9965c')
                b.b(x,y+.679,.379,1.576,.27,.09,'9e7148')
                for s in (-1,1):
                    b.b(x+s*.663,y,.332,.082,.569,.66,WOOD)
                    b.b(x+s*.603,y+.679,.19,.081,.197,.38,WOOD)
        b.b(0,-a['d']*.5+.164,1.434,4.58,.13,1.89,WOOD)
        b.b(0,-a['d']*.5+.247,1.443,4.418,.071,1.742,'365957')
    if not water and k not in OPEN and p.get('door'):
        site.landing(f,1.244,z,trade)
    if kind in ('hut','hospital') and not trade and k not in OPEN:
        # A pot on the inside of the dripline, away from the door runway.
        side=1 if info['right']>-info['left'] else -1
        outer=max(-info['left'],info['right'])
        n=rng.choice((1,1,2,2,3))
        for j in range(n):
            x=side*(outer-.536-.728*j)
            if abs(x)<1.283:break
            pt=Point(f.at(x,.486)[:2])
            if not water and free(f,x,.486,k) and not g.contains(pt) and (surfaces is None or
                    not len(surfaces.query(pt,predicate='dwithin',distance=.387))):
                water_jar(f.sub(x,.486,z(pt.x,pt.y)-base-.03),rng)
            elif g.covers(Point(f.at(x,-.415)[:2])):
                water_jar(f.sub(x,-.415),rng)
    shade_tint=rng.choice(ROOF)
    for j,b in enumerate(p['parts']):
        roof=Frame(b['x'],b['y'],base,b['angle'],'Roofs')
        if k==13366:
            X,Y=b['w']/2+.223,b['d']/2+.18
            roof.q((-X,-Y,3.05),(X,-Y,3.05),(X,Y,total),(-X,Y,total),'91aaab')
            layer(roof,'Iron').b(0,-Y,3.007,2*X,.184,.205,'627971')
            continue
        if k in (2384,2406,16693,13181):
            roof=layer(roof,'Straw')
            shade_tint='bba16b'
        W,D=b['w']/2,b['d']/2
        ext=.939 if not j else .557
        if not all(free(roof,x,y,k) for x,y in ((W+ext,0),(-W-ext,0),(0,D+ext),(0,-D-ext))):
            ext=.378
        vent=not j and (W*D>=20.15 or k in (118,119,2294)) and total>5
        hip(roof,W+ext,D+ext,2.861,total if not j else 2.911+.716*(total-2.911),
            shade(shade_tint,1-.047*j),vent)
