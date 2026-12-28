"""Maple City's large timber spans. +Y is the outward face, Z is up."""
from math import ceil, cos, pi, sin, tan
from mesh import Frame, shade
from architecture import layer, quad, trim, landing

WOOD, DARK, SILL = '6b4636', '513339', '986344'
CREAM, PAPER, LIME = 'efdfc2', 'fff3d6', 'fffaf0'
TILE, EDGE = '62769a', '404c6d'
BRASS = 'd59a4d'
BOTH = (-1, 1)


def _lantern(f, x, y, top, scale=1):
    q = f.sub(x, y, top, key='Timber')
    q.b(0, 0, -.11*scale, .032, .032, .22*scale, DARK)
    for h in (-.21, -.71):
        q.rod((0,0,h*scale), (0,0,(h+.057)*scale), .155*scale, DARK, n=8)
    layer(q, 'PorchLight').rod((0,0,-.655*scale), (0,0,-.205*scale),
                                .183*scale, 'ffe5a5', n=10)


def _portal(f, width, height, red=False):
    # A pair of thick leaves, separate from the load-bearing screen.
    f = f.sub(0, .154, key='Timber')
    paint = 'b83c2d' if red else WOOD
    r = width/2
    quad(f,0,.015,height/2,width,height,DARK)
    for s in BOTH:
        trim(f, s*r, 0,height/2,.16,height+.25,.168,paint)
        trim(f,s*r/2,.015,height/2,r-.036,height-.03,.047,paint)
        for j in range(1,6):
            quad(f,s*r*j/6,.072,height/2,.016,height-.08,DARK)
        for j in (.13,.45,.87):
            trim(f,s*r/2,.062,j*height,r-.06,.097,.043,shade(paint,1.18))
        if red:
            quad(f,s*r/2,.076,.67*height,r-.204,.31*height,DARK)
            for j in range(1,8):
                trim(f,s*r*j/8,.082,.67*height,.046,.322*height,.029,paint)
        f.rod((s*.17,.07,1.136),(s*.17,.16,1.136),.071,BRASS,n=8)
    trim(f,0,0,height+.04,width+.58,.198,.242,DARK)
    trim(f,0,.02,height+.168,width+.72,.061,.25,SILL)


def _roof(f, w, d, h, top, tile=TILE, lip=.36, fine=True, monitor=False):
    """Straight tile slopes, white ridge mortar, shadow beneath each verge."""
    roof = layer(f,'Roofs')
    r, l = w/2, d/2+lip
    ridge = top-.14
    for s in BOTH:
        # Thick edge and rake visible from below, individual standing ribs above.
        a,b,c,e = (0,-l,ridge),(0,l,ridge),(s*r,l,h),(s*r,-l,h)
        tone=shade(tile,1 if s==1 else .953)
        notch=0
        if monitor:
            notch=.944
            at=ridge-(ridge-h)*notch/r
            for y,Y in ((-l,-5.15),(5.15,l)):
                roof.q((0,y,ridge),(0,Y,ridge),(s*r,Y,h),(s*r,y,h),tone)
            roof.q((s*notch,-5.15,at),(s*notch,5.15,at),
                   (s*r,5.15,h),(s*r,-5.15,h),tone)
        else:
            roof.q(a,b,c,e,tone)
        roof.q(e,c,(s*r,l,h-.156),(s*r,-l,h-.156),EDGE)
        if fine:
            n=ceil(2*l/.414)
            for i in range(1,n):
                y=-l+2*l*i/n
                start=notch if abs(y)<5.18 else 0
                high=ridge+.01-(ridge-h)*start/r
                roof.q((s*start,y-.03,high),(s*start,y+.03,high),
                       (s*r,y+.03,h+.01),(s*r,y-.03,h+.01),shade(tile,.824))
        for t in BOTH:
            y=t*l
            roof.q((0,y,ridge),(0,y,ridge-.19),(s*r,y,h-.19),(s*r,y,h),DARK)
            roof.rod((0,y,ridge),(s*r,y,h),.072,LIME,n=5)
            roof.q((0,y,ridge-.19),(s*r,y,h-.19),
                   (s*r,t*d/2,h-.19),(0,t*d/2,ridge-.19),WOOD)
    if monitor:
        for s in BOTH:
            roof.b(0,s*(l+5.15)/2,top-.102,.223,l-5.15+.172,.204,LIME)
    else:roof.b(0,0,top-.102,.223,2*l+.172,.204,LIME)


