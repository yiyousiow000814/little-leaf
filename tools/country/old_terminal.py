"""Finish #91 in its existing door frame. Metres right, inward, up.
Run python tools/country/old_terminal.py from the checkout root.
"""
from math import pi, sin, cos
from pathlib import Path
import struct
import json
import zlib
import numpy as np

FACES, COLORS = [], []
STONE, LIP, IRON, BRASS = "ecd4a4", "ffeac0", "47746a", "b38a56"
FRAME, GLASS, COPPER = "ece1cf", "849fb4", "779b88"


def tri(a, b, c, tint, kind=0):
    FACES.append((a, b, c))
    COLORS.append((*bytes.fromhex(tint), kind))


def quad(a,b,c,d,col,kind=0):
    tri(a,b,c,col,kind)
    tri(c,d,a,col,kind)


def panel(x,y,z,w,h,col,kind=0):
    quad((x-w/2,y,z),(x+w/2,y,z),(x+w/2,y,z+h),(x-w/2,y,z+h),col,kind)


def box(x,y,z,w,d,h,col,kind=0):
    a,b=x-w/2,x+w/2
    c,e=y-d/2,y+d/2
    corners=[(a,c),(b,c),(b,e),(a,e)]
    for i,p in enumerate(corners):
        q=corners[(i+1)%4]
        quad((*p,z),(*q,z),(*q,z+h),(*p,z+h),col,kind)
    quad(*[(*p,z+h) for p in corners],col,kind)
    quad(*[(*p,z) for p in reversed(corners)],col,kind)


def arch(x,y,z,r,t,col,full=False,depth=.09,blocks=0):
    count=blocks or (52 if full else 32)
    for i in range(count):
        gap=.009 if blocks else 0.
        a=(pi*2 if full else pi)*i/count+gap
        b=(pi*2 if full else pi)*(i+1)/count-gap
        def pt(angle,radius,back=0.):
            return x+cos(angle)*radius,y+back,z+sin(angle)*radius
        quad(pt(a,r),pt(a,r+t),pt(b,r+t),pt(b,r),col)
        for radius in (r,r+t):
            if radius:
                quad(pt(a,radius),pt(b,radius),pt(b,radius,depth),pt(a,radius,depth),col)


def spindle(x,y,profile,col,steps=30,kind=0):
    for (r,h),(s,k) in zip(profile,profile[1:]):
        for i in range(steps):
            a,b=2*pi*i/steps,2*pi*(i+1)/steps
            def p(t,r,z):return (x+r*cos(t),y+r*sin(t),z)
            quad(p(a,r,h),p(b,r,h),p(b,s,k),p(a,s,k),col,kind)


def opening(x,z,r,height):
    spring=z+height
    panel(x,-3.759,z,2*r,height,GLASS,3)
    arch(x,-3.759,spring,0,r,GLASS,depth=.006)
    arch(x,-3.82,spring,r-.067,.074,IRON)
    arch(x,-3.825,spring,r+.008,.169,STONE,blocks=13)
    for sign in (-1,1):
        box(x+sign*(r+.091),-3.75,z,.166,.16,height,STONE)
        box(x+sign*(r-.04),-3.79,z,.086,.083,height,IRON)
        box(x+sign*(r+.09),-3.79,spring-.075,.27,.21,.12,LIP)
    for y in (spring,z+.43*height):
        box(x,-3.797,y-.028,2*r,.06,.058,IRON)
    box(x,-3.804,z,.056,.06,height+r-.006,IRON)
    box(x,-3.805,z-.126,2*r+.52,.33,.125,LIP)
    for sign in (-1,1):
        a=x+sign*(r-.05)*.707
        b=spring+(r-.05)*.707
        quad((x-.029,-3.80,spring),(x+.029,-3.80,spring),(a+.022,-3.80,b),(a-.022,-3.80,b),IRON)


