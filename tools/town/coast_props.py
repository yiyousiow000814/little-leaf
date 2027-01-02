"""Outdoor details for the seaside town. Survey XY, local Z above the ground."""
from math import ceil, cos, floor, sin, pi, sqrt, tau
from random import Random

import shapely as sh

from gardens import Model, line
from mesh import Frame, shade
from things import column, oval, SIDES


KINDS=frozenset('toro rocks goal kite windsock hydrant telescope potstack rb_10 rb_26'.split())
BLUE,GREEN,RED,GOLD,WHITE='2f6f86','3f7a5e','a5452f','d9a03c','f9eed3'
CORAL,INK,BRASS,WOOD='df6041','344956','d8b16e','87573b'
STONE,REED,FOAM='a59c89','789456','c7e4db'
_ground=_deck=None


def setup(place,topo):
    from coast_port import surface
    global _ground,_deck
    _ground=topo.z
    _deck=surface(place,topo)


def lantern(f,rng):
    # Broad, lifted eaves over the amber inset of an octagonal garden lantern.
    c=rng.choice((STONE,'a6a18e','969788','aca693'))
    h=rng.uniform(.62,.87)
    column(f,0,0,-.23,.36,.351,shade(c,.76),.279)
    column(f,0,0,.13,h-.13,.168,c,.127)
    column(f,0,0,h-.064,.127,.196,shade(c,.82),.316)
    column(f,0,0,h+.063,.069,.341,c)
    f.b(0,0,h+.317,.391,.391,.376,'ffda89')
    for s in SIDES:
        for t in SIDES:
            f.b(.199*s,.199*t,h+.317,.077,.077,.391,shade(c,.79))
    q=f.sub(0,0,h+.501,pi/8)
    column(q,0,0,-.03,.072,.408,shade(c,.68),.485)
    column(q,0,0,.042,.08,.485,c,.241)
    column(q,0,0,.122,.117,.241,shade(c,1.12),.106)
    oval(q,0,0,.296,.087,.087,.105,c)
    if rng.random()<.41:
        oval(q,.211,.177,.11,.139,.112,.037,REED)


def rocks(f,rng):
    # Stepped, lopsided faces and a continuous darker tide line.
    for i in range(6):
        a=tau*i/5
        r=rng.uniform(.36,.62) if i else .948
        x,y=(cos(a)*1.046,sin(a)*1.024) if i else (0,0)
        q=f.sub(x,y,f.grade(x,y),rng.random()*pi)
        h=r*rng.uniform(.82,1.28)
        w=[rng.uniform(.76,1.07) for _ in range(7)]
        top=shade(STONE,rng.uniform(.95,1.12))
        prev=None
        for size,z,offset,color in [(1,-.54,0,None),(.978,.184,0,'637568'),
                                   (.811,.68,.064,'868777'),(.51,.907,.13,STONE)]:
            pts=[(r*(size*w[j]*cos(j*tau/7)+offset),r*size*w[j]*sin(j*tau/7),
                  z*h+.036*sin(j*2)) for j in range(7)]
            if prev is None:
                pts=[(u,v,min(t,q.grade(u,v)-.051)) for u,v,t in pts]
            if prev:
                for j in range(7):q.q(prev[j-1],prev[j],pts[j],pts[j-1],color)
            prev=pts
        for j in range(7):q.tri(pts[j-1],pts[j],(.146*r,0,h),top)


def goal(f):
    # The map marker is the centre of the mouth. Net depth runs towards +X.
    width=2.195
    # The brick path cuts across the rear of the north goal.
    depth=1.293 if f.y<10800 else 1.747
    for s in SIDES:
        y=width*s
        f.rod((0,y,f.grade(0,y)-.066),(0,y,2.303),.079,WHITE,n=8)
        line(f,[(0,y,2.261),(.696,y,2.097),(depth,y,f.grade(depth,y)+.029),
                (0,y,f.grade(0,y)+.029)],.042,BLUE)
    f.rod((0,-width,2.274),(0,width,2.274),.081,WHITE,n=8)
    def grid(i,j):
        y=(i/9-1)*width
        if not j:return (0,y,2.279)
        t=(j-1)/9
        return .696+t*(depth-.696),y,2.097*(1-t)+t*(f.grade(depth,y)+.048)
    for i in range(19):
        line(f,[grid(i,j) for j in (0,1,10)],.014,FOAM,3)
        if i:
            for j in range(2,11):
                # A single strip per mesh row keeps the fine cords inexpensive.
                a,b=grid(i-1,j),grid(i,j)
                f.q(a,b,(b[0],b[1],b[2]+.023),(a[0],a[1],a[2]+.023),FOAM)
    for i in (0,18):
        for j in range(2,10):
            x,y,z=grid(i,j)
            f.rod((0,y,z),(x,y,z),.012,FOAM,n=3)


