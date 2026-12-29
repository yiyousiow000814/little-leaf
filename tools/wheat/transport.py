"""Village road furniture, vehicles and utilities. Coordinates in local metres."""
from math import ceil, cos, hypot, pi, sin, tau
from mesh import Frame, shade
from carports import accessible, equipment

ground = None  # bake supplies its triangulated, road-graded terrain sampler
support = None
region = 1
IVORY, WOOD, IRON = 'fff1cd', '955732', '384440'
BLUE, GOLD, RED = '457494', 'e9ab3f', 'bb4934'
GLASS, TIRE, CHROME = '4c737d', '2f3436', 'd8d7c0'
SIGNS = (-1, 1)


def floor(f, x, y):
    if ground is None:
        return 0.
    u,v,h = f.at(x,y)
    if support and isinstance(f,Chassis):
        return support(u,v)-h
    return ground(u,v) - ground(f.x, f.y) - (h-f.h)


class Chassis(Frame):
    """Fit one plane through the four suspension mounts, retaining the plan footprint."""
    def __init__(self, f, a, w):
        super().__init__(f.x,f.y,f.h,f.a,f.key)
        samples = [(x,y,support(*f.at(x,y)[:2])-f.h if support else floor(f,x,y)) for x in (-a,a) for y in (-w,w)]
        self.lift = sum(h for x,y,h in samples)/4
        self.pitch = sum(x*h for x,y,h in samples)/(4*a*a)
        self.roll = sum(y*h for x,y,h in samples)/(4*w*w)

    def at(self,x,y,z=0):
        return super().at(x,y,z+self.lift+self.pitch*x+self.roll*y)


def coachwork(f, sections, solid=False):
    """Loft clipped rectangular rings (base height, back, nose, half width, finish)."""
    prev = None
    for h, a, b, w, tone in sections:
        r = min(.19, w*.27)
        ring = [(x, y, h) for x,y in ((a+r,-w),(b-r,-w),(b,-w+r),(b,w-r),
                                       (b-r,w),(a+r,w),(a,w-r),(a,-w+r))]
        if prev:
            for j in range(8):
                f.q(prev[j-1],prev[j],ring[j],ring[j-1],tone,solid)
        prev = ring
    for j in range(1,7):
        f.tri(ring[0],ring[j],ring[j+1],tone,solid)


def wheel(f,x,y,r,paint):
    side = 1 if y>0 else -1
    z = r+floor(f,x,y)
    for inner,outer,radius,color in ((-.19,.116,r,TIRE),(.115,.146,r*.66,IVORY),
                                     (.145,.158,r*.5,paint),(.157,.177,r*.3,CHROME)):
        f.rod((x,y+side*inner,z),(x,y+side*outer,z),radius,color,n=12)


# Survey lengths and half-body widths. The last two ratios set the glasshouse
# ends, allowing different wheelbases, long estate roofs and short city cars.
FLEET = {
    'car':   (5.1,1.17,2.31,-.78,.49,'648fa7'),
    'car_r': (5.1,1.135,2.26,-.73,.52,'a34836'),
    'car_v': (3.8,.89,1.92,-.84,.62,'8d7da4'),
    'car_w': (4.9,1.16,2.43,-.91,.58,'ede3ca'),
    'car2':  (5.1,1.17,2.28,-.65,.51,'c86943'),
    'car_g': (4.8,1.18,2.40,-.88,.59,'5f8061'),
    'car_b': (5.1,1.16,2.32,-.81,.56,'477997'),
    'car_y': (4.5,1.14,2.22,-.71,.54,'dba23e'),
}

# Longitudinal and transverse wheel offsets for commercial vehicles.
AXLES = {'lorry':(3.48,1.43), 'van':(2.31,1.28), 'forklift':(.82,.51),
         'plow':(2.07,1.19)}


def vehicle(kind):
    return kind in FLEET or kind in AXLES or kind=='gtruck'