def porch():
    # Keep the opening and the two moving leaves clear.
    for x in (-3.92,4.12):
        box(x,-3.659,0,4.94,.174,9.99,"eed3a2",1)
    box(.1,-3.662,3.55,3.18,.175,6.44,"eed3a2",1)
    for x in (-3.75,.1,3.95):opening(x,4.84,1.06,2.27)
    for x in (-3.75,3.95):opening(x,.77,1.03,1.57)
    for x in (-6.16,6.36):
        for k in range(22):
            box(x,-3.765,k*.45,.56+(k%2)*.19,.13,.432,'fff1d8',13)
        box(x,-3.68,10.1,.42,.52,1.71,STONE)
        spindle(x,-3.68,[(.28,11.81),(.16,11.92),(.23,12.09),(0,12.44)],LIP,8)
    for i in range(39):
        box(-6.17+i*.33,-3.785,9.62,.17,.25,.25,STONE)
    for z,d,h,c in [(9.88,.57,.14,LIP),(10.02,.32,.21,STONE),(11.36,.45,.17,LIP)]:
        if z>11:
            for sign in [-1,1]:box(.1+sign*3.93,-3.74,z,5.28,d,h,c)
        else:box(.1,-3.74,z,13.32,d,h,c)
    box(.1,-3.75,10.23,12.28,.14,1.13,STONE,1)
    # Existing clock and hands move together in terminal91.gd.
    arch(.1,-3.961,11.23,1.045,.077,IRON,True,.22)
    arch(.1,-3.943,11.23,1.122,.21,STONE,True,.21)
    arch(.1,-3.972,11.23,1.326,.054,LIP,True,.24)
    for x in (-4.61,4.81):
        spindle(x,-5.95,[(.178,0),(.178,.24),(.126,.36),(.082,.45),(.072,3.25),(.16,3.49)],IRON,16)
        for sign in (-1,1):
            for i in range(9):
                def pt(j,t):
                    a=j*pi/18
                    return x+sign*(.62-.62*cos(a)),-5.97,2.88+.62*sin(a)+t
                quad(pt(i,0),pt(i+1,0),pt(i+1,.065),pt(i,.065),IRON)
        for sign in (-1,1):
            beam((x,-5.945,2.64),(x+sign*.91,-5.945,3.47),.031,IRON)
            beam((x+sign*.91,-5.945,3.47),(x+sign*1.5,-5.945,3.47),.034,IRON)
        beam((x,-5.95,2.73),(x,-4.73,3.46),.038,IRON)
    for x in (-5.76,-3.,-.03,3.2,5.96):
        beam((x,-3.8,4.72),(x,-6.03,3.66),.022,IRON)
        box(x,-3.84,4.56,.102,.16,.27,BRASS)
    for x in (-3.75,.1,3.95):
        spindle(x,-5.35,[(.065,3.49),(.065,3.27),(.24,3.14),(.25,3.093)],IRON,16)
        spindle(x,-5.35,[(.02,2.968),(.115,3.03),(.115,3.12)],'fff2bc',16,11)
    box(.1,-4.88,3.46,12.48,2.70,.15,IRON)
    box(.1,-4.88,3.608,12.40,2.64,.06,"829a89")
    for i in range(31):
        box(-6.01+i*.408,-4.93,3.661,.028,2.65,.039,IRON)
    for i in range(81):
        x=-5.98+i*.152
        box(x,-6.185,3.317,.139,.08,.15,LIP)
        tri((x-.069,-6.225,3.317),(x,-6.225,3.25),(x+.069,-6.225,3.317),LIP)
    box(.1,-6.14,3.66,5.54,.166,1.02,IRON)
    panel(.1,-6.232,3.726,5.40,.89,"fff1c5")


def roof():
    # Windowed drum visible above the pediment in the elevated reference.
    # Keep the surveyed footprint and the 5 m copper rise.
    def ring(t,h,lip=0.):
        return .1+(6.5+lip)*cos(t),4+(7.5+lip)*sin(t),h
    for i in range(96):
        a,b=i*pi/48,(i+1)*pi/48
        for z,t,d,c in [(11.33,12.64,0.,'b6a582'),(11.42,11.55,.075,'eee2c6'),(12.52,12.70,.095,'ded2b9')]:
            quad(ring(a,z,d),ring(b,z,d),ring(b,t,d),ring(a,t,d),c)
            if d:
                for h in (z,t):quad(ring(a,h,d),ring(b,h,d),ring(b,h),ring(a,h),c)
    for i in range(16):
        a=i*pi/8
        for r,l,h,t,c,k in [(.067,.037,11.62,12.44,'ede3d1',0),(.056,.061,11.68,12.38,GLASS,3),(.004,.086,11.68,12.38,FRAME,0)]:
            quad(ring(a-r,h,l),ring(a+r,h,l),ring(a+r,t,l),ring(a-r,t,l),c,k)
    start=len(FACES)
    # Replace the faceted copper cap with a raised rib at each sheet joint.
    for j in range(18):
        def point(i,angle,extra=0):
            t=pi*i/36
            return (.1+(6.5+extra)*cos(angle)*cos(t),4+(7.5+extra)*sin(angle)*cos(t),11.4+(5+extra)*sin(t))
        for i in range(128):
            a=i*pi/64
            b=(i+1)*pi/64
            quad(point(j,a),point(j,b),point(j+1,b),point(j+1,a),COPPER,6)
        for i in range(16):
            a=i*pi/8
            for side in (-1,1):
                quad(point(j,a+side*.009),point(j,a,.064),point(j+1,a,.064),point(j+1,a+side*.009),"507a6d")
    spindle(.1,4.,[(1.,16.3),(1.04,16.48),(.77,16.57),(.77,17.52),(.99,17.54),(.94,17.72),(.5,18.16),(.12,18.48),(0,18.58)],COPPER)
    spindle(.1,4.,[(.78,16.57),(.78,17.52)],"344c55",28)
    for i in range(10):
        t=pi*i/5
        box(.1+.79*cos(t),4.+.79*sin(t),16.51,.115,.115,1.04,FRAME)
    spindle(.1,4.,[(.12,18.40),(.195,18.56),(.075,18.74),(0.,19.19)],BRASS,16)
    for i in range(start,len(FACES)):
        FACES[i]=tuple((x,y,z+1.26) for x,y,z in FACES[i])
    for x,width,front in [(-14.92,17.1,0),(15.1,17.,0),(-29.95,13,-3.5),(30.1,13,-3.5)]:
        box(x,front-.13,8.98,width+.36,.4,.19,FRAME)
        box(x,front-.18,9.15,width+.43,.43,.116,IRON)
        for i in range(int(width/.69)):
            box(x-width*.5+.43+i*.69,front-.124,8.82,.11,.26,.166,STONE)
    for x in [-20.5,-15.15,-9.78,9.83,15.22,20.62]:
        box(x,1.74,9.34,1.69,2.68,.96,STONE)
        for i in range(14):
            def pt(j,y):
                t=j*pi/14
                return x+.97*cos(t),y,10.27+.93*sin(t)
            quad(pt(i,.31),pt(i+1,.31),pt(i+1,3.04),pt(i,3.04),"57636a")
            tri(pt(i,.31),pt(i+1,.31),(x,.31,10.27),STONE)
        arch(x,.23,10.27,.845,.142,LIP,depth=.19)
        arch(x,.21,10.13,0,.55,GLASS,True)
        arch(x,.15,10.13,.55,.083,FRAME,True)
        box(x,.18,9.56,.05,.089,1.14,FRAME)
        box(x,.18,10.11,1.14,.08,.05,FRAME)
    for x in [-30,-18,-12,12,18,30]:
        box(x,4.8,11.8,.94,.76,2.05,"b9694f",4)
        box(x,4.8,13.84,1.11,.94,.144,STONE)
        for u in [-.233,.233]:
            spindle(x+u,4.8,[(.145,13.96),(.136,14.37),(.175,14.39),(.175,14.48),(0,14.48)],"a95b45",12)