def kite(f,rng):
    # A pegged line keeps each kite directly above its own map point.
    c=rng.choice((CORAL,BLUE,GOLD))
    h=rng.uniform(4.75,6.09)
    f.rod((0,1.65,f.grade(0,1.65)-.09),(0,1.65,.53),.04,WOOD)
    line(f,[(0,1.65,.49),(.062,1.229,h*.437),(.04,.573,h*.713),(0,0,h)],.012,WHITE,3)
    p=f.sub(0,0,h)
    for s in SIDES:
        for t in SIDES:
            v=(0,.66*t,-1.06*t)
            p.tri((0,0,0),(.751*s,.067,.082),v,c if s==t else WHITE)
        p.rod((0,0,0),(.753*s,.067,.082),.013,WOOD,n=4)
    tail=[(.229*sin(i*.761),.66+i*.141,-1.06-.149*i) for i in range(13)]
    line(p,tail,.026,RED,4)
    for j in (2,5,8,11):
        x,y,z=tail[j]
        for s in SIDES:p.tri((x,y,z),(x+.16*s,y,z+.081),(x+.149*s,y,z-.093),GOLD if j%2 else BLUE)


def windsock(f):
    column(f,0,0,-.21,4.856,.089,INK,.046)
    oval(f,0,0,4.69,.118,.118,.129,BRASS)
    def pt(i,j):
        r=.542-.072*i
        a=tau*j/12
        return .322+.693*i,r*cos(a)+.117*sin(i*.92),4.134+r*sin(a)-.033*i*i
    for j in (0,4,8):f.rod((0,0,4.214),pt(0,j),.017,INK,n=4)
    for i in range(5):
        for j in range(12):
            f.q(pt(i,j),pt(i,j+1),pt(i+1,j+1),pt(i+1,j),CORAL if i%2==0 else WHITE)


def hydrant(f):
    column(f,0,0,-.132,.224,.289,INK,n=10)
    column(f,0,0,.092,.743,.201,RED,n=12)
    for h,c in ((.096,CORAL),(.681,RED),(.799,CORAL)):column(f,0,0,h,.071,.244,c,n=12)
    oval(f,0,0,.871,.228,.228,.134,CORAL,10)
    column(f,0,0,.971,.082,.065,BRASS,n=6)
    for s in SIDES:
        f.rod((.111*s,0,.537),(.389*s,0,.537),.122,RED,n=10)
        f.rod((.314*s,0,.537),(.403*s,0,.537),.147,BRASS,n=10)
        f.rod((.401*s,0,.537),(.442*s,0,.537),.069,INK,n=6)


def telescope(f):
    column(f,0,0,-.153,.232,.252,INK,n=10)
    column(f,0,0,.078,1.178,.101,BLUE,.079,10)
    oval(f,0,0,1.245,.153,.153,.147,BRASS,8)
    def lens(x):return x,0,1.41+.238*x
    for a,b,r,c in [(-.341,-.163,.089,INK),(-.163,.477,.126,BLUE),(.457,.576,.152,BRASS),
                    (.576,.627,.133,INK),(.626,.633,.106,'6db8c7')]:
        f.rod(lens(a),lens(b),r,c,n=12)
    oval(f,.652,.021,1.618,.012,.033,.018,WHITE)


