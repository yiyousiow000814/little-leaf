"""Things actually sold or used on the street. Z up, +Y faces the customer."""
from math import pi, tau, sin, cos
from mesh import shade

oak='bb804b'
wood='7e4f35'
brown='513427'
cream='f6e4c0'
iron='374648'
brass='cf9c4d'
red='b44d35'
green='386559'
teal='407876'
blue='506c81'
pink='d48371'
gold='e1ab4e'
paint=(teal,red,blue,gold,cream,pink,green)


def rod(f,a,b,r,c,n=6):
    f.rod(a,b,r,c,n=n)


def disk(f,x,y,z,r,h,c,n=12):
    rod(f,(x,y,z),(x,y,z+h),r,c,n)


def face(f,x,y,z,r,d,c,n=16):
    rod(f,(x,y-d,z),(x,y,z),r,c,n)


def rim(f,x,y,z,r,c,t=.01,count=16,vertical=False,end=tau):
    def at(i):
        a=i*end/count
        return x+r*cos(a),y if vertical else y+r*sin(a),z+r*sin(a) if vertical else z
    for i in range(count):rod(f,at(i),at(i+1),t,c,5)


def seat(t,w,h,c):
    for j in range(4):
        t.b(0,(j-1.5)*.112,h-.032,w,.107,.064,shade(c,1+.044*sin(j*3.85)))
    for s in [-1,1]:
        x=(w/2-.069)*s
        for j in [-1,1]:
            t.b(x,j*.164,h*.5-.056,.071,.071,h+.069,shade(c,.886))
        t.b(x,0,h-.102,.084,.418,.069,c)
        t.b(0,s*.163,h-.112,w-.13,.053,.093,shade(c,.813))


def chair(f,c=wood,h=1.05,style=0):
    # Five rungs, spindle, lined cushion or rocker, all pegged timber.
    w=.535*h
    t=f.sub(0,0,key='Props')
    for i in range(4):t.b(0,(i-1.5)*h*.126,.462*h,w,.123*h,.047*h,c)
    for s in [-1,1]:
        x=(w/2-.043*h)*s
        for v in [-1,1]:
            t.rod((x*1.071,v*.239*h,.034*h if style==3 else -.015),
                  (x,v*.195*h,.453*h),.026*h,c,.035*h,8)
        rod(t,(x,-.202*h,.434*h),(x,-.268*h,h-.051*h),.029*h,c,8)
        t.b(0,s*.205*h,.398*h,w*.933,.047*h,.081*h,c)
        t.b(x,0,.399*h,.043*h,.463*h,.077*h,c)
        rod(t,(x,.223*h,.183*h),(x,-.232*h,.183*h),.014*h,c)
        t.ball(x,-.268*h,.955*h,.037*h,c)
        if style==3:
            for i in range(-6,6):
                def rail(j):return x*1.07,.064*j*h,(.021+.0026*j*j)*h
                rod(t,rail(i),rail(i+1),h*.024,c)
        if style in (2,3):
            rod(t,(x,.157*h,.417*h),(x,.157*h,.629*h),.024*h,c)
            rod(t,(x,.204*h,.644*h),(x,-.214*h,.641*h),.034*h,c)
    t.b(0,-.258*h,.907*h,w,.041*h,.077*h,c)
    if style==0:
        for j in range(2):t.b(0,(-.231-.015*j)*h,(.637+.133*j)*h,w*.901,.037*h,.068*h,c)
    else:
        for i in range(-2,3):rod(t,(i*.071*h,-.215*h,.442*h),(i*.071*h,-.264*h,.906*h),.012*h,c,5)
    if style in (2,3):t.ball(0,0,.493*h,.235*h,green if style==2 else blue,.972,.202,9)


def leaf(f,a,b,w,c):
    x,y,z=a
    u,v,h=b
    mid=((x+u)*.5,(y+v)*.5,(z+h)*.5+.017)
    for s in (-1,1):
        l=mid[0]-(v-y)*w*s,mid[1]+(u-x)*w*s,mid[2]-.01
        f.tri(a,l,mid,shade(c,1.1 if s>0 else .91))
        f.tri(mid,l,b,c)