def beam(a,b,r,col,sides=7):
    a,b=np.array(a),np.array(b)
    axis=b-a
    axis/=np.linalg.norm(axis)
    u=np.cross(axis,[1,0,0] if abs(axis[0])<.88 else [0,1,0])
    u*=r/np.linalg.norm(u)
    v=np.cross(axis,u)
    ring=[u*cos(2*pi*i/sides)+v*sin(2*pi*i/sides) for i in range(sides)]
    for i,x in enumerate(ring):
        y=ring[i-1]
        quad(a+x,a+y,b+y,b+x,col)


def seating():
    # Match every bench in the graded hall, including the platform slope.
    with Path('game/terrain/places/halls_oldcity.bin').open('rb') as file:
        def block():
            sz,ln=struct.unpack('<II',file.read(8))
            raw=zlib.decompress(file.read(ln))
            assert len(raw)==sz
            return np.frombuffer(raw,'<f4')
        world=block().reshape(-1,3)
        block()
        colors=block().reshape(-1,4)
    assert len(world)==106776
    axes=np.array([[.9394,0,-.3429],[-.3429,0,-.9394],[0,1,0]])
    pos=(world-[9881.99,88.3,9859.27])@np.linalg.inv(axes)
    rows=[]
    for start in range(94680,len(world),504):
        row=pos[start:start+504]
        assert np.allclose(colors[start+324,:3],np.array([173,110,70])/255)
        x,y,z=(row.min(0)+row.max(0))*.5
        base=row[:,2].min()+.075
        side=np.sign(row[-72:,1].mean()-y)
        rows.append((x,y,base,side))
    # Move 40 cm away from the west aisle for continuous walking clearance.
    rows.extend([(x,-6.4,0.,1.) for x in (-12.,12.)])
    for x,y,base,side in rows:
        for i in range(4):
            box(x,y+side*(.13*i-.199),base+.41,2.4,.116,.054,["cc945f","b57f54","d39b66","c48c56"][i],8)
        for i in range(2):
            box(x,y+side*(.202+i*.051),base+.55+i*.179,2.4,.063,.155,["c58953","da9c63"][i],8)
        for xx in (x-.975,x+.975):
            def p(d,h):return xx,y+side*d,base+h
            for sign in (-1,1):
                box(xx,y+side*sign*.235,base-.022,.131,.11,.048,IRON)
                beam(p(sign*.23,.009),p(sign*.15,.401),.033,IRON)
            beam(p(-.269,.398),p(.259,.398),.041,IRON)
            beam(p(.204,.406),p(.292,.903),.026,IRON)
            beam(p(-.212,.452),p(-.212,.597),.023,IRON)
            for j in range(5):
                def curve(i):
                    a=pi*i/10
                    return p(-.112-.10*cos(a),.597+.10*sin(a))
                beam(curve(j),curve(j+1),.022,IRON)
            beam(p(-.112,.697),p(.207,.697),.022,IRON)
            for i in range(2):
                h=.629+.179*i
                beam(p(.166+i*.051,h),p(.151+i*.051,h),.016,BRASS)
    # Small three-light standards occupy unused bays between the benches.
    for x,y in [(-9.,-7.),(9.,-7.),(-32.8,25.45),(-11.45,28.1),(8.7,25.45),(-21.9,43.12),(9.1,43.12)]:
        z=0. if y<0. else .901-.004*x
        spindle(x,y,[(.176,z-.03),(.176,z+.115),(.108,z+.174),(.069,z+.52),(.05,z+3.25),(.09,z+3.36)],IRON,12)
        for dx in (-.34,0,.34):
            h=z+3.55-.91*abs(dx)
            beam((x,y,z+2.96),(x+dx,y,h),.032,IRON)
            spindle(x+dx,y,[(.041,h-.03),(.101,h+.065),(.064,h+.12)],BRASS,10)
            spindle(x+dx,y,[(.058,h+.11),(.072,h+.36),(.053,h+.41),(0,h+.44)],"fff4bb",10)