def grade(surface,xx,yy,objects,plots,hard,houses,levels):
    """Ease private parking pads before rail grading. Keep survey X/Y unchanged."""
    import numpy as np
    import shapely as sh

    original = surface.copy()
    x0,y0 = xx[0,0],yy[0,0]
    public = sh.union_all([g for p,g in plots if p['kind']=='parking'])
    walls = sh.union_all([g for p,g in houses if p['kind']!='footbridge'])
    sh.prepare(hard)
    pads = []

    def sample(field,x,y,ox=x0,oy=y0):
        i,j = int(x-ox),int(y-oy)
        u,v = x-ox-i,y-oy-j
        a,b = field[j,i:i+2]
        c,d = field[j+1,i:i+2]
        return float(a+(b-a)*u+(c-a)*v+(d+a-b-c)*max(u+v-1,0))

    def ease(t):
        t = np.clip(t,0.,1.)
        return t*t*(3.-2.*t)

    for p,g in objects:
        if p['kind'] not in FLEET and p['kind'] not in AXLES:
            continue
        x,y = g.coords[0]
        frame = Frame(x,y,0,p['angle'])
        if p['kind'] in AXLES:
            a,b = AXLES[p['kind']]
        else:
            length,width = FLEET[p['kind']][:2]
            a = .32*length*p['scale']
            b = width*p['scale']-.07
        contact = [frame.at(i*a,j*b)[:2] for i in SIGNS for j in SIGNS]
        if any(not (x0<=u<xx[0,-1] and y0<=v<yy[-1,0]) for u,v in contact):
            continue
        before = [sample(original,*pt) for pt in contact]
        if public.covers(g) and (region==1 or max(before)-min(before)<.31):
            continue
        if max(before)-min(before)<.11:
            continue
        i,j = int(x-x0),int(y-y0)
        sl = np.s_[max(j-8,0):j+10,max(i-8,0):i+10]
        X,Y = xx[sl],yy[sl]
        u = (X-x)*frame.c+(Y-y)*frame.s
        v = (Y-y)*frame.c-(X-x)*frame.s
        # Preserve every grid cell touched by asphalt or a public footway.
        fixed = sh.intersects(hard,sh.box(X-1,Y-1,X+1,Y+1))
        nearby = walls.intersection(sh.box(x-10,y-10,x+10,y+10))
        wall = sh.distance(sh.points(X,Y),nearby) if not nearby.is_empty else 12.
        margin = np.hypot(np.maximum(abs(u)-a,0.),np.maximum(abs(v)-b,0.))
        amount = ease((3.06-margin)/1.87)*ease(wall/.61)
        amount[fixed] = 0.
        # Keep drainage through a gentle fall along the existing long axis.
        rise = sum(s*h for s,h in zip((-1,-1,1,1),before))/(4*a)
        target = sum(before)/4 + u*np.clip(rise,-.035,.035)
        # Where a tyre samples a protected road cell, fit the plane to that
        # fixed edge. Limit the cut against the house to avoid a high step.
        protected = 1.-amount
        error = protected*(original[sl]-target)
        numerator,denominator = 0.,.078
        for x1,y1 in contact:
            fixed_weight = sample(protected,x1,y1,X[0,0],Y[0,0])
            residual = sample(error,x1,y1,X[0,0],Y[0,0])
            numerator += fixed_weight*residual
            denominator += fixed_weight**2
        target += np.clip(numerator/denominator,-.54,.54)
        surface[sl] += amount*(target-surface[sl])
        pads.append((x,y,contact,before))

    records = []
    for x,y,contact,before in pads:
        after = [sample(surface,*pt) for pt in contact]
        records.append(dict(x=x,y=y,before=[round(h,3) for h in before],after=[round(h,3) for h in after]))
    return dict(pads=records,max_change=round(float(np.max(abs(surface-original))),3))


def car(f,k,s,rng):
    length,w,h,rear,front,base = FLEET[k]
    a,w,h = length*s*.5,w*s,h*s
    c = shade(base,rng.uniform(.935,1.05))
    top = 'f2e1b9' if k in ('car2','car_g','car_v') else shade(c,1.085)
    r = w*.363
    f = Chassis(f,.64*a,w-.07)
    belt = h*.575
    coachwork(f,[(r*.85,-a+.18,a-.18,w-.13,IRON),
                 (r*1.26,-a+.06,a-.06,w,shade(c,.77)),
                 (belt-.15,-a+.06,a-.08,w*.993,c),
                 (belt,-a+.18,a-.28,w-.095,shade(c,1.07))],True)
    u,v = a*rear,a*front
    roof_a,roof_b = u+.28,v-.52
    coachwork(f,[(belt,u,v,w-.104,c),(belt+.065,u+.021,v-.034,w-.113,IRON),
                 (h-.17,roof_a,roof_b,w-.234,GLASS),
                 (h-.092,roof_a-.036,roof_b+.034,w-.191,top),
                 (h,roof_a+.094,roof_b-.128,w-.31,top)],True)
    f.b(0,0,r*1.08,a*1.73,1.51*w,.35,IRON)
    for side in SIGNS:
        for x in (-a*.64,a*.64):
            wheel(f,x,side*(w-.07),r,c)
            # Painted rolled lip and tyre shadow.
            axle = r+floor(f,x,side*(w-.07))
            arc = [(x+cos(i*pi/8)*(r+.047),side*(w+.017),axle+sin(i*pi/8)*(r+.047)) for i in range(9)]
            for p,q in zip(arc,arc[1:]):
                f.rod(p,q,.048,shade(c,1.12),n=5)
        for x0,x1 in ((u+.16,roof_a+.15),((u+v)*.5,(roof_a+roof_b)*.5),(v-.16,roof_b-.15)):
            f.rod((x0,side*(w-.096),belt),(x1,side*(w-.225),h-.157),.052,c,n=6)
        f.b(-.06,side*(w-.003),belt-.133,2*a-.56,.035,.058,IVORY)
        for x in ((u+v)*.5+.17,u+.33):
            f.b(x,side*(w+.018),belt-.259,.211,.045,.05,CHROME)
        f.rod((v-.26,side*(w-.107),belt+.126),(v-.208,side*(w+.102),belt+.22),.04,IRON)
        f.ball(v-.2,side*(w+.102),belt+.23,.102,c,1.12,.91)
        f.rod((a-.13,.55*w*side,belt-.32),(a+.002,.55*w*side,belt-.32),r*.39,CHROME,n=10)
        f.rod((a,.55*w*side,belt-.32),(a+.016,.55*w*side,belt-.32),r*.305,'ffe69b',n=10)
        f.b(-a+.055,.64*w*side,belt-.332,.063,.213,.224,'a62f25')
        f.b(-a+.019,.64*w*side,belt-.289,.023,.201,.049,GOLD)
        f.b(side*(a-.055),0,r*1.32,.117,w*1.64,.131,CHROME)
    for i in range(3):
        f.b(a-.068,0,belt-.401+.072*i,.048,.65,.04,IRON)
    if k in ('car_w','car_g'):
        for y in (-.54,.54):
            f.b(-.32,y,h+.043,1.93,.06,.106,IRON)
        for i in range(4):
            f.b(-1.19+.55*i,0,h+.138,.127,1.31,.079,WOOD)