def bloom(t,x,y,h,r,c,petals=7):
    # Curled margins and a slight upward cant to the flower head.
    for j in range(petals):
        a=j*tau/petals+.829*h
        def at(u,v,z):
            dx=(u*cos(a)-v*sin(a))*r
            dy=(u*sin(a)+v*cos(a))*r
            return x+dx,y-dy*.624+z*r*.764,h+dy*.764+z*r*.624
        p=at(.671,0,.158)
        pts=[at(.152,0,0),at(.657,.317,.234),at(1,.156,.34),at(1,-.156,.34),at(.657,-.317,.234)]
        for i,a1 in enumerate(pts):t.tri(pts[i-1],a1,p,shade(c,.901+.091*cos(i*.851)))
    t.ball(x,y+.118*r,h+.096*r,.276*r,gold,1,.919,6)


def bucket(t,c,seed,full=True):
    t.rod((0,0,0),(0,0,.363),.128,'aeb8b6',.177,13)
    disk(t,0,0,.361,.16,.006,'536458')
    for z,r in ((.021,.138),(.333,.178),(.363,.183)):
        disk(t,0,0,z,r,.012,'818e89',13)
    if full:rim(t,0,.003,.293,.168,'677268',.008,10,True,-pi)
    for j in range(9 if full else 5):
        a=2.4*j+seed
        d=.193*(j/(9 if full else 5))**.5
        x=d*cos(a);y=d*sin(a)
        h=.719+.092*sin(j*4.17+seed)-d*.338
        rod(t,(x*.26,y*.24,.167),(x,y,h),.006,'55753a',4)
        for s in [-1,1]:
            leaf(t,(x*.68,y*.68,.411),(x+.088*s*cos(a),y+.069*s*sin(a),h-.073),.241,'538044')
        bloom(t,x,y,h,.064 if j%2 else .073,c if j%4 else shade(c,1.11),7 if full else 5)


def jug(t,h,r,c,n=10):
    # Turned bottle with an open throat.
    for (z,b),(u,d) in zip([(0,.631),(.143,.852),(.616,1),(.827,.436)],[(.143,.852),(.616,1),(.827,.436),(.984,.424)]):
        t.rod((0,0,z*h),(0,0,u*h),r*b,c,r*d,n)
    disk(t,0,0,.931*h,.507*r,h*.069,shade(c,1.163),n)
    disk(t,0,0,h,.346*r,.004,brown,n)


def fish(p,c,L,eye=True):
    p.ball(0,0,.044,.34*L,c,.386,.311,8)
    p.tri((.168*L,0,.056),(.443*L,-.128*L,.069),(.44*L,.124*L,.066),shade(c,.773))
    if eye:
        p.ball(-.214*L,.052*L,.044+.065*L,.027*L,iron)
        p.tri((-.113*L,0,.049+.101*L),(.022*L,.15*L,.044),(.018*L,0,.044+.101*L),shade(c,.781))


def bread(p,c,seed):
    p.ball(0,0,.076,.154,c,.534,.498,8)
    for i in [-1,0,1]:
        rod(p,(i*.059-.021,-.031,.135),(i*.059+.019,.031,.136),.008,cream if seed!=3 else gold,4)


def box(t,kind,seed):
    t.b(0,0,.029,.619,.422,.058,wood)
    for s in [-1,1]:
        t.b(0,s*.212,.073,.625,.029,.117,oak)
        t.b(.302*s,0,.091,.03,.422,.146,oak)
    if kind=='fish':
        t.b(0,0,.093,.569,.375,.055,'b8d4ce')
        for j in range(3):
            fish(t.sub(0,.109*(j-1),.119,.09*cos(j+seed)),['739696','9faaa2','b47a62'][(seed+j)%3],.469+.03*sin(j))
    elif kind=='bread':
        for j in range(3):bread(t.sub((j-1)*.185,0,.062,pi*.5+.084*cos(j)),['bd7837','e5a958','c68648'][j],j)
    else:
        for j in range(6):
            p=t.sub((j%3-1)*.177,(j//3-.5)*.178,.133,j*2.4)
            c=['c44e32','c8bc54','8ca746','e7903b','76435b'][seed%5]
            p.ball(0,0,.008,.083,shade(c,.933+.088*sin(j*1.647)),.935,1.021,5)
            if kind=='veg' and seed%3:
                for k in range(5):
                    leaf(p,(0,0,.011),(.083*cos(k*1.26),.083*sin(k*1.26),.077+.019*cos(k)),.287,'6c9042')
            else:rod(p,(0,0,.077),(.009,0,.115),.005,wood,4)