def sash():
    # Sills and shallow casings follow the surviving stonework, not a uniform grid.
    for x in [-21.15,-17.45,-14.02,-11.15,-8.28,8.38,11.02,13.82,16.48,19.25,21.85,
              -25.,-34.38,-31.12,-27.88,25.15,28.02,31.27,34.52]:
        v=-3.5 if abs(x)>23 else 0.
        for level in range(2):
            bottom=(4.5 if abs(x)>27 else 4.15)+3*level
            top=(5.8 if abs(x)>27 else 5.75)+3*level
            box(x,v-.12,bottom-.104,1.47,.318,.101,LIP)
            box(x,v-.077,top+.03,1.39,.192,.099,STONE)
            for dx in [-.584,.584]:
                box(x+dx,v-.072,bottom-.02,.078,.16,top-bottom+.049,FRAME)
            if level==0 and x in (-21.15,-11.15,11.02,19.25,-31.12,31.27):
                box(x,v-.23,bottom,1.13,.28,.18,"996644",8)
                for k in range(22):
                    t=x-.504+k*.048
                    h=bottom+.21+.071*sin(k*2.45+x)
                    for side in [-1,1]:
                        tri((t,v-.246,bottom+.16),(t+.09*side,v-.35,h+.112),(t+.047*side,v-.37,h-.004),"77984e")
                    if k%3==0:
                        box(t,v-.316,h,.07,.058,.064,"ff9b93" if k%2 else "fff8c6")


def joints(tris):
    """Close the daylight between independent driveway aprons.
    The height of a parked wheel and the ramp lip stay as surveyed.
    """
    from collections import Counter
    edges=Counter(tuple(sorted((tuple(a),tuple(b)))) for face in tris
                  for a,b in zip(face,np.roll(face,1,axis=0)))
    rim=np.array([pair for pair,n in edges.items() if n==1])
    for u,v,slope in [(-32.9,-21.99,.115),(-27.32,-21.56,.101),
                      (-22.86,-21.15,.101),(-18.39,-20.83,.074),
                      (-14.45,-20.53,.074)]:
        # The last pair frames a wider inset between driveways.
        wide=u>-15
        def span(y):
            crossing=rim[(rim[:,:,1].max(1)>=y)&(rim[:,:,1].min(1)<y)]
            l,r=crossing[:,0],crossing[:,1]
            p=l+(r-l)*((y-l[:,1])/(r[:,1]-l[:,1]))[:,None]
            cut=u-(y+17)*slope
            pair=p[abs(p[:,0]-cut)<(.94 if wide else .34)]
            if len(pair)!=2:return None
            pair=pair[pair[:,0].argsort()]
            pair[:,0]+=[-.009,.009]
            pair[:,2]-=.008
            return pair
        last=None
        for y in np.linspace(v,-16.515,56):
            current=span(y)
            if current is not None and last is not None:
                a,b=last
                c,d=current
                quad(a,b,d,c,"adbd68" if wide else "b6a994",10 if wide else 0)
            last=current


def rail(a,b,height=.95):
    a,b=np.array(a),np.array(b)
    d=b-a
    length=np.linalg.norm(d[:2])
    side=np.array([-d[1],d[0],0.])/length
    def bar(p,q,w,h,color):
        t=side*w/2
        z=np.array([0,0,h])
        loop=[p-t,p+t,p+t+z,p-t+z]
        for i,x in enumerate(loop):
            y=loop[(i+1)%4]
            quad(x,y,y+q-p,x+q-p,color)
    up=np.array([0.,0.,1.])
    # Projecting segmented limestone plinth with a small moulded top.
    if length>=3. and abs(d[2])/length<.1:
        count=int(length/.92)+1
        for j in range(count):
            p=a+d*((j+.007)/count)
            q=a+d*((j+.993)/count)
            bar(p-up*.022,q-up*.022,.293,.108,'bcaa90')
            bar(p+up*.086,q+up*.086,.355,.052,'efdfc5')
            for end in (p,q):
                t=side*.1775
                quad(end-t,end+t,end+t+up*.138,end-t+up*.138,'c0ac90')
        a,b=a+up*.138,b+up*.138
    bar(a+up*(height-.04),b+up*(height-.04),.062,.046,IRON)
    bar(a+up*.12,b+up*.12,.039,.035,IRON)
    bays=int(length/1.75)+1
    for j in range(8*bays+1):
        x,y,z=a+d*j/(8*bays)
        if j%8:
            box(x,y,z+.135,.023,.023,height-.15,IRON)
        else:
            box(x,y,z-.026,.074,.074,height+.07,IRON)
            box(x,y,z,.135,.135,.105,IRON)
            box(x,y,z+height+.025,.093,.093,.04,BRASS)