def truck(f):
    f = Chassis(f,2.87,1.107)
    f.b(0,0,.82,7.86,2.17,.56,IRON,True)
    coachwork(f,[(.71,1.61,3.92,1.08,IVORY),(1.84,1.61,4.02,1.21,IVORY),
                 (2.92,1.72,3.71,1.13,GLASS),(3.06,1.65,3.78,1.18,IVORY)],True)
    coachwork(f,[(.96,-3.95,1.44,1.,IRON),(1.43,-4.05,1.44,1.25,'407657'),
                 (2.97,-3.66,1.44,1.25,'5b9969'),(3.32,-3.43,1.37,1.,'77a970')],True)
    for side in SIGNS:
        for x in (-2.96,-1.64,2.77):
            wheel(f,x,side*1.107,.554,IRON)
        for i in range(5):
            f.b(-3+i*.955,side*1.25,2.17,.1,.086,1.76,'477e58')
        f.rod((3.82,side*1.16,1.8),(3.522,side*1.083,2.94),.08,IVORY)
        f.b(3.971,side*.796,1.379,.122,.368,.198,'ffe78a')
        f.rod((-3.51,side*.857,3.08),(-4.071,side*.857,1.09),.092,GOLD)
    f.b(-4.018,0,1.477,.125,1.58,.654,IRON)
    f.b(4.032,0,.958,.131,2.34,.245,CHROME)
    f.rod((2.41,0,3.061),(2.41,0,3.34),.153,'e39029',.114,n=10)


def skip(f,k):
    # The row pitch is three metres. The long axis runs into the compound.
    tone = {'skip_b':BLUE,'skip_y':'d29a37','skip_g':'53875b','skip_r':'787f85'}[k]
    f.b(0,0,.88,1.92,3.89,1.52,tone,True)
    for s in SIGNS:
        f.b(s*.84,0,.12,.16,3.84,.27,IRON)
        f.b(s*.49,0,1.685,.945,3.94,.135,shade(tone,1.13))
        f.b(s*.49,1.29,1.762,.72,.384,.023,IRON)
        f.b(0,s*1.966,1.518,2.04,.12,.143,shade(tone,.71))
        for y in (-1.77,-.57,.57,1.77):
            f.b(s*.967,y,.916,.105,.113,1.338,shade(tone,1.19))
        f.b(s*.49,1.979,.815,.68,.106,.114,IVORY)
        f.b(s*.49,2.038,.815,.34,.023,.114,RED)


def markings(f,k,s):
    # The caller has already included the road or apron lift in the frame.
    # Anchor the paint directly to the sampled surface for the whole marking.
    z = .095 if k in ('busbox','cbay','yield','stopline') else .039
    if ground:
        z -= f.h-ground(f.x,f.y)
    def point(x,y):
        return x*s,y*s,floor(f,x*s,y*s)+z
    def stripe(x,y,w,d,c=IVORY):
        n = ceil(max(w,d)/.39)
        for j in range(n):
            a,b = j/n-.5,(j+1)/n-.5
            l,r,u,v = (a,b,-.5,.5) if w>d else (-.5,.5,a,b)
            f.q(point(x+l*w,y+u*d),point(x+r*w,y+u*d),point(x+r*w,y+v*d),point(x+l*w,y+v*d),c)
    if k=='busbox':
        for side in SIGNS:
            for i in range(8):
                stripe((i-3.5)*1.55,side*1.35,.95,.2,GOLD)
            for y in (-.8,0,.8):
                stripe(side*6.4,y,.2,.5,GOLD)
        # Bus pictogram instead of lettering.
        stripe(0,.2,2.8,.4)
        stripe(0,-.39,2.8,.16)
        for i in range(5):
            stripe(i*.66-1.32,-.154,.14,.31)
        for x in (-.9,.9):
            stripe(x,.542,.35,.277)
    elif k=='baya':
        for side in SIGNS:
            stripe(side*1.51,0,.109,5.3)
            stripe(0,side*2.61,3.01,.107)
        for i in range(27):
            a = .17*i+.14
            stripe(.56*cos(a)-.24,.56*sin(a)+.11,.132,.133)
        stripe(-.25,-.41,.166,1.013)
        stripe(.13,.132,.91,.133)
        stripe(.532,.344,.14,.52)
        stripe(-.26,-1.22,.31,.301)
        for i in range(19):
            stripe(1.16,-2.34+.258*i,.49,.103)
    elif k=='cbay':
        for side in SIGNS:
            stripe(0,side*1.7,13,.16)
            stripe(side*6.5,0,.16,3.26)
        f.tri(point(4.2,-1.1),point(5.6,0),point(4.2,1.1),IVORY)
    elif k=='stopline':
        stripe(0,0,4,.4)
    elif k=='arrow':
        stripe(-.65,0,1.9,.32)
        f.tri(point(.3,-.7),point(1.7,0),point(.3,.7),IVORY)
    elif k in ('giveway','yield'):
        n = 4 if k=='yield' else 6
        for i in range(n):
            x = (i-(n-1)/2)*.97
            f.tri(point(x-.399,.37),point(x,-.37),point(x+.399,.37),IVORY)
            if k=='yield':
                stripe(x,-.84,.69,.21)
    else:
        assisted = k=='bayh'
        if assisted:
            accessible(f,ground or (lambda x,y:f.h))
        for side in SIGNS:
            stripe(2.196*side,0,.137,6.3)
        stripe(0,3.1,4.25,.12)
        x = -.48 if assisted else 0
        stop = f.sub(x,2.47,floor(f,x,2.47))
        stop.b(0,0,.041,2.1,.252,.25,'dfd2b5',True)
        for side in SIGNS:
            stop.b(side*.749,0,.151,.238,.221,.06,GOLD)