def _screen(f, w, h, apex, n, light=True, centre_door=False):
    # An unbroken wash of paper behind a projected lattice. Cut every
    # mullion to the actual slope so no joinery pokes through the roof.
    r, high = w/2, apex-.14
    paper=layer(f,'Windows' if light else 'Paint')
    tone=PAPER if light else 'e5d7c1'
    if h>0:quad(paper,0,0,h/2,w,h,tone,True)
    paper.tri((-r,0,h),(0,0,high),(r,0,h),tone)
    for i in range(n+1):
        x=(i/n-.5)*w
        height=h+(high-h)*(1-abs(x)/r)
        if height<.02:continue
        strong=i%2==0
        trim(f,x,-.01,height/2,.178 if strong else .113,height,.132 if strong else .091,WOOD)
    spacing=2.58 if apex>12 else 2.13
    for j in range(1,ceil(high/spacing)):
        z=j*spacing
        span=w if z<=h else w*(high-z)/(high-h)
        if span>.25:trim(f,0,0,z,span,.14,.105,DARK)
    trim(f,0,-.04,.307,w,.53,.184,'84604f')
    trim(f,0,0,.614,w,.111,.175,WOOD)
    if centre_door:
        _portal(f,min(w*.31,2.76),spacing-.06)


def _strip(f,w,h,n,light=True):
    """Long walls with a boarded base, rails and tall sliding panels."""
    nbay=max(1,round(w/2.64))
    lift=h/n
    for j in range(n):
        z=j*lift
        trim(f,0,0,z+.36,w,.716,.047,'8a6250' if not j else CREAM)
        trim(f,0,0,z+.78,w,.109,.112,WOOD)
        if j==0:
            for i in (1,2,3):quad(f,0,.051,i*.169,w,.017,WOOD)
        for i in range(nbay):
            x=w*((i+.5)/nbay-.5)
            width=w/nbay
            window=layer(f,'Windows' if light and (i+j)%5!=1 else 'Paint')
            quad(window,x,.025,z+(lift+.578)/2,width-.077,lift-1,PAPER)
            for s in (-1,0,1):
                quad(f,x+s*width*.25,.043,z+(lift+.578)/2,.04,lift-.94,SILL)
            quad(f,x,.056,z+.71*lift,width,.059,WOOD)
        trim(f,0,0,z+lift-.126,w,.25,.156,DARK)
    for i in range(nbay+1):
        trim(f,w*(i/nbay-.5),0,h/2,.168,h,.137,WOOD)