def concourse():
    # Survey 91: finished floor 88.30, no step. Positive v goes inside.
    # Split at the three projecting wings to meet the interior floor.
    def slab(l,r,a,b,h=0.,end=None):
        k=h if end is None else end
        quad((l,a,h),(r,a,k),(r,b,k),(l,b,h),"ded2b9",9)
    def wall(a,b,z,w):
        quad((*a,-.48),(*b,-.48),(*b,w),(*a,z),"c4b496",1)
    for l,r,back in [(-38.,-23.45,-3.49),(-23.45,-6.4,.01),(-6.4,6.60,-3.49),
                     (6.6,23.6,.01),(23.6,36.6,-3.49),(36.6,38.,-.01)]:
        slab(l,r,-8.78,back)
    slab(-9.94,38.,-12.55,-8.78)
    # The uphill car park remains at its own level. Close the cut at
    # both ends and put the guardrail on its stone coping.
    for l,r,h in [(-38.,-33.14,2.58),(-33.14,-27.92,2.42),(-27.92,-24.19,2.29),
                  (-24.19,-18.97,2.53),(-18.97,-14.42,2.32),(-14.42,-9.94,1.74)]:
        box((l+r)/2,-8.78,-.34,r-l,.26,h+.34,"d1c1a6",1)
        box((l+r)/2,-8.78,h,r-l,.31,.10,STONE)
        rail((l+.05,-8.78,h+.1),(r-.05,-8.78,h+.1))
    box(-9.92,-10.68,-.38,.26,3.78,2.12,"d1c1a6",1)
    box(-9.92,-10.68,1.74,.31,3.78,.1,STONE)
    rail((-9.92,-8.97,1.84),(-9.92,-12.42,1.84))
    # Street approach is 1.44 m above the station, outside the level
    # apron. Nine risers and a separate 20 m continuous rolling route.
    slab(-9.94,-3.,-16.50,-12.55,1.67,1.44)
    wall((-9.94,-12.55),(-3.,-12.55),1.67,1.44)
    rail((-9.86,-12.66,1.67),(-3.1,-12.66,1.44))
    slab(-3.,6.,-16.50,-15.27,1.44)
    for i in range(9):
        v=-12.55-i*.34
        h=.16*(i+1)
        panel(1.5,v,h-.16,9.,.16,"bfaf94")
        if i<8:slab(-3.,6.,v-.34,v,h)
        box(1.5,v+.001,h-.039,8.985,.024,.037,"e5d6ab")
    for x in (-2.95,5.95):
        rail((x,-12.55,.16),(x,-15.27,1.44))
    for x in [-3.,6.]:
        wall((x,-12.55),(x,-15.27),1.44,1.44)
    # Upper landing and the ramp. No barrier across its low exit.
    slab(6.,8.,-16.5,-12.55,1.44)
    slab(8.,28.,-16.5,-12.55,1.44,0.)
    slab(28.,38.,-16.5,-12.55)
    for a,b,h,k in [(6.,8.,1.44,1.44),(8.,28.,1.44,0.)]:
        wall((a,-12.55),(b,-12.55),h,k)
        rail((a,-12.63,h),(b,-12.63,k))
    rail((8.,-16.39,1.44),(28.,-16.39,0.))
    # End returns meet the surrounding streets outside the station.
    for x,h,t in [(-38.,2.58,-40.36),(38.,.25,40.45)]:
        a=-8.78 if x<0 else -16.5
        slab(x,t,a,-2.5,0,h)
        wall((x,-2.5),(t,-2.5),0,h)
        wall((t,a),(t,-2.5),h,h)
    wall((-38.,-16.5),(-38.,-8.78),2.65,2.58)
    wall((28.,-16.5),(40.45,-16.5),0,.25)


def entrance():
    # A fixed fanlight above a pair of sliding leaves. The stone
    # spandrels fill the square corners above the true arch.
    x=.1
    z=2.19
    radius=1.327
    for i in range(36):
        a,b=pi*i/36,pi*(i+1)/36
        def curve(t):return (x+1.50*cos(t),-3.756,z+1.50*sin(t))
        p,q=curve(a),curve(b)
        quad(p,q,(q[0],p[1],3.71),(p[0],p[1],3.71),STONE,1)
    arch(x,-3.785,z,radius,.19,STONE,blocks=17)
    arch(x,-3.809,z,radius-.068,.077,IRON)
    for i in range(36):
        def edge(t):return (x+radius*cos(t),-3.734,z+radius*sin(t))
        tri((x,-3.734,z),edge(i*pi/36),edge((i+1)*pi/36),GLASS,3)
    for i in (1,2,3):
        t=i*pi/4
        dx,dz=radius*cos(t),radius*sin(t)
        quad((x-.035,-3.764,z),(x+.035,-3.764,z),(x+dx+.035,-3.764,z+dz),
             (x+dx-.035,-3.764,z+dz),IRON)
    # The inner return lines the sliding pocket and masks the old
    # rectangular door cut without intruding into the moving panels.
    box(x,-3.724,z-.06,2.79,.18,.103,IRON)
    box(x,-3.26,2.126,3.02,.25,.094,IRON)
    box(x,-3.115,3.115,3.071,.084,.125,IRON)
    for i in range(28):
        def border(j):
            a=j*pi/28
            return x+1.38*cos(a),-3.12,2.19+.921*sin(a)
        p,q=border(i),border(i+1)
        quad(p,q,(q[0],q[1],3.223),(p[0],p[1],3.223),STONE)
        quad(p,q,(q[0],q[1]-.46,q[2]),(p[0],p[1]-.46,p[2]),IRON)
    for sign in (-1,1):
        box(x+sign*1.437,-3.223,0,.147,.214,3.207,IRON)
    for sign in (-1,1):
        box(x+sign*1.42,-3.699,0,.187,.17,z,STONE)
        box(x+sign*1.323,-3.66,0,.094,.29,z,IRON)
        box(x+sign*1.431,-3.75,z-.13,.242,.218,.122,LIP)


def leaf(sign):
    x=.1+.69*sign
    # Set behind the jamb so that the doors disappear into the pockets.
    box(x,-3.448,.001,1.378,.084,.549,IRON)
    box(x,-3.499,.097,1.175,.026,.35,"3f645e")
    box(x+sign*.66,-3.455,.003,.06,.083,2.12,IRON)
    panel(x,-3.455,.54,1.32,1.59,GLASS,3)
    for dx in (-.64,.64):box(x+dx,-3.45,.52,.097,.09,1.61,IRON)
    for h in (.54,1.73,2.081):box(x,-3.453,h,1.355,.096,.062,IRON)
    box(x-sign*.536,-3.536,.815,.031,.046,.39,BRASS)