def shelter(f):
    # The busbox is in front (+Y). Keep the kerb side open.
    for side in SIGNS:
        x = side*1.96
        for y in (-.742,.742):
            foot = floor(f,x,y)
            f.b(x,y,1.16+foot/2,.132,.132,2.52-foot,WOOD,True)
            f.b(x,y,foot+.145,.221,.221,.37,'b8a587')
            f.rod((x,y,1.91),(x,y*.31,2.53),.061,WOOD)
        f.b(0,side*.928,2.379,4.38,.126,.157,WOOD)
        for i in range(7):
            y = i*.137
            h = 2.814-y*.419
            tile = {2:'c36540',3:'b35d43',5:'667255',6:'a8573b',7:'985241'}.get(region,'ae593e')
            tone = shade(tile,1+.06*sin(3*i))
            f.q((-2.18,y*side,h),(2.18,y*side,h),(2.18,(y+.14)*side,h-.053),
                (-2.18,(y+.14)*side,h-.053),tone)
        f.b(1.32*side,-.345,.24,.127,.49,.51,IRON)
    for i in range(3):
        f.b(0,-.53+i*.168,.49,3.39,.149,.083,'c68c53',True)
    for i in range(8):
        f.b(0,-.747,.568+i*.208,3.91,.076,.169,'ac7749' if i%3 else 'b98352')
    f.rod((-2.22,0,2.798),(2.22,0,2.798),.083,'994837')
    sign = f.sub(2.445,.65)
    sign.rod((0,0,-.19),(0,0,2.42),.048,IRON)
    sign.rod((0,-.04,2.25),(0,.039,2.25),.363,'527c5a',n=18)
    sign.b(0,.049,2.24,.461,.036,.34,IVORY)
    sign.b(0,.074,2.303,.386,.024,.136,GLASS)
    for x in (-.124,.124):
        sign.b(x,.079,2.058,.072,.037,.091,TIRE)
        sign.rod((x,.072,2.15),(x,.095,2.15),.036,GOLD)