def _palace(f,z,entry):
    # The court faces south. The actual recorded door is on the east return.
    plinth=layer(f,'Stone')
    plinth.b(0,0,-.63,52.28,28.34,1.52,'bfa992',True)
    plinth.b(0,0,.174,52.4,28.46,.178,'dbcbaf')
    # Different eaves allow for daylight on the return between loom halls.
    x=-26
    for i,(w,h,top) in enumerate(((8,6.44,13.4),(10.5,8.12,19.7),
                                 (15,10.1,30),(10.5,8.12,19.7),(8,6.44,13.4))):
        q=f.sub(x+w/2,0)
        for s in BOTH:
            _screen(q.sub(0,14*s,0,0 if s>0 else pi),w,h,top,(6,8,12,8,6)[i],
                    light=s>0 or i%2==0,centre_door=s>0)
        for s in BOTH:
            side=q.sub(s*w/2,0,0,-s*pi/2)
            if i+s not in range(5):
                quad(layer(side,'Walls'),0,0,h/2,28,h,CREAM,True)
                _strip(side,28,h,2)
            elif abs(i-2)<abs(i+s-2):
                bottom=8.12 if i==2 else 6.44
                quad(layer(side,'Walls'),0,0,(h+bottom)/2,28,h-bottom,CREAM)
                for j in range(13):
                    trim(side,j*2.32-13.92,0,(h+bottom)/2,.122,h-bottom,.071,WOOD)
        _roof(q,w,28,h,top,('657598','5f7194','66789a','607298','687b9b')[i],.72,monitor=i==2)
        x+=w
    # Short roof lantern straddling the high middle ridge.
    for s in BOTH:
        q=f.sub(s*.944,0,0,-s*pi/2)
        quad(layer(q,'Windows'),0,0,28.345,10.3,1.97,PAPER)
        for j in range(11):trim(q,j*1.03-5.15,0,28.345,.101,1.97,.081,WOOD)
        q.b(0,0,29.31,10.48,.19,.13,DARK)
        quad(f,0,s*5.15,28.345,1.888,1.97,WOOD)
        f.tri((-.944,s*5.15,29.33),(0,s*5.15,29.86),(.944,s*5.15,29.33),WOOD)
    _roof(f,2.16,10.29,29.33,30,TILE,.29)
    _portal(entry,2.42,2.67)
    landing(entry,2.42,z)


def _bell(f, height):
    """Hollow flared casting, moulded beads, crown and suspended striker."""
    profile=((.09,.405),(.13,.405),(.18,.354),(.26,.318),(.67,.262),
             (.74,.22),(.78,.112),(.85,.078))
    metal=layer(f,'Paint')
    n=16
    def p(i,z,r):
        return (height*r*cos(i*pi/8),height*r*sin(i*pi/8),height*z)
    for i in range(n):
        for j,((z,r),(t,u)) in enumerate(zip(profile,profile[1:])):
            c=('b47636','f2bd61','be8243','b07a41','c49550','b7803e','77523c')[j]
            metal.q(p(i,z,r),p(i+1,z,r),p(i+1,t,u),p(i,t,u),c)
        metal.q(p(i,.09,.405),p(i,.09,.342),p(i+1,.09,.342),p(i+1,.09,.405),'e8ad57')
        metal.q(p(i,.09,.342),p(i,.56,.182),p(i+1,.56,.182),p(i+1,.09,.342),'684433')
    for z,r in ((.263,.327),(.302,.321),(.634,.278)):
        metal.rod((0,0,z*height),(0,0,(z+.021)*height),r*height,BRASS,n=n)
    metal.rod((0,0,.812*height),(0,0,height),.05*height,DARK,n=8)
    metal.rod((0,0,.023*height),(0,0,.575*height),.023*height,'473337')
    metal.ball(0,0,.045*height,.066*height,'915333',n=8)


def _ring(f,r,z,R,Z,c,solid=False):
    # r and R are apothems; the west side is centred on the recorded entrance.
    t=tan(pi/8)
    for i in range(8):
        q=f.sub(0,0,0,i*pi/4)
        q.q((-r*t,r,z),(-R*t,R,Z),(R*t,R,Z),(r*t,r,z),c,solid)


def _lancet(f,r,R,h):
    # The arch and its glazing bars follow the batter of the wall.
    half=r*.224
    def v(x,z,d=.058):
        return x,r+(R-r)*z/h+d,z
    def bar(a,b,d=.064):
        f.rod(v(*a,.11),v(*b,.11),d,WOOD,n=5)
    low,top=h*.148,h*.761
    arc=[(half*cos(j*pi/8),top+half*.73*sin(j*pi/8)) for j in range(9)]
    glass=layer(f,'Windows')
    glass.q(v(-half,low),v(-half,top),v(half,top),v(half,low),PAPER)
    for a,b in zip(arc,arc[1:]):
        glass.tri(v(0,top),v(*b),v(*a),PAPER)
        bar(a,b,.089)
    for x in (-half,half):
        bar((x,low),(x,top),.105)
    bar((0,low),(0,top+half*.73))
    for j in range(5):
        z=low+(top-low)*j/4
        bar((-half,z),(half,z),.113 if not j else .046)