def subgrade():
    """Upper limits under the actual #91 paving, in the atlas metre grid."""
    with Path('game/town/oldcity/earth00.bin').open('rb') as file:
        file.seek(550088)
        def block():
            a,b=struct.unpack('<II',file.read(8))
            raw=zlib.decompress(file.read(b))
            assert len(raw)==a
            return np.frombuffer(raw,'<f4')
        v=block().reshape(-1,3,3).astype(float)
        block()
        tint=block().reshape(-1,3,4)
    pts=v[np.all(np.rint(tint[:,0,:3]*255)==[213,191,159],axis=1)]
    assert len(pts)==1855
    # Join the actual tessellated apron edge to the inner edge of the
    # sidewalk. Keep the existing kerb, parking bay, ramp and road intact.
    basis=np.array([[.9394,0,-.3429],[-.3429,0,-.9394],[0,1,0]])
    local=(pts.reshape(-1,3)-[9881.99,88.3,9859.27])@basis.T
    edge=np.unique(local[local[:,1]<-16.45],axis=0)
    with Path('game/town/oldcity/streets00.bin').open('rb') as file:
        file.seek(2703884)
        walk=(block().reshape(-1,3)-[9881.99,88.3,9859.27])@basis.T
    walk=walk[(walk[:,0]>-12)&(walk[:,0]<30.5)&(walk[:,1]>-20.4+.077*walk[:,0])&
              (walk[:,1]<-16.4)&(walk[:,2]>1.4-.04*walk[:,0])]
    walk=np.unique(walk,axis=0)
    assert len(walk)>30 and np.all(np.diff(walk[:,1])>-.01)
    def point(x,t):
        a=[np.interp(x,edge[:,0],edge[:,i]) for i in (1,2)]
        b=[np.interp(x,walk[:,0],walk[:,i]) for i in (1,2)]
        level=np.interp(x,[-9.94,-3,8,28],[1.67,1.44,1.44,0.])
        return x,-16.50+(b[0]+16.50)*t,level+(b[1]-level)*t
    rng=np.random.default_rng(91)
    start=len(FACES)
    concourse()
    for left,right,path in [(-9.94,.42,False),(.42,3.72,True),(3.72,30.18,False)]:
        breaks=sorted({left,right,*[x for x in [-3.,8.,28.,*edge[:,0],*walk[:,0]] if left<x<right]})
        for a,b in zip(breaks,breaks[1:]):
            quad(point(a,1),point(b,1),point(b,0),point(a,0),"ded2b9",9 if path else 10)
            if path:continue
            length=point(a,0)[1]-point(a,1)[1]
            if length<.46:continue
            for _ in range(int(32*(b-a)*length)):
                x=rng.uniform(a,b)
                if min(x-left,right-x)<.18:continue
                _,y,z=point(x,rng.uniform(.16/length,1.-.16/length))
                for k in range(3):
                    angle=rng.uniform(0,2*pi)
                    u,v=cos(angle),sin(angle)
                    h=rng.uniform(.056,.154)
                    tri((x+.022*u,y+.022*v,z-.017),(x-.022*u,y-.022*v,z-.017),
                        (x+.47*h*v,y-.47*h*u,z+h),rng.choice(["9cb359","b5bf65","95b35c","b0c979"]))
    top=[face for face,col in zip(FACES[start:],COLORS[start:]) if col[-1] in (9,10)]
    pts=np.array(top)@basis+[9881.99,88.3,9859.27]
    # Two level heel plates and one level threshold.
    for x in (8.18,9.856):
        box(x,-3.08,0,1.23,.912,.06,"dfcfb3")
    # One plaza crosses two stream boundaries. Include the western
    # parking apron but leave the adjacent planting beds unchanged.
    with Path('game/town/oldcity/earth00.bin').open('rb') as file:
        for offset,tone in [(922874,[213,191,159]),(2533313,[200,179,147])]:
            file.seek(offset)
            more=block().reshape(-1,3,3).astype(float)
            block()
            tint=block().reshape(-1,3,4)
            center=(more.mean(1)-[9881.99,88.3,9859.27])@basis.T
            keep=np.all(np.rint(tint[:,0,:3]*255)==tone,axis=1)
            keep &= (center[:,1]>-23)&(center[:,0]>-39)&(center[:,0]<41)
            if offset==2533313:
                joints((more[keep]-[9881.99,88.3,9859.27])@basis.T)
            else:
                path=np.all(np.rint(tint[:,0,:3]*255)==[225,198,156],axis=1)
                keep = path & (center[:,1]>-15.1)&(center[:,1]<-3)&(center[:,0]>39)&(center[:,0]<44)
            pts=np.concatenate([pts,more[keep]])
    samples={}
    for tri0 in pts:
        a,b,c=tri0[:,[0,2]]
        axes=np.array([b-a,c-a])
        if abs(np.linalg.det(axes))<.00001:continue
        inv=np.linalg.inv(axes)
        lo=np.floor(tri0.min(0)).astype(int)
        hi=np.ceil(tri0.max(0)).astype(int)
        for x in range(lo[0],hi[0]+1):
            for z in range(lo[2],hi[2]+1):
                s,t=(np.array([x,z])-a)@inv
                if min(s,t,1-s-t)<-.0001:continue
                y=np.dot([1-s-t,s,t],tri0[:,1])
                samples[x,z]=min(samples.get((x,z),999.),y)
    # Allow for interpolation of the two differently triangulated surfaces.
    caps={}
    for (x,z),y in samples.items():
        nearby=[samples.get((x+i,z+j),y) for i,j in ((-1,0),(1,0),(0,-1),(0,1))]
        caps[x,z]=min(y-.108,(sum(nearby)/4+y)/2-.14)
        for i,j in ((-1,0),(1,0),(0,-1),(0,1)):
            if (x+i,z+j) not in samples:
                caps[x+i,z+j]=min(caps.get((x+i,z+j),999.),y-.075)
    # A metre cell straddling the toe of a retaining wall must use
    # the lower of the adjoining levels, including diagonal neighbours.
    for (x,z),y in samples.items():
        for i in (-1,0,1):
            for j in (-1,0,1):
                at=x+i,z+j
                caps[at]=min(caps.get(at,999.),y-.14)
    with Path('game/terrain/places/terminal91_ground.bin').open('wb') as file:
        for (x,z),y in sorted(caps.items()):
            file.write(struct.pack('<HHf',x,z,y))