def canopy(f,k,rng):
    public = k in ('solcan','clothcan')
    vine = k=='cport_v'
    w,d = (2.145,2.496) if public else (2.84,1.686)
    h = (3.09 if public else 2.63)+max(floor(f,x*w,y*d) for x in SIGNS for y in SIGNS)
    mat = WOOD if vine or k=='cport_w' else '5f7372'
    for s in SIGNS:
        y = s*(d-.46)
        f.b(0,y,h+.09,2*w,.145,.178,mat)
        for x in (-w+.1,w-.1):
            # An open cantilever at the driveway mouth leaves space for cars
            # whose nose projects through the front of the carport.
            if not public and x<0:
                x = -.372
            foot = floor(f,x,y)
            f.b(x,y,(h+foot)/2,.124,.124,h-foot+.15,mat,True)
            f.b(x,y,foot+.082,.248,.248,.284,'a99983')
            f.rod((x,y,h-.4),(x+(.38 if public and x<0 else -.4),y,h+.046),.049,mat)
    if k=='clothcan':
        # Four cloth strips tensioned between rails, with flexible laminates.
        fabric = rng.choice(['bb603b','e2b955','41857d','e4cc9d'])
        def cloth(x,y,z=0):
            return x,y,h+.215+.22*(y/d)**2+.098*(x/w)**2+z
        for j in range(10):
            y,v = -d+j*d/5,-d+(j+1)*d/5
            for i in range(4):
                x,u = -w+i*w/2,-w+(i+1)*w/2
                f.q(cloth(x,y),cloth(u,y),cloth(u,v),cloth(x,v),shade(fabric,1.+.047*(i%2)))
                f.rod(cloth(x,y),cloth(x,v),.021,IVORY,n=5)
                if j in (2,3,5,6,7):
                    x,u = x+.05,u-.05
                    f.q(cloth(x,y,.021),cloth(u,y,.021),cloth(u,v-.02,.021),
                        cloth(x,v-.02,.021),'314e69')
        for s in SIGNS:
            for x in (-w+.1,w-.1):
                f.rod((x,s*(d-.46),h+.157),cloth(x,s*d),.046,mat)
        return
    if k=='cport_w':
        # Board-on-board cover, weathered moss colour beside the lake.
        for side in SIGNS:
            def eave(x,y):
                return x,side*y,h+.774-.318*y
            for i in range(22):
                x = -w+i*2*w/22
                u = x+2*w/22
                tone = shade('737550' if region==5 else 'ab774c',rng.uniform(.9,1.08))
                f.q(eave(x,0),eave(u,0),eave(u,d),eave(x,d),tone)
                f.rod(eave(x,0),eave(x,d),.021,shade(tone,1.13),n=5)
            f.rod(eave(-w,d),eave(w,d),.078,WOOD)
            for x in (-w,-.372,w):
                f.rod(eave(x,0),eave(x,d),.073,WOOD)
        f.rod((-w,0,h+.77),(w,0,h+.77),.096,WOOD)
        return
    if vine:
        for i in range(10):
            f.b((i-4.5)*.593,0,h+.213,.112,d*2,.103,WOOD)
        for i in range(42):
            x,y = rng.uniform(-2.55,1.37),rng.uniform(-1.43,1.43)
            f.ball(x,y,h+.32,rng.uniform(.24,.46),rng.choice(['789645','95aa5b','5c8042']),rz=.55)
            if i%4==0:
                f.rod((x,y,h+.23),(x,y,h-.148),.143,'ac88b2',.035)
        return
    def plane(x,y,lift=0):
        return x,y,h+.228+.094*(d-y)+lift
    def panel(x,y,a,b,z,c):
        f.q(plane(x,y,z),plane(x+a,y,z),plane(x+a,y+b,z),plane(x,y+b,z),c)
    for side in SIGNS:
        f.rod(plane(side*w,-d),plane(side*w,d),.061,mat)
        f.rod(plane(-w,side*d),plane(w,side*d),.072,mat)
        for x in (-w+.21,w-.21):
            f.rod((x,side*(d-.46),h+.162),plane(x,side*(d-.46)),.051,mat)
    panel(-w,-d,2*w,2*d,0,'bcccca')
    nx,ny = (4,3) if public else (3,1)
    dx,dy = (2*w-.17)/nx,(2*d-.18)/ny
    for i in range(nx):
        for j in range(ny):
            x,y = -w+.105+i*dx,-d+.114+j*dy
            panel(x,y,dx-.052,dy-.061,.031,'33577b' if (i+j)%3 else '2a4769')
            panel(x+dx*.48,y,.019,dy-.061,.044,'7396a4')
            for m in range(1,4):
                panel(x,y+m*dy*.244,dx-.052,.02,.044,'597b93')


def speed(f,number):
    f.rod((0,0,-.18),(0,0,2.274),.052,IRON,solid=True)
    f.rod((0,-.042,2.18),(0,.048,2.18),.423,RED,n=28)
    for side in SIGNS:
        sign = f.sub(0,0,2.18,0 if side>0 else pi)
        sign.rod((0,.046,0),(0,.063,0),.346,IVORY,n=28)
        for x,digit in zip((-.118,.118),number):
            strokes = {'2':'abdeg','5':'acdfg','0':'abcefg','7':'abf'}[digit]
            for j,seg in enumerate('abcdefg'):
                if seg not in strokes:
                    continue
                u,v = [(0,.16),(.078,.08),(-.078,.08),(0,0),(-.078,-.08),(.078,-.08),(0,-.16)][j]
                sign.b(x+u,.075,v,.192 if not u else .042,.023,.044 if not u else .162,IRON)