def _temple_tower(f,z,entry):
    stone=layer(f,'Stone')
    _ring(stone,6.68,-1.35,6.68,.345,'b4a593',True)
    _ring(stone,6.68,.345,6.5,.56,'d7c1a2',True)
    _ring(stone,6.5,.56,6.5,.92,'cab698',True)
    _ring(stone,6.5,.92,6.45,.99,'edd9b4')
    # Four closed drums and one open belfry. Only a thin tile shelf separates them.
    bands=((.99,6.45),(10.83,5.68),(19.54,4.96),(27.12,4.25),(33.69,3.66))
    t=tan(pi/8)
    for j,((a,r),(b,R)) in enumerate(zip(bands,bands[1:])):
        _ring(layer(f,'Walls'),r,a,R,b,CREAM,True)
        for i in range(8):
            q=f.sub(0,0,a,i*pi/4)
            q.rod((-r*t,r,0),(-R*t,R,b-a),.193,WOOD,.179,n=6)
            if i==2 and not j:continue
            if (i+j)%2==0 or j==0:
                _lancet(q,r,R,b-a)
        _ring(f,R+.02,b-.663,R+.11,b-.448,DARK)
        _ring(f,R+.11,b-.448,R+.82,b-.432,WOOD)
        _ring(f,R+.82,b-.432,R+.82,b-.285,EDGE)
        _ring(layer(f,'Roofs'),R+.82,b-.285,R,b+.117,TILE)
        _ring(f,R,b+.117,R-.02,b+.25,WOOD)
    _portal(entry,2.86,4.7)
    landing(entry,2.86,z)
    for i in range(8):
        q=f.sub(0,0,0,i*pi/4)
        x=3.63*t
        q.b(-x,3.63,36.75,.31,.326,6.35,WOOD)
        for h in (34.19,34.97,39.44):
            q.b(0,3.63,h,x*2+.14,.161,.123 if h<39 else .32,DARK)
        for s in BOTH:
            q.b(s*x*.42,3.63,34.58,.087,.092,.82,WOOD)
            q.rod((s*x,3.63,38.48),(s*x*.41,3.63,39.42),.114,WOOD,n=5)
        if i%2==0:_lantern(q,0,3.63,39.26,1.35)
        q.tri((-x,3.63,33.84),(x,3.63,33.84),(0,0,33.84),WOOD)
    f.b(0,0,39.14,7.52,.495,.52,DARK)
    _bell(f.sub(0,0,34.1),4.83)
    crown=((3.62,39.61),(4.58,39.59),(4.58,39.76),(3.1,41.08),(1.01,44.58),(.17,46.71))
    for j,((r,a),(R,b)) in enumerate(zip(crown,crown[1:])):
        _ring(f,r,a,R,b,(WOOD,EDGE,TILE,'586c90',TILE)[j])
        if j>=2:
            for i in range(8):
                q=f.sub(0,0,0,i*pi/4)
                q.rod((r*t,r,a),(R*t,R,b),.073,'f1dfbf',n=5)
    f.ball(0,0,46.817,.183,BRASS,n=10)