def open_vault(raw):
    """Remove the crossing upper-storey floors and infill inside the tall hall.
    Split the original wedges and their walk faces together at the side walls.
    """
    n, = struct.unpack_from('<I', raw)
    config = json.loads(raw[4:4+n])
    assert config[0] == [180,146,6294,0,0]
    rows = np.frombuffer(raw[4+n:], '<f4').reshape(-1,20)
    out = []
    mapping = {}
    for i,row in enumerate(rows[326:]):
        first = len(out)
        m = row[:12].reshape(3,4)
        a = m[:,3]
        points = [a, a+m[:,0], a-m[:,2]]
        x,h,z = np.min(points,axis=0)
        r,_,s = np.max(points,axis=0)
        if 3.05 < h < 8.93 and x < 6.18 and r > -5.98 and z < 3.03 and s > -11.03:
            for edge,side in [(-5.98,-1),(6.18,1)]:
                polygon = []
                for p,q in zip(points,points[1:]+points[:1]):
                    if (p[0]-edge)*side>=0:polygon.append(p)
                    if (p[0]-edge)*(q[0]-edge)<0:
                        polygon.append(p+(q-p)*((edge-p[0])/(q[0]-p[0])))
                for j in range(2,len(polygon)):
                    b,c,d = polygon[0],polygon[j-1],polygon[j]
                    if np.linalg.norm(np.cross(c-b,d-b)) < 1e-6:continue
                    cut = row.copy()
                    mat = cut[:12].reshape(3,4)
                    mat[:,0],mat[:,2],mat[:,3] = c-b,b-d,b
                    out.append(cut)
        else:
            out.append(row)
        mapping[i] = range(first,len(out))
    cfg = []
    for pair in config[1]:
        if len(pair)==2 and pair[0]==2:cfg.extend([2,j] for j in mapping[pair[1]])
        else:cfg.append(pair)
    config[1] = cfg
    config[0][2] = len(out)
    head = json.dumps(config,separators=(',',':')).encode()
    return struct.pack('<I',len(head))+head+rows[:326].tobytes()+np.asarray(out,'<f4').tobytes()


def returns():
    # Wrap the projecting masonry around the tower and finish both
    # re-entrant corners, including their exposed lengths above the wings.
    for sign in (-1,1):
        x=.1+6.5*sign
        box(x+sign*.036,-1.77,0,.093,3.62,9.87,"eed3a2",1)
        box(x+sign*.036,3.98,9.87,.093,15.10,1.54,"eed3a2",1)
        box(x+sign*.036,2.66,9.16,.092,5.26,.71,"eed3a2",1)
        for i in range(22):
            w=.49 if not i%2 else .76
            box(x+sign*.101,-3.818+w/2,i*.45,.136,w,.432,"fff1d8",13)
        for i in range(44):
            box(x+sign*.122,-3.43+i*.33,9.62,.24,.17,.248,"f3dfb9")
        for z,d,h,c in [(9.88,.51,.14,LIP),(10.02,.309,.21,STONE),(11.36,.47,.17,LIP)]:
            box(x,4.,z,d,15.09,h,c)
        # Pale, bonded stone quoins at the elbows of the two brick wings.
        for u,d in [(23.6,-1),(36.6,1)] if sign>0 else [(-23.45,1),(-36.45,-1)]:
            for j in range(20):
                w=.51 if not j%2 else .353
                h=.45*j
                box(u-d*(w/2-.055),-3.573,h,w,.17,.436,"f6e8cf",13)
                box(u+d*.045,-3.49+w/2,h,.133,w,.436,"f6e8cf",13)
        for y,z,w in [(-1.74,3.1,3.50),(-1.74,6.15,3.50)]:
            u=23.6 if sign>0 else -23.45
            box(u-sign*.054,y,z,.159,w,.098,'f0d6ae')
    # Return window reveals to the actual fanlights, with a slim pale
    # muntin on the upper sashes and opening transoms above the side pair.
    for x in (-3.75,.1,3.95):
        box(x,-3.842,4.84,.045,.018,2.266,"f4ecd6")
        box(x,-3.843,5.8,2.045,.016,.041,"f4ecd6")
        box(x,-3.848,4.642,2.43,.26,.065,'ac987b')
    for x in (-3.75,3.95):
        for i in range(4):
            box(x-.744+i*.497,-3.81,.81,.442,.045,.59,IRON)
            box(x-.744+i*.497,-3.842,.865,.353,.024,.472,'446d62')