def utilities(f,k,s):
    if k=='pump':
        f.b(0,0,.05,1.63*s,5*s,.27,'c4baa7',True)
        for side in SIGNS:
            q = f.sub(0,side*1.3*s,.18)
            q.b(0,0,.72,.87*s,1.28*s,1.46,RED,True)
            q.b(0,0,1.45,.91*s,1.32*s,.086,IVORY)
            for x in SIGNS:
                q.b(.438*s*x,0,1.04,.06,.96,.58,IVORY)
                q.b(.475*s*x,0,1.12,.024,.78,.231,GLASS)
                q.b(.479*s*x,0,.87,.028,.43,.078,IRON)
            hose = [(.26,-.47,1.39),(.67,-.41,1.17),(.76,-.26,.31),
                    (.72,.32,.18),(.62,.51,.44),(.49,.48,1.05)]
            for a,b in zip(hose,hose[1:]):
                q.rod(a,b,.039,TIRE)
            q.rod(hose[-1],(.39,.44,1.22),.073,GOLD)
    elif k=='hydrant':
        f.rod((0,0,-.132),(0,0,1.04*s),.177,RED,n=12,solid=True)
        for h in (.066,.84):
            f.rod((0,0,h*s),(0,0,(h+.08)*s),.237,'912f24',n=12)
        f.ball(0,0,1.018*s,.201,RED,rz=.7)
        for side in SIGNS:
            f.rod((0,0,.546),(side*.35,0,.546),.11,RED,n=9)
            f.rod((side*.32,0,.546),(side*.408,0,.546),.137,GOLD,n=8)
    elif k=='hosec':
        def coil(i):
            r = .103+i*.00383
            return r*cos(i*pi/10),r*sin(i*pi/10),.048
        for i in range(70):
            f.rod(coil(i),coil(i+1),.038,'447958',n=5)
        f.rod(coil(70),(-.411,.27,.056),.041,'375e47')
        f.rod((-.411,.27,.056),(-.376,.39,.075),.056,GOLD,.034)
    elif k=='pumpwell':
        f.rod((0,0,-.27),(0,0,.313),1.5*s,'bdb398',n=24,solid=True)
        f.rod((0,0,.313),(0,0,.354),1.25*s,'647c7b',n=24)
        f.b(0,0,.407,2.59,.226,.114,IRON)
        f.rod((0,0,.387),(0,0,1.48),.216,'4a776c',.126,n=10)
        f.rod((0,0,1.29),(.699,0,1.29),.09,IRON)
        f.rod((.699,0,1.29),(.699,0,1.039),.094,IRON)
        f.rod((0,0,1.579),(-.83,0,1.34),.067,WOOD)
        f.ball(0,0,1.514,.158,'538575')
        f.rod((.685,.015,.472),(.685,.015,.807),.191,'a37a51',.228,n=10)
        f.rod((.685,.015,.805),(.685,.015,.818),.194,'47636b',n=10)
    elif k=='boom':
        f.b(0,0,.579,.514,.522,1.226,IRON,True)
        f.b(0,0,1.235,.542,.55,.135,GOLD)
        for j in range(11):
            f.rod((.126+.112*j*s,0,1.12+.44*j*s),(.126+.112*(j+1)*s,0,1.12+.44*(j+1)*s),
                  .114,RED if j%2 else IVORY,n=6)
    elif k=='awning_b':
        # The shop faces away from the awning marker's local +Y.
        for j in range(12):
            x = (j-6)*5*s/12
            c = BLUE if j%2 else IVORY
            w = 5*s/12
            f.q((x,.31,3.06),(x,-1.89,2.63),(x+w,-1.89,2.63),(x+w,.31,3.06),c)
            f.b(x+w/2,-1.89,2.547,w,.054,.186,c)
            f.tri((x,-1.919,2.47),(x+w,-1.919,2.47),(x+w/2,-1.919,2.367),c)
        for x in (-3.5,3.5):
            f.rod((x,.18,2.27),(x,-1.88,2.617),.041,IRON)


def freight(f,k,scale=1.):
    a,b = AXLES[k]
    f = Chassis(f,a,b)
    small = k=='forklift'
    r = .286 if small else (.471 if k=='van' else .607)
    for side in SIGNS:
        for x in (-a,a):
            wheel(f,x,b*side,r,IRON)
        if k=='lorry':
            wheel(f,-a+1.39,b*side,r,IRON)
    if small:
        f.b(-.238,0,.559,2.02,1.065,.698,GOLD,True)
        f.b(-.34,0,1.041,.575,.65,.207,TIRE)
        f.b(-.63,0,1.381,.13,.653,.656,TIRE)
        f.b(-.217,0,2.16,1.48,1.197,.124,GOLD)
        for s in SIGNS:
            f.b(-.817,.49*s,1.501,.081,.079,1.29,IRON)
            f.b(.498,.49*s,1.501,.081,.079,1.29,IRON)
            f.b(.792,.37*s,1.327,.107,.126,2.522,IRON)
            f.b(1.185,.37*s,.124,.956,.121,.071,IRON)
        return
    end = {'van':3.56,'lorry':5.13,'plow':2.49}[k]
    roof = 3.11 if k=='van' else 3.42
    color = {'van':'e7dcbf','lorry':'568679','plow':'db9134'}[k]
    rear = -3.37 if k=='plow' else -end
    f.b((rear+end)/2,0,r*1.49,end-rear,b*1.93,r,IRON,True)
    coachwork(f,[(r,end-2.29,end,b,color),(1.97,end-2.29,end,b,color),
                 (roof-.16,end-2.27,end-.29,b-.084,GLASS),
                 (roof,end-2.31,end-.23,b,IVORY)],True)
    mid = (rear+end-2.42)/2
    high = 2.33 if k=='plow' else roof+.23
    f.b(mid,0,(high+1.13)/2,end-rear-2.42,2*b+.096,high-1.13,'c4c3af',True)
    for s in SIGNS:
        f.b(mid,s*(b+.056),1.573,end-rear-2.42,.054,.186,color)
        f.b(end,.761*s,1.56,.063,.38,.229,IVORY)
        f.rod((end-.17,(b-.06)*s,1.97),(end-.454,(b-.14)*s,roof-.13),.088,color)
        for i in range(5):
            f.b(mid+(i-2)*(end-rear-2.65)/4,s*(b+.071),(high+1.24)/2,.068,.084,high-1.24,IRON)
        f.b(rear-.037,s*.628,(high+1.17)/2,.075,.061,high-1.17,IRON)
    f.b(end,0,1.015,.163,b*2,.205,CHROME)
    for i in range(4):
        f.b(end+.02,0,1.32+i*.127,.04,1.01,.069,IRON)
    if k=='plow':
        # Rolled steel blade, canted to discharge snow on one side.
        width = 2.46*scale
        def blade(y,h):
            return 3.31+.155*y+.37*(h-.78)**2,y,h
        heights = (.109,.26,.537,.782,1.039,1.29,1.486)
        for j,(lo,hi) in enumerate(zip(heights,heights[1:])):
            f.q(blade(-width,lo),blade(width,lo),blade(width,hi),blade(-width,hi),
                RED if j else IRON,True)
            for side in SIGNS:
                f.rod(blade(side*width,lo),blade(side*width,hi),.052,GOLD)
        for side in SIGNS:
            y = side*.783
            f.rod((2.21,y,.788),blade(y,.442),.129,IRON)
            f.rod((2.351,y,.791),blade(y,1.173),.074,CHROME)
            f.rod((1.19,y,roof),(1.19,y,roof+.078),.156,IRON)
            f.rod((1.19,y,roof+.078),(1.19,y,roof+.263),.133,GOLD,.092,n=9)
        for j in range(12):
            f.rod(blade(width*(j/6-1),1.486),blade(width*((j+1)/6-1),1.486),
                  .069,IVORY if j%2 else RED)