def pots(f,rng):
    # Eight green wire traps with funnel mouths, side lacing and cork markers.
    for i in range(4):
        for side in SIDES:
            x,y=(i-1.5)*.837+.037*side,.386*side
            q=f.sub(x,y,f.grade(x,y),rng.uniform(-.05,.05))
            h=rng.uniform(.48,.541)
            for s in SIDES:
                for t in SIDES:
                    q.b(s*.348,t*.331,h*.5,.042,.042,h,INK)
                    q.rod((s*.348,t*.331,h),(.128*s,.128*t,h-.071),.017,GREEN,n=4)
                q.b(0,.334*s,h,.749,.059,.058,GREEN)
                q.b(.352*s,0,h,.06,.682,.06,GREEN)
                for j in (-1,1):
                    q.rod((j*.335,.328*s,.031),(-j*.335,.328*s,h),.017,'749581',n=4)
                    q.rod((.341*s,j*.32,.031),(.341*s,-j*.32,h),.017,'749581',n=4)
            q.b(0,0,.037,.751,.708,.078,'426656')
            q.rod((0,.21,h-.041),(0,.32,h+.051),.011,WHITE,n=4)
            oval(q,0,.34,h+.067,.082,.066,.072,GOLD if not i else CORAL)


def on_slope(q,x,y,z):
    return x,y,q.grade(x,y)+z


def paving(f,r):
    # Clip the inset to the two terrain triangles in each map metre.
    # At the north median a single metre can span a sharp change in grade.
    disk=sh.Point(f.x,f.y).buffer(r*f.scale,quad_segs=16)
    x0,y0,x1,y1=disk.bounds
    q=Frame(f.x,f.y,f.h,key=f.key)
    def pt(u,v):
        z=f.ground(u,v) if f.ground else f.h
        return u-f.x,v-f.y,z-f.h+.105
    for x in range(floor(x0),ceil(x1)):
        for y in range(floor(y0),ceil(y1)):
            for i in (0,1):
                tri=sh.Polygon([(x+i,y+i),(x+1,y),(x,y+1)])
                clipped=tri.intersection(disk)
                if clipped.area<1.e-7:continue
                pts=[pt(*v) for v in clipped.exterior.coords[:-1]]
                for j in range(2,len(pts)):
                    q.tri(pts[0],pts[j-1],pts[j],'e5d3ac')
    rim=[pt(*p) for p in disk.exterior.coords]
    for i,(a,b) in enumerate(zip(rim,rim[1:])):
        q.q(a,b,(*b[:2],b[2]-.34),(*a[:2],a[2]-.34),'b99b71')
        q.rod(a,b,.103,'f3dfb5' if i%3 else 'e1c8a1',n=5)


def planter(f):
    # The blue oval and two white cross-boards follow the map's rb_10 symbol.
    # A narrow pale gunwale separates the blue edge from the planting bed.
    paving(f,9.57)
    p=f.sub(0,0,0,-.5)
    for i in range(32):
        a,b=pi*i/32,pi*(i+1)/32
        for s in SIDES:
            def edge(t,r,h):
                return on_slope(p,6.4*r*cos(t),2.49*r*s*sin(t),h)
            for r0,h0,r1,h1,c in ((.927,-.06,1.,.739,BLUE),(1.,.739,1.,.87,'6197ac'),
                                 (1.,.87,.931,.87,WHITE),(.931,.87,.931,.57,WOOD)):
                p.q(edge(a,r0,h0),edge(b,r0,h0),edge(b,r1,h1),edge(a,r1,h1),c)
            p.q(edge(a,.931,.57),edge(b,.931,.57),on_slope(p,5.958*cos(b),0,.57),
                on_slope(p,5.958*cos(a),0,.57),'928049')
    for x in (-1.6,1.6):
        line(p,[on_slope(p,x,y,.779) for y in (-2.4,-1.2,0,1.2,2.4)],.199,WHITE,4)
    for i in range(7):
        x,y=i-3,(i%2-.5)*.927
        c=('e9939c','e8b946','96b551')[i%3]
        q=p.sub(x,y,p.grade(x,y)+.59)
        oval(q,0,0,.239,.599,.652,.637,'67864d',8)
        for j in range(8):
            a=j*2.4
            u,v=.146*sqrt(j)*cos(a),.146*sqrt(j)*sin(a)
            oval(q,u,v,.837-.044*j,.163,.165,.175,shade(c,1.06-.05*(j%3)),5)
    for i in range(9):
        x,y=8*cos(i*.7),8*sin(i*.7)
        oval(f,x,y,f.grade(x,y)+.196,.481,.39,.351,STONE,7)