def vaulted_hall():
    # 91, central hall. 12.10 m span, 5.6 m spring, 3.3 m rise, 3 x 3 pendants.
    for sign in (-1,1):
        x=.1+sign*6.05
        box(x+sign*.06,4.,3.01,.12,14.19,2.61,'e8debe')
        for h,w,t in [(3.12,.17,.12),(5.28,.21,.09),(5.4,.31,.17),(5.57,.35,.07)]:
            box(x,4.,h,w,14.13,t,'cfbc99')
    for y in (-2.992,11.005):
        box(.1,y,3.228,12.13,.067,5.75,'e1d8bf',12)
        box(.1,y,3.214,12.15,.214,.17,'c5ab88')
        box(.1,y,5.41,12.14,.244,.185,'cebca2')
    for x in (-3.75,.1,3.95):
        panel(x,-2.938,4.84,2.1,2.27,GLASS,3)
        arch(x,-2.919,7.11,0,1.05,GLASS,depth=.009)
        arch(x,-2.906,7.11,1.045,.137,'cfb999',depth=.026)
        for dx in (-1.05,0.,1.05):box(x+dx,-2.898,4.84,.065,.057,3.31 if dx==0 else 2.27,IRON)
        for z in (5.8,7.11):box(x,-2.91,z,2.12,.073,.062,IRON)
        box(x,-2.904,4.73,2.44,.305,.11,'c4af96')
    for x in (-3.75,3.95):
        for dx in (-.99,.99):box(x+dx,-3.005,.68,.099,.15,2.54,'bfad8a')
        box(x,-2.984,.64,2.20,.19,.135,'d0bf9e')
    for x in (14.,19.,24.):
        box(x,-10.96,.005,1.6,1.52,.095,'776249')
        for s in (-1,1):
            box(x+s*.81,-10.96,.002,.128,1.74,.14,'dbc8ab')
            box(x,-10.96+s*.81,.002,1.485,.13,.14,'dbc8ab')
    def curve(t,y,inset=0):
        return (.1+(6.05-inset)*cos(t),y,5.60+(3.30-inset)*sin(t))
    for i in range(56):
        a,b=i*pi/56,(i+1)*pi/56
        quad(curve(a,-3.07),curve(b,-3.07),curve(b,11.07),curve(a,11.07),'dfe6dc',12)
        for y in (-2.83,1.59,6.41,10.83):
            for u,v,w,k in [(-.096,.096,.118,.118),(-.096,-.096,0,.118),(.096,.096,.118,0)]:
                quad(curve(a,y+u,w),curve(b,y+u,w),curve(b,y+v,k),curve(a,y+v,k),'c8b699',12)
    for x in (-3.77,.1,3.97):
        top=5.60+3.30*(1-((x-.1)/6.05)**2)**.5
        for y in (-.65,4.,8.65):
            h=5.13 if x==.1 else 4.8
            spindle(x,y,[(.10,h+.46),(.024,h+.68),(.024,top-.16),(.16,top-.09),(.16,top+.1)],IRON,12)
            spindle(x,y,[(0,h-.14),(.13,h-.06),(.29,h+.12),(.284,h+.34),(.19,h+.46)],'fff3c9',20,11)
            spindle(x,y,[(.145,h+.39),(.34,h+.41),(.34,h+.46),(.125,h+.54),(.074,h+.61)],IRON,20)
            spindle(x,y,[(0,h-.20),(.105,h-.097),(.12,h-.06),(0,h-.05)],BRASS,12)
    # Finish the top storey beneath both hipped roofs.
    for x in (-29.95,30.1):
        box(x,4.5,9.13,12.32,15.31,.064,'efdfbd',12)
    for x in (-14.95,15.1):
        box(x,5.5,9.13,17.12,10.16,.064,'efdfbd',12)


def write(suffix=''):
    v=np.array(FACES)
    c=np.array(COLORS)
    n=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0])
    keep=np.linalg.norm(n,axis=1)>1e-7
    v,c,n=v[keep],c[keep],n[keep]
    n/=np.linalg.norm(n,axis=1)[:,None]
    basis=np.array([[.9394,0,-.3429],[-.3429,0,-.9394],[0,1,0]])
    with Path('game/terrain/places/terminal91'+suffix+'.bin').open('wb') as f:
        for block in (v@basis+[9881.99,88.3,9859.27],(n@basis).repeat(3,axis=0),c.repeat(3,axis=0)/255):
            raw=block.astype('<f4').tobytes()
            blob=zlib.compress(raw,9)
            f.write(struct.pack('<II',len(raw),len(blob))+blob)
    print(len(v),'triangles')


if __name__=='__main__':
    porch()
    entrance()
    roof()
    subgrade()
    seating()
    sash()
    returns()
    vaulted_hall()
    write()
    from rail_halls import restore_room
    Path('game/terrain/places/halls_91.bin').write_bytes(restore_room())
    for sign,label in [(-1,'_left'),(1,'_right')]:
        FACES.clear()
        COLORS.clear()
        leaf(sign)
        write(label)