def workshop(f,k,s):
    if k=='hoist':
        for side in SIGNS:
            x = side*2.46
            f.b(x,0,.086,.44,2.81,.247,IRON,True)
            for y in (-1.25,1.25):
                f.rod((x,y,.161),(x,0,3.74),.122,GOLD)
        f.b(0,0,3.74,5.39,.257,.325,IRON)
        f.b(.344,0,3.567,.469,.419,.417,GOLD)
        f.rod((.344,0,3.48),(.344,0,2.08),.034,IRON)
        for j in range(9):
            def hook(i):
                return .47-.13*cos(i*.502),0,2.08-.13*sin(i*.502)
            f.rod(hook(j),hook(j+1),.033,IRON)
    elif k=='watertank':
        for i in range(4):
            q = f.sub(0,0,0,i*pi/2)
            q.rod((-s,-s,-.33),(-s,-s,3.647),.089,IRON,solid=True)
            q.rod((-s,-s,.266),(s,-s,3.39),.053,IRON)
        f.rod((0,0,3.42),(0,0,6.26),1.625*s,'94aba8',n=18)
        for h in (3.46,4.75,6.09):
            f.rod((0,0,h),(0,0,h+.12),1.651*s,IRON,n=18)
        f.rod((0,0,6.26),(0,0,6.872),1.706*s,'777d78',.166,n=18)
        f.rod((0,0,-.09),(0,0,3.45),.154,'799694')
    elif k=='icebox':
        f.b(0,0,.49,2.38*s,1.57*s,1.021,IVORY,True)
        for x in SIGNS:
            f.b(x*.598*s,0,1.058,1.136*s,1.48*s,.159,BLUE)
            f.b(x*.598*s,.081,1.154,.873*s,.854*s,.067,'94c6ca')
    elif k=='vending':
        f.b(0,0,.973,1.09,.856,1.97,RED,True)
        f.b(0,.427,1.372,.965,.039,.864,IRON)
        for i in range(3):
            for j in range(5):
                x,h = (j-2)*.171,1.021+i*.264
                f.rod((x,.462,h),(x,.462,h+.174),.06,[GOLD,IVORY,'79a281',RED,BLUE][(i+j)%5])
            f.b(0,.469,.994+i*.264,.936,.12,.032,CHROME)
        f.b(0,.437,.342,.77,.078,.23,TIRE)
        f.b(.269,.463,.737,.281,.095,.124,IVORY)
    elif k=='signpost':
        f.rod((0,0,-.23),(0,0,2.77),.086,WOOD,solid=True)
        for j,c in enumerate(('567c6c','9d5338',BLUE)):
            q = f.sub(0,0,2.47-j*.327,(0,pi,.58)[j])
            q.b(.329,0,0,1.171*s,.184,.258,c)
            for side in SIGNS:
                q.tri((.329+.58*s,.087*side,.184),(.329+.58*s,.087*side,-.184),
                      (.329+.86*s,.087*side,0),c)
    elif k=='fuelsign':
        for x in (-.917,.917):
            f.b(x,0,1.469,.154,.154,3.158,IRON,True)
        f.b(0,0,3.261,2.595,.464,1.736,RED)
        for s1 in SIGNS:
            f.b(-.171,.244*s1,3.25,.921,.084,1.105,IVORY)
            f.b(-.171,.298*s1,3.469,.601,.069,.393,GLASS)
            f.rod((.724,.266*s1,3.627),(.724,.266*s1,2.95),.057,IVORY)
            f.rod((.724,.266*s1,2.95),(.27,.266*s1,3.024),.057,IVORY)
    elif k=='booth':
        f.b(0,0,.589,2.14,2.46,1.27,'637e75',True)
        f.b(0,0,1.808,2.07,2.39,1.181,GLASS,True)
        for x in SIGNS:
            for y in SIGNS:
                f.b(x*1.027,y*1.182,1.784,.133,.121,1.254,IVORY)
        f.b(0,0,2.486,2.43,2.81,.201,IRON)
        f.b(0,1.317,1.223,1.81,.391,.106,WOOD)