def _arcade(f,z):
    """Surveyed street pitches beneath the stalls. Each rib meets its own sill."""
    glass=layer(f,'ArcadeGlass')
    stations=[]
    for i in range(7):
        x=(i-3)*3.95
        floor=[z(*f.at(x,t*3.37)[:2])-f.h for t in BOTH]
        spring=3.354
        for t,y in zip(BOTH,floor):
            f.b(x,t*3.37,(spring+y)/2-.074,.224,.223,spring-y+.15,WOOD,True)
            layer(f,'Stone').b(x,t*3.37,y+.117,.31,.31,.42,'b7a796')
            f.b(x,t*3.37,spring-.135,.285,.287,.258,SILL)
        f.b(x,0,spring-.037,.167,6.82,.163,WOOD)
        points=[(x,3.37*cos(j*pi/12),spring+1.548*sin(j*pi/12)) for j in range(13)]
        for a,b in zip(points,points[1:]):
            f.rod(a,b,.113,WOOD,n=6)
        if i<6:
            # At the east crossing the pavement rises towards one crossbeam.
            # Shorten only that pendant, preserving pedestrian headroom.
            ground=z(*f.at(x,0)[:2])-f.h
            scale=min(1.017,(spring-.047-ground-2.22)/.71)
            if scale>.37:_lantern(f,x,0,spring-.047,scale)
        stations.append(points)
    for i,(l,r) in enumerate(zip(stations,stations[1:])):
        for j in range(12):
            glass.q(l[j],l[j+1],r[j+1],r[j],('b5d3e0','c9e2e9','b2d2e5')[(i+j)%3])
        for j in (0,3,6,9,12):
            f.rod(l[j],r[j],.061 if j%6 else .081,WOOD,n=5)


def _hall(f,w,d,h,top,k):
    # Long roof ridge, gables on the two narrow ends.
    if w>d:
        f=f.sub(0,0,0,pi/2)
        w,d=d,w
    n=round(h/3)
    if k==171:
        # Set back the top room so the viewing gallery wraps all four faces.
        h0=h-3.24
        layer(f,'Walls').b(0,0,(h+h0)/2,w-4,d-4,h-h0,CREAM)
        f.b(0,0,h0,w+.19,d+.19,.28,DARK)
        for i in range(4):
            span,depth=(w,d) if i%2==0 else (d,w)
            q=f.sub(0,0,h0,i*pi/2).sub(0,depth/2)
            for z in (.24,1.13):q.b(0,0,z,span,.14,.143,WOOD)
            for j in range(ceil(span/.32)):
                q.b(j*.32-span/2,0,.705,.063,.062,.862,WOOD)
            for j in range(ceil(span/3)):
                q.b(j*span/ceil(span/3)-span/2,0,1.64,.19,.19,3.28,WOOD)
            _strip(q.sub(0,-2),span-4,h-h0,1)
        n-=1
    else:h0=h
    layer(f,'Walls').b(0,0,h0/2,w,d,h0,CREAM,True)
    for s in BOTH:
        end=f.sub(0,s*d/2,0,0 if s>0 else pi)
        if k==171:
            _strip(end,w,h0,n)
            _screen(end.sub(0,0,h),w,0,top-h,12,False)
        else:
            _screen(end.sub(0,.024),w,h,top,max(4,2*round(w/3.3)),k in (152,153,154,158,175))
        _strip(f.sub(s*w/2,0,0,-s*pi/2),d,h0,n,k not in (16555,16556))
    _roof(f,w,d,h,top,'596880' if k in (171,172,2410) else TILE)


def _gate(f,w,d,h,top,k):
    # The outer festival leaves are normally shut. The other gates have
    # a clear centre passage through the full depth of the footprint.
    gap=4.45 if k==155 else 3.68
    lintel=h*.62
    for s in BOTH:
        layer(f,'Walls').b(s*(w+gap)/4,0,lintel/2,(w-gap)/2,d,lintel,CREAM,True)
        q=f.sub(0,s*d/2,0,0 if s==1 else pi)
        for t in BOTH:
            u=q.sub(t*(w+gap)/4,0)
            _strip(u,(w-gap)/2,lintel,1)
            q.b(t*gap/2,0,lintel/2,.34,.41,lintel,WOOD)
            _lantern(q,t*(gap/2+.43),.385,lintel-.14,1.29)
        q.b(0,0,lintel,w+.4,.46,.32,DARK)
        _strip(q.sub(0,0,lintel+.06),w,h-lintel-.06,1)
        _screen(f.sub(s*w/2,0,0,-s*pi/2),d,h,top,6,False)
    f.b(0,0,(h+lintel)/2,w-.061,d-.04,h-lintel,WOOD)
    if k==155:
        f.b(0,0,lintel/2,gap,.2,lintel,DARK,True)
        for s in BOTH:_portal(f.sub(0,s*.09,0,0 if s==1 else pi),gap,lintel-.21)
    _roof(f.sub(0,0,0,pi/2),d,w,h,top)