def spiral(f):
    paving(f,9.68)
    def at(a):
        r=1+.475*a
        return r*cos(a),r*sin(a)
    line(f,[on_slope(f,*at(j*.099),.169) for j in range(161)],.092,WOOD,6)
    for i in range(24):
        x,y=at(sqrt(i+1)*3.2)
        q=f.sub(x,y,f.grade(x,y)+.581)
        c=(CORAL,GOLD,BLUE,WHITE,GREEN)[i%5]
        oval(q,0,0,0,.562,.562,.628,c,10)
        column(q,0,0,.542,.125,.151,shade(c,.8),.134)
        column(q,0,0,.662,.036,.113,WHITE,n=6)


def fixture(p,f):
    k=p['kind']
    if k=='bin' and (round(f.x,1),round(f.y,1))==(6342.4,11227.7):
        tied_lid(f)
        return True
    if k not in KINDS:
        return False
    ground=_deck if k=='potstack' else _ground
    if k=='potstack' and ground:
        f=Frame(f.x,f.y,ground(f.x,f.y),f.a,f.key)
    m=Model(f,p.get('scale',1.),ground)
    rng=Random(round(f.x*100)*100003+round(f.y*100))
    if k=='toro':lantern(m,rng)
    elif k=='rocks':rocks(m,rng)
    elif k=='potstack':pots(m,rng)
    elif k=='kite':kite(m,rng)
    elif k=='goal':goal(m)
    elif k=='windsock':windsock(m)
    elif k=='hydrant':hydrant(m)
    elif k=='telescope':telescope(m)
    elif k=='rb_10':planter(m)
    elif k=='rb_26':spiral(m)
    return True

def tied_lid(f):
    """Failed hinge on a slatted bin. The replacement cord follows the raised rim."""
    paint=f.sub(0,0,key='Paint')
    wood=f.sub(0,0,key='Timber')
    r=.211
    paint.rod((0,0,-.067),(0,0,.66),.189,'27383d',.204,20)
    for i in range(14):
        q=wood.sub(0,0,0,tau*i/14)
        q.b(.192,0,.337,.034,.083,.59,shade('ae8354',.963+.074*cos(i*4.13)))
    for z in (.074,.57,.675):
        paint.rod((0,0,z-.026),(0,0,z),r,'396361',r,24)
    paint.rod((0,0,.676),(0,0,.680),.192,'223434',n=24)
    # Only one hinge still has its pin.
    paint.rod((-.13,-.202,.691),(-.031,-.202,.691),.026,'c6854b',n=10)
    paint.b(.096,-.213,.646,.065,.019,.093,'93583b')
    def lid(x,y,z):
        return (x+.016*(y+r),y,.705+.232*(y+r)+.098*x+z)
    for i in range(24):
        a,b=[tau*j/24 for j in (i,i+1)]
        edge=lambda t,z:lid(.231*cos(t),.231*sin(t),z)
        paint.q(edge(a,0),edge(b,0),edge(b,.025),edge(a,.025),'345958')
        paint.tri(edge(a,.025),edge(b,.025),lid(0,0,.092),'5d8f80')
    for i in (-1,1):
        paint.rod(lid(i*.074,0,.068),lid(i*.074,0,.145),.013,'a27a49')
    paint.rod(lid(-.081,0,.145),lid(.081,0,.145),.013,'ccac70')
    red='d14c3c'
    for turn in [0,.018]:
        cord=[(.132,-.18,.58+turn),lid(.141,-.185,.037+turn),lid(.12,-.075,.067+turn),
              lid(.093,.014,.083+turn),lid(.049,.157,.053+turn),lid(.04,.235,.032+turn),
              (.037,.222,.637+turn),(.024,.221,.571+turn)]
        for u,v in zip(cord,cord[1:]):paint.rod(u,v,.009,red,n=8)
    for i in range(28):
        def knot(t):return (.222*cos(t),.222*sin(t),.576+.013*sin(t*3))
        paint.rod(knot(tau*i/28),knot(tau*(i+1)/28),.01,red,n=7)
    paint.ball(.026,.22,.58,.034,'d4533a',n=9)
    for side in [-1,1]:
        paint.rod((.024,.225,.58),(.012+.063*side,.23,.436+.031*side),.01,red,n=7)