def station(f,k,s):
    if k=='ticketm':
        f.b(0,0,.096,1.19,.814,.247,IRON,True)
        f.b(0,0,1.025,1.138,.754,1.677,BLUE,True)
        f.b(0,0,1.879,1.212,.837,.124,IVORY)
        f.b(0,.38,1.339,.993,.056,.732,IRON)
        f.b(-.109,.419,1.338,.664,.031,.518,'9cd1c1')
        for i,c in enumerate((GOLD,IVORY,RED)):
            f.b(.351,.426,1.17+.173*i,.127,.045,.107,c)
        f.b(.288,.418,.831,.331,.126,.116,GOLD)
        f.b(.288,.49,.831,.246,.023,.044,TIRE)
        f.b(-.128,.394,.542,.714,.063,.218,TIRE)
        f.b(-.128,.463,.437,.737,.211,.06,CHROME)
    elif k=='mapboard':
        for x in (-1.121,1.121):
            f.b(x,0,1.094,.136,.145,2.322,WOOD,True)
        f.b(0,0,1.471,2.223,.122,1.373,'56796d',True)
        f.b(0,0,2.268,2.608,.508,.143,WOOD)
        route = [(-.89,1.15),(-.53,1.56),(-.142,1.56),(.23,1.24),(.54,1.24),(.892,1.74)]
        for side in SIGNS:
            f.b(0,.067*side,1.47,2.041,.029,1.199,IVORY)
            for (x,h),(u,v) in zip(route,route[1:]):
                f.rod((x,.088*side,h),(u,.088*side,v),.03,BLUE)
            for i,(x,h) in enumerate(route):
                f.rod((x,.091*side,h),(x,.138*side,h),.07,RED if i==2 else GOLD,n=10)
    elif k=='gates':
        for i in range(-2,3):
            x = 1.4*s*i
            f.b(x,0,.49,.218,1.67*s,1.03,CHROME,True)
            f.b(x,0,1.017,.24,1.71*s,.126,IRON)
            for side in SIGNS:
                f.b(x,.863*s*side,1.014,.174,.032,.073,'6dd99b' if side>0 else RED)
                f.b(x,.585*s*side,1.088,.148,.154,.023,GOLD)
            if abs(i)<2:
                f.b(x+.126,0,.644,.052,1.16*s,.569,GLASS)


def drainage(f,k,s):
    if k=='grate':
        z = max(0.,ground(f.x,f.y)+.087-f.h) if ground else 0.
        f.b(0,0,z,.714,.416,.042,TIRE)
        for y in (-.188,0,.188):
            f.b(0,y,z+.029,.714,.042,.032,'737a72')
        for j in range(-5,6):
            f.b(.067*j,0,z+.03,.031,.39,.036,'85877a')
    else:
        # Headwall with twin outfalls, deep stone collars and recessed iron grilles.
        f.b(0,0,.449,.546*s,4.36*s,1.891,'97998c',True)
        f.b(0,0,1.425,.73*s,4.52*s,.196,'bfbca7')
        for side in SIGNS:
            f.b(0,side*2.065*s,.417,.79*s,.32*s,1.98,'aaa999')
            y = side*1.014*s
            for face in SIGNS:
                # Frame.rod caps its second end only.
                f.rod((face*.25*s,y,.429),(face*.383*s,y,.429),.809,'c2bfae',n=16)
                f.rod((face*.382*s,y,.429),(face*.388*s,y,.429),.672,'273c3c',n=16)
                x = face*.395*s
                for j in range(-2,3):
                    h = (.672**2-(j*.231)**2)**.5
                    f.rod((x,y+j*.231,.429-h),(x,y+j*.231,.429+h),.034,'626c66')


def prop(f: Frame, p, rng):
    k,s = p['kind'],p.get('scale',1.)
    if k in FLEET:
        car(f,k,s,rng)
    elif k in AXLES:
        freight(f,k,s)
    elif k in ('ticketm','mapboard','gates'):
        station(f,k,s)
    elif k in ('grate','culvert'):
        drainage(f,k,s)
    elif k in ('hoist','watertank','icebox','signpost','fuelsign','vending','booth'):
        workshop(f,k,s)
    elif k=='gtruck':
        truck(f)
    elif k in ('skip_g','skip_b','skip_y','skip_r'):
        skip(f,k)
    elif k in ('arrow','yield','giveway','bayg','bayh','busbox','cbay','baya','stopline'):
        markings(f,k,s)
    elif k=='bs_wood':
        shelter(f)
    elif k in ('evpost','psign','paypost'):
        equipment(f,k)
    elif k in ('cport_g','cport_v','cport_w','solcan','clothcan'):
        canopy(f,k,rng)
    elif k in ('sp_25','sp_50','sp_70'):
        speed(f,k[-2:])
    elif k in ('pump','hydrant','pumpwell','hosec','boom','awning_b'):
        utilities(f,k,s)
    elif k!='sr_wheat':
        return False
    # sr_wheat denotes the grocery chimney baked with building 11059.
    return True