def _pavilion(f,w,d,h,top,k):
    r,l=w/2-.153,d/2-.153
    for x in (-r,r):
        for y in (-l,l):
            f.b(x,y,h/2,.21,.21,h,WOOD,True)
            f.rod((x,y,h-.72),(x*.67,y,h-.06),.09,WOOD,n=5)
            f.rod((x,y,h-.72),(x,y*.67,h-.06),.09,WOOD,n=5)
        f.b(x,0,h-.074,.247,d+.17,.217,WOOD)
    for s in BOTH:
        f.b(0,s*l,h-.071,w+.17,.235,.24,DARK)
        if k==19729:
            f.b(s*(r-.34),0,.445,.48,d*.72,.102,SILL,True)
            for t in BOTH:f.b(s*(r-.34),t*l*.6,.22,.338,.161,.44,WOOD)
        if k==19730 or k==13376:
            _lantern(f,s*(r-.417),l,h-.16)
    if k in (19730,13376):
        _strip(f.sub(0,-l,0,pi),w-.23,h,1,False)
        layer(f,'Walls').b(0,-l+.08,h/2,w-.31,.14,h,CREAM,True)
    _roof(f.sub(0,0,0,pi/2),d,w,h,top,'586682')


def _votive(f,w,d,h,top,k):
    # Roadside water bowl and a hand-carved grey fox under a tiled shelter.
    for s in BOTH:
        for t in BOTH:
            f.b(s*(w/2-.136),t*(d/2-.12),h/2,.145,.151,h,'93433a',True)
        f.b(0,s*(d/2-.12),h-.1,w,.18,.214,WOOD)
        f.b(s*(w/2-.136),0,h-.117,.165,d,.208,WOOD)
    _roof(f,w,d,h,top,'69778d',.176,False)
    stone=layer(f,'Stone')
    stone.b(0,-.13,.343,1.14,1.21,.693,'b3a490',True)
    stone.b(0,-.13,.71,1.24,1.34,.14,'cec0a9')
    p=f.sub(0,-.15,.78,(k%7-3)*.106,key='Paint')
    grey=('918e88','95908e','848380')[k%3]
    p.rod((0,0,0),(0,.04,.627),.282,grey,.172,7)
    p.ball(0,.061,.781,.271,grey,rz=.946,n=7)
    if k!=13118:
        for s in BOTH:
            p.rod((s*.157,.02,.903),(s*.206,.037,1.219),.124,grey,.018,n=5)
            p.rod((s*.124,.22,.04),(s*.104,.139,.503),.071,grey,.094,n=5)
            p.rod((s*.142,.257,.814),(s*.073,.301,.78),.012,DARK,n=4)
        p.rod((0,.18,.754),(0,.408,.711),.137,grey,.038,n=6)
        p.rod((.142,-.191,.13),(.331,-.283,.504),.14,grey,.072,n=6)
    p.rod((0,.03,.514),(0,.045,.615),.24,'ce4736',.231,n=7)
    p.tri((-.147,.22,.535),(0,.292,.264),(.146,.22,.535),'de4f42')
    p.rod((0,.758,0),(0,.758,.144),.129,'968063',.203,n=8)
    p.rod((0,.758,.144),(0,.758,.148),.165,'9fb7b1',n=8)


def _fire_tower(f,w,h,top):
    r=w/2-.24
    for i in range(4):
        q=f.sub(0,0,0,i*pi/2)
        q.b(-r,r,h/2,.272,.272,h,WOOD,True)
        for j in range(4):
            z=j*2.87
            q.b(0,r,z+.182,2*r,.25,.26,DARK)
            for s in BOTH:
                q.rod((-s*r,r+s*.061,z+.22),(s*r,r+s*.061,z+2.94),.106,SILL,n=5)
        for z in (11.58,12.69,h-.146):
            q.b(0,r,z,w+.167,.177,.181,WOOD)
        for j in range(1,14):
            q.b(r*(j/7-1),r,12.14,.061,.074,1.064,WOOD)
    f.b(0,0,11.59,w+.14,w+.14,.271,DARK)
    f.b(0,0,h-.241,w,.277,.388,WOOD)
    _bell(f.sub(0,0,11.867),h-12.29)
    _roof(f,w,d=w,h=h,top=top)


def _lookout(f,w,h,top):
    # Square outlying tower beside the hillside viewing platform.
    step=h/6
    for j in range(6):
        width=w-j*.59
        q=f.sub(0,0,j*step)
        layer(q,'Walls').b(0,0,step/2,width,width,step,CREAM,j==0)
        for i in range(4):
            a=q.sub(0,0,0,i*pi/2).sub(0,width/2)
            _strip(a,width,step,1,light=(i+j)%3==0)
            a.b(0,0,step-.24,width+.56,.52,.18,'964030')
            a.q((-width/2-.49,.49,step-.172),(width/2+.49,.49,step-.172),
                (width/2-.292,-.292,step+.123),(-width/2+.292,-.292,step+.123),TILE)
    f.b(0,0,h+.094,width,width,.2,EDGE)
    _roof(f,width,width,h+.186,top)


def special(p,g,levels,z,info):
    k=p['id']
    if p['kind'] not in ('temple','arcade','tower') and k not in (2410,19729,19730):
        return False
    base,n,h,top,_=levels[k]
    a=p['parts'][0]
    w,d=a['w'],a['d']
    f=Frame(a['x'],a['y'],base,a['angle'],'Timber')
    entry=info['f']
    if k!=151 and k!=157 and p['kind']!='arcade':
        # Cut plinths to the downhill corner, including open gates and wayside shrines.
        low=min(z(*f.at(s*w/2,t*d/2)[:2]) for s in BOTH for t in BOTH)
        depth=max(.53,base-low+.23)
        layer(f,'Stone').b(0,0,-depth/2,w,d,depth,'baa993',True)
    if k==151:
        _palace(f,z,entry)
    elif k==157:
        _temple_tower(f,z,entry)
    elif p['kind']=='arcade':
        _arcade(f,z)
    elif k==2411:
        _fire_tower(f,w,h,top)
    elif k==173:
        _lookout(f,w,h,top)
    elif k in (155,156,174):
        _gate(f,w,d,h,top,k)
    elif w<3:
        _votive(f,w,d,h,top,k)
    else:
        if k in (172,13376,19729,19730):
            _pavilion(f,w,d,h,top,k)
        else:
            _hall(f,w,d,h,top,k)
            width=2.92 if k==2410 else 2.12 if w>14 else 1.47
            _portal(entry,width,2.657 if k==2410 else 2.33,k==2410)
            if k==2410:
                b=p['parts'][1]
                porch=Frame(b['x'],b['y'],base,b['angle'],'Timber')
                porch.b(0,0,3.008,b['w'],b['d'],.216,EDGE)
                for s in BOTH:
                    porch.b(s*4.84,-1.34,1.47,.187,.207,2.94,'ad3e34',True)
                    _lantern(porch,s*4.483,-1.34,2.95)
        if p.get('door'):landing(entry,2.15,z)
    return True
