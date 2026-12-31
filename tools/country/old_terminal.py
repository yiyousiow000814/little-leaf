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


def arch(x,y,z,r,t,col,full=False,depth=.09,blocks=0,kind=0):
    count=blocks or (52 if full else 32)
    for i in range(count):
        gap=.009 if blocks else 0.
        a=(pi*2 if full else pi)*i/count+gap
        b=(pi*2 if full else pi)*(i+1)/count-gap
        def pt(angle,radius,back=0.):
            return x+cos(angle)*radius,y+back,z+sin(angle)*radius
        quad(pt(a,r),pt(a,r+t),pt(b,r+t),pt(b,r),col,kind)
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
    arch(x,-3.759,spring,0,r,GLASS,depth=.006,kind=3)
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
    # Projecting clock case. Match both platform faces at 10:10.
    arch(.1,-3.937,11.23,0,1.041,"fff7dd",True,.215,kind=12)
    arch(.1,-3.977,11.23,1.039,.083,"365950",True,.244)
    arch(.1,-3.943,11.23,1.122,.21,STONE,True,.21)
    arch(.1,-3.972,11.23,1.326,.054,LIP,True,.24)
    arch(.1,-3.967,11.23,1.015,.025,BRASS,True,.04)
    for i in range(60):
        a=i*pi/30
        def mark(r,w,y):
            return .1+r*cos(a)-w*sin(a),y,11.23+r*sin(a)+w*cos(a)
        r,w=(.772,.041) if i%5==0 else (.918,.009)
        quad(mark(r,-w,-3.946),mark(.961,-w,-3.946),mark(.961,w,-3.946),
             mark(r,w,-3.946),"344d45" if i%5==0 else "a89c79")
    for a,r,y in [(5*pi/6,.607,-3.967),(pi/6,.846,-3.997)]:
        quad(mark(-.103,-.038,y),mark(r,-.019,y),mark(r,.019,y),mark(-.103,.038,y),"253f39")
    arch(.1,-4.019,11.23,0,.068,BRASS,True,.09)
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
    for j in range(24):
        def point(i,angle,extra=0):
            t=pi*i/48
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
    spindle(.1,4.,[(.81,16.57),(.81,17.52)],"344c55",30)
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
        for i in range(32):
            def pt(j,y):
                t=j*pi/32
                return x+.97*cos(t),y,10.27+.93*sin(t)
            quad(pt(i,.31),pt(i+1,.31),pt(i+1,3.04),pt(i,3.04),"657782",15)
            tri(pt(i,.31),pt(i+1,.31),(x,.31,10.27),STONE)
        arch(x,.23,10.27,.845,.142,LIP,depth=.19)
        # Cover the joints under the round windows with lead flashing.
        box(x,.514,9.431,1.73,.76,.102,'65727b')
        box(x,.388,9.514,1.66,.592,.057,LIP)
        arch(x,.234,10.13,.639,.055,"bca789",True)
        arch(x,.21,10.13,0,.55,GLASS,True,kind=3)
        arch(x,.144,10.13,.512,.04,"767b75",True)
        for sign in (-1,1):
            box(x+sign*.837,.441,9.528,.089,.223,.746,STONE)
        arch(x,.15,10.13,.55,.083,FRAME,True)
        box(x,.18,9.56,.05,.089,1.14,FRAME)
        box(x,.18,10.11,1.14,.08,.05,FRAME)
    for x in [-30,-18,-12,12,18,30]:
        box(x,4.8,11.8,.94,.76,2.05,"b9694f",4)
        box(x,4.8,13.69,1.037,.875,.088,"a95b45")
        box(x,4.8,13.84,1.11,.94,.144,STONE)
        for y in [4.367,5.233]:
            box(x,y,12.413,1.10,.067,.18,"596367")
        for u in [-.233,.233]:
            spindle(x+u,4.8,[(.145,13.96),(.136,14.37),(.175,14.39),(.175,14.48),(.112,14.48),(.112,14.406)],"a95b45",24)
            spindle(x+u,4.8,[(.112,14.406),(0.,14.406)],"583a32",24)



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


def planters(hall):
    # Face pairs of benches towards the trains. Leave the central aisle
    # and platform edge routes clear. Match the actual crossfall per base.
    rng=np.random.default_rng(916)
    for line,x,y in [(9,-29.75,14.75),(9,18.65,15.52),(10,-19.21,25.4),
                     (10,-19.21,28.),(10,-4.90,25.4),(10,-4.90,28.),
                     (10,12.30,25.4),(10,12.30,28.),(11,-29.73,43.1),(11,5.63,43.1)]:
        z=hall.floor(line,x,y)
        for i in range(32):
            a=i*pi/16
            b=(i+1)*pi/16
            def edge(t,r,h):return x+cos(t)*r,y+sin(t)*r,z+h
            quad(edge(a,.266,-.009),edge(b,.266,-.009),edge(b,.355,.573),edge(a,.355,.573),
                 rng.choice(['976044','a67051','aa7450','936345']),8)
            quad(edge(a,.355,.573),edge(b,.355,.573),edge(b,.311,.573),edge(a,.311,.573),'c49162')
            tri(edge(a,.317,.562),edge(b,.317,.562),(x,y,z+.562),'533729')
        for r,h in [(.282,.072),(.342,.45),(.357,.536)]:
            spindle(x,y,[(r+.005,z+h),(r+.011,z+h+.032),(r-.003,z+h+.036)],'49605a',32)
        flowers(x,y,z,rng)


def flowers(x,y,z,rng,border=False):
    def edge(t,r,h):
        return x+cos(t)*r,y+sin(t)*r,z+h
    outer=9 if border else 24
    # Arch the leaves over the rim, with a shallow fold following
    # the midrib. Stagger the outer trailing leaves and upright shoots.
    for i in range(16 if border else 52):
        t=i*2.4+rng.uniform(-.12,.12)
        r=rng.uniform(.33,.455) if i<outer else rng.uniform(.15,.34)
        lift=rng.uniform(.18,.26)
        drop=r*.85+rng.uniform(-.045,.02)
        bend=rng.uniform(-.14,.14)
        width=rng.uniform(.044,.069)
        color=rng.choice(['49754a','5f8c4e','729952','789653'] if i<outer
                         else ['8aa757','95aa5c','749947','70954f'])
        def blade(s,side):
            a=t+bend*s
            d=.07+(r-.07)*s
            k=width*side*sin(pi*s)**.64
            h=.557+lift*(2*s-s*s)+.108*s-drop*s**3-.34*abs(k)
            return x+d*cos(a)-k*sin(a),y+d*sin(a)+k*cos(a),z+h
        for j in range(5):
            a,b=j*.2,(j+1)*.2
            for side in [-1,1]:
                quad(blade(a,0),blade(a,side),blade(b,side),blade(b,0),color)
    # Outward-facing blooms stand above the foliage. Use a local
    # petal plane so the flower centres stay visible from a bench.
    for i in range(4 if border else 20):
        t=i*2.4+rng.uniform(-.27,.27)
        r=rng.uniform(.17,.32) if i<(2 if border else 13) else rng.uniform(.045,.18)
        h=1.052-r*.35+rng.uniform(-.036,.038)
        centre=np.array(edge(t,r,h))
        beam(edge(t,r*.6,.556),centre,.0055,'658147',4)
        c=rng.choice(['ffcea1','fff5dc','ed8777','f3ad98'] if x<0
                     else ['efe3ff','caa6e4','fff0ba'])
        radius=rng.uniform(.043,.065)
        tilt=.33+r*2.4
        n=np.array([cos(t)*sin(tilt),sin(t)*sin(tilt),cos(tilt)])
        u=np.array([-sin(t),cos(t),0.])
        v=np.cross(n,u)
        for j in range(5):
            a=j*2*pi/5+t
            def petal(angle,length):
                return centre+radius*((u*cos(angle)+v*sin(angle))*length+n*length**2*.32)
            ring=[petal(a+offset,length) for offset,length in
                  [(-.6,.61),(-.31,.94),(0.,1.),(.31,.94),(.6,.61)]]
            for l,k in zip(ring,ring[1:]):
                tri(centre,l,k,c,13)
        beam(centre-.002*n,centre+.014*n,.015,'edaa3c',7)
        for j in range(7):
            a=j*2*pi/7
            b=(j+1)*2*pi/7
            tri(centre+n*.019,centre+.014*n+.015*(u*cos(a)+v*sin(a)),
                centre+.014*n+.015*(u*cos(b)+v*sin(b)),'ffcc58')


def seating(hall):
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
    first_bench=len(world)-24*504
    assert first_bench>0
    axes=np.array([[.9394,0,-.3429],[-.3429,0,-.9394],[0,1,0]])
    pos=(world-[9881.99,88.3,9859.27])@np.linalg.inv(axes)
    rows=[]
    for start in range(first_bench,len(world),504):
        row=pos[start:start+504]
        assert np.allclose(colors[start+324,:3],np.array([173,110,70])/255)
        x,y,z=(row.min(0)+row.max(0))*.5
        base=row[:,2].min()+.075
        side=np.sign(row[-72:,1].mean()-y)
        rows.append((x,y,base,side))
    # Move 40 cm away from the west aisle for continuous walking clearance.
    rows.extend([(x,-6.4,0.,1.) for x in (-12.,12.)])
    # A two-sided waiting seat between the last canopy bay and the bridge.
    # Keep its feet and both backs out of the island's 26.7 m walking line.
    for side in (-1,1):
        y=28.25-.377*side
        rows.append((27.20,y,hall.floor(10,27.20,y),side))
    for x,y,base,side in rows:
        for i in range(4):
            box(x,y+side*(.13*i-.199),base+.41,2.4,.116,.054,["cc945f","b57f54","d39b66","c48c56"][i],8)
        for i in range(2):
            box(x,y+side*(.202+i*.051),base+.55+i*.179,2.4,.063,.155,["c58953","da9c63"][i],8)
        for xx in (x-.975,x+.975):
            def p(d,h):return xx,y+side*d,base+h
            for sign in (-1,1):
                box(xx,y+side*sign*.249,base-.026,.143,.192,.052,IRON)
                beam(p(sign*.23,.009),p(sign*.15,.394),.033,IRON)
                for k in range(5):
                    def web(i):
                        a=i*pi/10
                        return p(sign*(.022+.15*cos(a)),.22+.163*sin(a))
                    beam(web(k),web(k+1),.022,IRON)
            beam(p(-.245,.39),p(.271,.39),.033,IRON)
            beam(p(.265,.39),p(.334,.866),.026,IRON)
            # Cast feet splay out to the base plates. The ironwork sits
            # behind the back slats, with only the bolt heads showing.
            for sign in [-1,1]:
                for j in range(6):
                    def bracket(i):
                        t=i*pi/12
                        return p(sign*(.281-.085*cos(t)),.101-.097*sin(t))
                    beam(bracket(j),bracket(j+1),.019,IRON)
            for h,d in [(.625,.202),(.804,.253)]:
                beam(p(d-.053,h),p(.307 if h<.7 else .326,h),.016,BRASS)
                beam(p(d-.058,h),p(d-.049,h),.024,'735538')
            for i in range(4):
                spindle(xx,y+side*(.13*i-.199),[(.016,base+.462),(.012,base+.47),(0.,base+.471)],'886345',8)
            beam(p(-.212,.452),p(-.212,.597),.023,IRON)
            for j in range(5):
                def curve(i):
                    a=pi*i/10
                    return p(-.112-.10*cos(a),.597+.10*sin(a))
                beam(curve(j),curve(j+1),.022,IRON)
            beam(p(-.112,.697),p(.314,.697),.022,IRON)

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


BAY_EAST = -9.94
BAY_Z = 2.31
BAY_GRADE = .0198
RUNOUT = -15.63


def bay_level(x):
    return BAY_Z-BAY_GRADE*(x-BAY_EAST)


def parking():
    """Six bays on a common plane, with one shared runout to the pavement."""
    west,east=-38.,BAY_EAST
    h=bay_level
    # Use the actual top edge of the footpath. The kerb mesh also has
    # vertices 32 cm below it, which must not become ramp destinations.
    with Path('game/town/oldcity/streets00.bin').open('rb') as file:
        file.seek(11504344)
        size,length=struct.unpack('<II',file.read(8))
        raw=zlib.decompress(file.read(length))
        assert len(raw)==size
    basis=np.array([[.9394,0,-.3429],[-.3429,0,-.9394],[0,1,0]])
    p=(np.frombuffer(raw,'<f4').reshape(-1,3)-[9881.99,88.3,9859.27])@np.linalg.inv(basis)
    edge=np.unique(p[(p[:,0]>-40)&(p[:,0]<-8)&(p[:,1]>-20.5+.077*p[:,0])&(p[:,1]<-16.5)],axis=0)
    assert len(edge)>24 and np.all(np.diff(edge[:,1])>0)
    xs=[west,*edge[(edge[:,0]>west)&(edge[:,0]<east),0],east]
    def pt(x,t):
        y,z=[np.interp(x,edge[:,0],edge[:,i]) for i in (1,2)]
        # Ease the grade change at each driveway lip.
        return x,RUNOUT+(y-RUNOUT)*t,h(x)+(z-h(x))*t*(.94+.18*t-.12*t*t)
    for l,r in zip(xs,xs[1:]):
        quad(pt(l,0),pt(r,0),(r,-8.78,h(r)),(l,-8.78,h(l)),'b7ab96',14)
        for i in range(10):
            a,b=i*.1,(i+1)*.1
            quad(pt(l,b),pt(r,b),pt(r,a),pt(l,a),'b7ab96',14)
    # Return the western edge into the rising verge.
    for i in range(10):
        a,b=pt(west,i*.1),pt(west,(i+1)*.1)
        quad(a,b,(*b[:2],-.4),(*a[:2],-.4),'baa987',1)
    # Connect the masonry and iron continuously round both right angles.
    a,b,c=(west,-8.78,h(west)),(east,-8.78,h(east)),(east,-12.55,h(east))
    for i,j in [(a,b),(b,c)]:
        quad((*i[:2],-.48),(*j[:2],-.48),j,i,'d1c1a6',1)
    rail(a,b)
    rail(b,c,skip_start=True)
    # Return to the lower landing with a cheek wall. Continue the
    # retaining face to where the two surfaces meet the same sidewalk.
    low=(east,-12.55,1.67)
    rail(low,(-3.1,-12.55,1.44),skip_start=True)
    rail(c,pt(east,0),skip_start=True)
    quad(low,(east,RUNOUT,1.67),pt(east,0),c,'c4b496',1)
    _,ey,ez=pt(east,1)
    def verge(y):
        return east,y,1.67+(ez-1.67)*max(0.,(y+16.5)/(ey+16.5))
    for k in range(10):
        start,end=pt(east,k*.1),pt(east,(k+1)*.1)
        quad(verge(start[1]),verge(end[1]),end,start,'c4b496',1)
    # Short, chamfered wheel stops inside the bays, clear of parked tyres.
    for i in range(6):
        x=-35.02+i*4.5
        for u in (x-1.06,x+1.06):
            profile=[(-.11,-.012),(-.11,.042),(-.052,.112),(.052,.112),(.11,.042),(.11,-.012)]
            for dx in (-.343,.343):
                pts=[(u+dx,-9.76+y,h(u+dx)+z) for y,z in profile]
                for j in range(1,5):tri(pts[0],pts[j],pts[j+1],'afa494')
            for j in range(5):
                y,z=profile[j]
                v,w=profile[j+1]
                quad((u-.343,-9.76+y,h(u-.343)+z),(u+.343,-9.76+y,h(u+.343)+z),
                     (u+.343,-9.76+v,h(u+.343)+w),(u-.343,-9.76+v,h(u-.343)+w),'d7cbb4')


def rail(a,b,height=.95,skip_start=False):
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
    for j in range(int(skip_start),8*bays+1):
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
    parking()
    # Street approach is 1.44 m above the station, outside the level
    # apron. Nine risers and a separate 20 m continuous rolling route.
    slab(-9.94,-3.,-16.50,-12.55,1.67,1.44)
    wall((-9.94,-12.55),(-3.,-12.55),1.67,1.44)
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
    # The west return used to climb 2.65 m in 2.36 m horizontally.
    # Turn the flight along the wall. Leave flat landings at each end.
    high=bay_level(-38.)
    left=-40.36
    slab(left,-38.,-3.94,-2.5)
    slab(-38.,-36.45,-3.49,-2.5)
    wall((-38.,-2.5),(-36.45,-2.5),high,high)
    box(-37.22,-2.50,high,1.56,.24,.102,STONE)
    slab(left,-38.,-10.48,-8.74,high)
    for i in range(16):
        y=-3.94-.30*i
        level=high*(i+1)/16
        slab(left,-38.,y-.30,y,level)
        wall((-38.,y),(-38.,y-.30),level,level)
        panel(-39.18,y,level-high/16,2.36,high/16,'baa991',1)
        box(-39.18,y-.021,level-.04,2.351,.038,.034,LIP)
    wall((-38.,-8.74),(-38.,-8.78),high,high)
    for x in (-40.274,-38.094):
        rail((x,-3.96,.074),(x,-8.74,high))
    rail((-40.274,-8.74,high),(-40.274,-10.39,high),skip_start=True)
    rail((-40.274,-10.39,high),(-38.08,-10.39,high),skip_start=True)
    wall((left,-10.48),(-38.,-10.48),high,high)
    # Wing wall along the adjacent yard.
    wall((left,-10.48),(left,-2.50),high,high)
    box(left,-6.49,high,.24,8.11,.102,STONE)
    wall((left,-2.50),(-38.,-2.50),high,high)
    box(-39.18,-2.50,high,2.36,.24,.102,STONE)
    # West boundary. Close the exposed soil strip with a raised planter
    # on the parking side, clear of the approach to the first bay.
    bed=-39.05
    for a,b in [(-10.48,-16.5),(-16.5,-21.9)]:
        z=high if a>-16 else high+.07
        for x in (left,-38.02):
            box(x,(a+b)*.5,-.35,.17,a-b,z+.89,'c1ae91',1)
            box(x,(a+b)*.5,z+.54,.21,a-b,.091,LIP)
        box(bed,(a+b)*.5,z+.40,2.31,a-b,.08,'65513a')
        rng=np.random.default_rng(913+int(-a))
        # Stagger mixed perennials clear of both stone copings.
        for row in range(9):
            for column in range(3):
                x=bed+(column-1)*.62+rng.uniform(-.065,.065)
                y=b+(row+.5)*(a-b)/9+rng.uniform(-.08,.08)
                flowers(x,y,z-.087,rng,True)
    # House 16609 sits above a cut in the station verge. Follow its
    # actual angled sill and turn the plinth under both end walls.
    sill=[(-54.682,-11.681),(-43.717,-9.956),(-41.977,-21.020),(-52.942,-22.745)]
    for a,b in zip(sill,sill[1:]+sill[:1]):
        quad((*a,-.42),(*b,-.42),(*b,3.071),(*a,3.071),'bfae99',1)
    box(-39.18,-21.9,-.35,2.50,.19,high+.96,'c1ae91',1)
    box(-39.18,-21.9,high+.61,2.50,.22,.082,LIP)
    # Regrade the east junction once. The apron and the outgoing path
    # previously occupied the same strip, with a 58 cm difference in height.
    # Rows run from the plaza to the actual outer verge of the old footpath.
    rows=[
        (-14.891,.210,42.964,-15.034,.276),
        (-14.45,.200,43.166,-14.671,.208),
        (-14.04,.186,43.094,-14.165,.157),
        (-13.58,.142,42.699,-13.584,.109),
        (-13.05,.112,42.490,-13.050,.090),
        (-12.34,.085,42.410,-12.340,.050),
        (-11.8,.067,42.490,-11.8,.050),
        (-10.57,.047,42.790,-10.57,.050),
        (-9.35,.024,43.100,-9.35,.010),
        (-8.13,0,43.400,-8.13,-.043),
        (-6.63,-.149,43.60,-6.63,-.194),
        (-5.128,-.328,43.795,-5.128,-.375),
        (-3.75,-.497,44.043,-3.75,-.527),
        (-3.035,-.583,44.273,-2.843,-.577)]
    def section(i):
        y,h,x,v,z=rows[i]
        a=(38.,y,0)
        b=(40.642 if i==len(rows)-1 else 40.445 if i==0 else 40.45,y,h)
        c=(42.454,-2.871,-.671) if i==len(rows)-1 else ((40.45+x)*.5,(y+v)*.5,(h+z)*.5)
        return a,b,c,(x,v,z)
    for i in range(1,len(rows)):
        a,b,c,d=section(i-1)
        e,f,g,h=section(i)
        # Conform to the actual surveyed stones at the road edge. The
        # border bends in plan and elevation, so a single quad leaves gaps.
        if i==1:
            seam=[b,(40.884,-14.913,.249),(41.101,-14.929,.268),(41.999,-14.980,.319),
                  (42.896,-15.030,.279),d]
            for l,r in zip(seam,seam[1:]):tri(l,r,g,'ded2b9',9)
            tri(b,g,f,'ded2b9',9)
            tri(d,h,g,'ded2b9',9)
        for v,w,x,y in ([(a,b,f,e)] if i==1 else [(a,b,f,e),(b,c,g,f),(c,d,h,g)]):
            quad(v,w,x,y,'ded2b9',9)
        quad(d,h,(*h[:2],-1.4),(*d[:2],-1.4),'c4b496',1)
    # Preserve the two original street interfaces, including their bends.
    a,b,c,d=section(0)
    quad((38.,-16.5,0.),(40.445,-16.50,.22),b,a,'ded2b9',9)
    a,b,c,d=section(len(rows)-1)
    # Short taper from the ramp into the unsplit path beyond the station.
    tri(a,b,(38.,-2.5,0.),'ded2b9',9)
    wall((38.,-2.5),(40.642,-3.035),0.,-.583)
    wall((28.,-16.5),(38.,-16.5),0,0)
    wall((38.,-16.5),(40.445,-16.5),0,.22)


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
    top=[face for face,col in zip(FACES[start:],COLORS[start:]) if col[-1] in (9,10,14)]
    pts=np.array(top)@basis+[9881.99,88.3,9859.27]
    # Two level heel plates and one level threshold.
    for x in (8.18,9.856):
        box(x,-3.08,0,1.23,.912,.06,"dfcfb3")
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
    # Fill the trench left between the cut for the stairs and the west
    # neighbour. Blend the last few metres up to the street-side hedge.
    for x in range(9841,9854):
        for z in range(9878,9897):
            u,v,_=(np.array([x,88.3,z])-[9881.99,88.3,9859.27])@basis.T
            if -45.<u< -40.22 and -21.62<v< -9.48:
                caps[x,z]=88.30+3.024+.082*max(0.,-v-16.)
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


def station_walls(scheme):
    # Use the same openings as the room and door banks. The train shed
    # originally suppressed most of the rear shell, exposing interior paint.
    windows = [(w['在'], w['中'], w['底'] + floor['地板高'], w['宽'], w['高'])
               for floor in scheme['里面'][:3] for w in floor['窗']
               if w['面'] == 'N' or (w['面'] == 'S' and floor['地板高']==0 and abs(w['中'])>6.6)]
    doors = [w for w in scheme['里面'][0]['门'] if w.get('大门')]
    assert len(windows)==70
    for side in (1,-1):
        for left,right,front,back in [(-36.45,-23.45,-3.5,12.5),(-23.45,-6.4,0,11),
                                      (6.6,23.6,0,11),(23.6,36.6,-3.5,12.5)]:
            depth = back if side==1 else front
            wall = depth+side*.041
            height = 9.18 if side==1 else 3.11
            holes = []
            for at,x,z,w,h in windows:
                if not left<x<right or abs(depth-at)>.06:continue
                holes.append((x-w/2,z,x+w/2,z+h))
                # The frames are proud of the old reveals. Return the sill
                # under the glass and keep the walking slot clear below 90 cm.
                for sign in (-1,1):
                    box(x+sign*(w/2+.044),wall+side*.047,z-.02,.086,.103,h+.06,FRAME)
                box(x,wall+side*.061,z+h+.034,w+.228,.134,.10,LIP)
                box(x,wall+side*.076,z-.089,w+.278,.205,.091,LIP)
                box(x,wall+side*.054,z-.135,w+.14,.109,.042,"b49f84")
            for door in doors:
                x,w,h=door['中'],door['宽'],door['高']
                if not left<x<right or abs(door['在']-depth)>.01:continue
                holes.append((x-w/2,0,x+w/2,h))
                if side<0:continue
                for s in (-1,1):
                    box(x+s*(w/2+.077),wall-.014,0,.146,.044,h,"ead7b5")
                box(x,wall+.077,h+.056,w+.45,.181,.107,LIP)
                box(x,wall+.053,h+.169,w+.27,.12,.11,STONE)
            # Horizontal courses terminate at the jambs, including the
            # four doors along the narrow platform-side passage.
            edges=sorted({0.,3.12 if side>0 else 3.11,height}|{z for a,b,c,d in holes for z in (b,d)})
            for lo,hi in zip(edges,edges[1:]):
                spans=sorted((a,c) for a,b,c,d in holes if b<hi and d>lo)
                cursor=left
                for a,c in spans+[(right,right)]:
                    assert cursor<=a
                    if a>cursor:
                        stone=lo<3.12
                        panel((a+cursor)/2,wall,lo,a-cursor,hi-lo,"eddfbf" if stone else "b9674d",1 if stone else 4)
                    cursor=c
            if side>0:
                for z in (3.1,6.12,9.02):
                    box((left+right)/2,wall+.068,z,right-left,.175,.113,LIP)
                for u in (left,right):
                    for k in range(7,20):
                        w=.36+.15*(k%2)
                        box(u+(w/2 if u==left else -w/2),wall+.031,.45*k,w,.073,.435,'efdfc1',13)
    # The short returns facing the recessed rear passage have no windows.
    for x,s in [(-23.45,1),(23.6,-1)]:
        for z,h,col,kind in [(0,3.12,'eddfbf',1),(3.12,6.06,'b9674d',4)]:
            box(x+s*.064,11.78,z,.068,1.53,h,col,kind)
        for z in (3.1,6.12,9.02):
            box(x+s*.1,11.82,z,.158,1.57,.113,LIP)
        for j in range(7,20):
            width=.36+.15*(j%2)
            box(x+s*.113,12.55-width/2,.45*j,.069,width,.435,'efdfc1',13)
    # The refreshment room has two separate surveyed openings. Give the
    # pair one shop surround without cutting through the intervening pier.
    for x in (15.78,18.73):
        for s in (-1,1):
            box(x+s*.59,-.169,.81,.074,.086,1.87,IRON)
        box(x,-.172,2.61,1.25,.081,.112,IRON)
        box(x,-.171,2.25,1.17,.068,.056,IRON)
        box(x,-.18,.585,1.24,.14,.237,IRON)
        for dx in (-.31,.31):box(x+dx,-.26,.63,.522,.025,.139,'53766d')
    for x in (14.93,19.58):
        box(x,-.12,.02,.15,.23,2.8,IRON)
        beam((x,-.24,2.43),(x,-.86,2.74),.032,IRON)
    box(17.255,-.52,2.78,5.01,.937,.081,'70948a')
    for j in range(26):
        box(14.855+j*.192,-.99,2.697,.188,.045,.12,FRAME if j%2 else IRON)
    # Platform arch. Close the two triangular remnants at the crown
    # with the surveyed 2 m radius, not a square surround.
    for x in (-4.15,4.35):
        panel(x,11.58,0,4.5,9.04,'eddfbf',1)
    panel(.1,11.58,3.48,4.,5.56,'eddfbf',1)
    for j in range(48):
        def pt(i):return .1+2*cos(i*pi/48),11.58,1.4+2*sin(i*pi/48)
        p,q=pt(j),pt(j+1)
        quad(p,q,(q[0],11.58,3.48),(p[0],11.58,3.48),'eddfbf',1)
    arch(.1,11.706,1.4,2,.242,LIP,depth=-.17,blocks=23)
    for x in (-2.018,2.218):
        box(x,11.618,0,.235,.165,1.4,LIP)
        box(x,11.635,1.32,.341,.201,.14,STONE)
    for x in (-4.19,.1,4.39):
        z=4.79
        panel(x,11.6,z,2.06,2.26,GLASS,3)
        for j in range(32):
            def rim(i):return x+1.03*cos(i*pi/32),11.6,7.05+1.03*sin(i*pi/32)
            tri((x,11.6,7.05),rim(j),rim(j+1),GLASS,3)
        arch(x,11.76,7.05,1.03,.17,LIP,depth=-.17,blocks=15)
        for dx in (-1.07,1.07):box(x+dx,11.68,z,.128,.155,2.26,LIP)
        box(x,11.639,z,.057,.059,3.29,IRON)
        for h in (5.78,7.05):box(x,11.633,h,2.065,.048,.068,IRON)
        box(x,11.69,z-.14,2.57,.25,.139,LIP)
    box(.1,11.695,8.8,13.,.28,.174,STONE)
    box(.1,11.74,3.69,4.91,.146,.847,IRON)
    box(.1,11.824,3.743,4.76,.029,.731,'ffedca')
    for x in (-5.99,6.19):
        for k in range(20):box(x,11.62,.45*k,.53+.156*(k%2),.127,.433,'efe2ce',13)


def interchange(hall):
    # Pairs of crossed iron flats follow the existing baluster spacing.
    # Leave each flight and its top landing open on the west side.
    h = hall.floor(9,35.95,16.4)+4.5
    for u,spans in [(45.55,[(13.5,15.5),(17.3,25.8),(27.6,42.6),(44.4,48.7)]),
                    (49.75,[(13.5,48.7)])]:
        for start,end in spans:
            edges=np.linspace(start+.02,end-.02,int(np.ceil((end-start)/1.85))+1)
            for a,b in zip(edges,edges[1:]):
                for i,j in ((a,b),(b,a)):
                    beam((u-.055,i,h+.115),(u-.055,j,h+1.045),.032,IRON,6)
                for t in (.25,.5,.75):
                    box(u,(b-a)*t+a,h+.027,.029,.031,.659,IRON)
        for v in (16.4,26.7,43.5):
            for s in (-1,1):
                x=u+.2 if u<47 else u-.2
                for j in range(9):
                    def p(k):
                        t=k*pi/18
                        return (x,v+s*(1.29-1.29*cos(t)),h-1.68+1.29*sin(t))
                    beam(p(j),p(j+1),.038,IRON)
    # Light fascia and scallops along the bridge roof, clear of stair covers.
    for i in range(198):
        v=13.29+i*.18
        if any(abs(v-c)<1.14 for c in (16.4,26.7,43.5)):continue
        box(45.12,v,7.31,.095,.169,.21,'efdfbe')
        tri((45.07,v-.084,7.32),(45.07,v+.084,7.32),(45.07,v,7.231),LIP)
    for x in (45.11,50.18):
        box(x,31.10,7.51,.133,35.82,.096,'829f88')
    # Tie the lower chords to the ribs of the 38 m glass vault.
    # Shared radius, bay divisions and 620 mm chord depth from rail_halls.
    radius=(19**2+9**2)/18
    half=np.arcsin(19/radius)
    for x in np.linspace(-48.35,24.45,13):
        for a in np.linspace(-half,half,33)[1:-1]:
            y=29.05+radius*sin(a)
            top=18.2+radius*(cos(a)-1)
            beam((x,y,top-.62),(x,y,top),.029,IRON,5)
    # A continuous pale valance on the two open ends of the train shed.
    for x in (-48.35,24.45):
        box(x,29.05,8.981,.149,38.,.103,'789a89')
        for i in range(200):
            y=10.145+i*.19
            box(x,y,8.803,.047,.181,.184,LIP)
            for j in range(6):
                def edge(k):
                    return x,y+.09*cos(k*pi/6),8.803-.094*sin(k*pi/6)
                tri((x,y,8.803),edge(j),edge(j+1),LIP)
    # Transoms at the ends stop exactly at the arc, with a raised,
    # ventilated ridge over the centre. No change to the train clearance.
    for x in (-48.35,24.45):
        for z in (11.42,13.72,15.96):
            radius_y=(radius**2-(z-18.2+radius)**2)**.5
            box(x,29.05,z,.078,2*radius_y,.063,"749183")
    for y in (28.38,29.72):
        box(-11.95,y,18.199,72.8,.07,.061,IRON)
        box(-11.95,y,18.537,72.8,.094,.055,"8aa194")
    for j,x in enumerate(np.linspace(-48.35,24.45,49)):
        for y in (28.38,29.72):
            box(x,y,18.205,.049,.052,.34,IRON)
            x2=x+72.8/48.
            if j%2==0:
                if j<48:beam((x,y,18.24),(x2,y,18.547),.018,IRON,5)
                if j:beam((x,y,18.24),(x-72.8/48.,y,18.547),.018,IRON,5)
    for y in (28.21,29.89):
        quad((-48.35,y,18.514),(24.45,y,18.514),(24.45,29.05,18.749),(-48.35,29.05,18.749),"89a89a")
    # Double-faced platform clock, 10:10 like the facade.
    x,y=-8.96,25.38
    z=hall.floor(10,x,y)+.83
    spindle(x,y,[(.21,z-.85),(.21,z-.69),(.159,z-.61),(.11,z-.40),(.064,z-.31),
                 (.064,z+3.91),(.139,z+4.02),(.032,z+4.22),(0,z+4.23)],IRON,16)
    beam((x,y,z+3.88),(x,y+1.96,z+3.88),.055,IRON)
    beam((x,y,z+3.21),(x,y+.76,z+3.88),.042,IRON)
    beam((x,y+1.63,z+3.88),(x,y+1.63,z+3.56),.055,BRASS)
    y+=1.63
    z+=3.06
    def dial(angle,r,offset):
        return (x+offset,y+r*cos(angle),z+r*sin(angle))
    for j in range(48):
        a,b=j*pi/24,(j+1)*pi/24
        quad(dial(a,.54,-.111),dial(b,.54,-.111),dial(b,.54,.111),dial(a,.54,.111),IRON)
        for s in (-1,1):
            tri((x+s*.097,y,z),dial(a,.49,s*.097),dial(b,.49,s*.097),'fff0c9',13)
            quad(dial(a,.486,s*.097),dial(b,.486,s*.097),dial(b,.54,s*.111),dial(a,.54,s*.111),IRON)
            if j%4==0:beam(dial(a,.394,s*.102),dial(a,.464,s*.102),.015,'354d44')
    for s in (-1,1):
        for a,r in [(5*pi/6,.267),(pi/6,.387)]:
            beam((x+s*.119,y,z),dial(a if s>0 else pi-a,r,s*.119),.021,'304139')
    for i in range(9):
        def loop(j):
            a=j*pi/18
            return (x,25.38+.91-.91*cos(a),z+2.94+.91*sin(a))
        beam(loop(i),loop(i+1),.026,IRON)
    for x in (-15.4,-12.2):
        floor=hall.floor(10,x,25.29)
        spindle(x,25.29,[(.128,floor-.01),(.128,floor+.177),(.057,floor+.23),(.045,4.21)],IRON,12)
    box(-13.8,25.29,3.034,3.32,.118,1.068,IRON)
    for side in (-1,1):box(-13.8,25.29+side*.062,3.106,3.17,.026,.928,'fff3da',13)
    # Header, rails and glazed returns on the plain service enclosure.
    for s in (-1,1):
        u=-8.92+s*1.16
        box(u,13.452,.71,.048,2.36,3.176,IRON)
        for dv in (-.833,.833):box(u+s*.044,13.45+dv,1.28,.072,.079,2.23,FRAME)
        for level in (1.218,2.988,3.49):box(u+s*.042,13.45,level,.077,1.74,.069,FRAME)
        quad((u+s*.033,12.62,1.255),(u+s*.033,14.28,1.255),
             (u+s*.033,14.28,3.52),(u+s*.033,12.62,3.52),GLASS,3)
        box(u-s*.123,14.604,.837,.273,.095,2.939,IRON)
    box(-8.92,13.45,3.793,2.508,2.51,.087,IRON)
    box(-8.92,14.637,3.214,1.915,.105,.49,IRON)
    box(-8.92,14.702,3.272,1.79,.052,.362,'f6e6ca')


def write(suffix=''):
    v=np.array(FACES)
    c=np.array(COLORS)
    n=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0])
    keep=np.linalg.norm(n,axis=1)>1e-7
    v,c,n=v[keep],c[keep],n[keep]
    n/=np.linalg.norm(n,axis=1)[:,None]
    basis=np.array([[.9394,0,-.3429],[-.3429,0,-.9394],[0,1,0]])
    normals=np.repeat(n[:,None,:],3,axis=1)
    dome=c[:,3]==6
    if dome.any():
        gradient=(v[dome]-[.1,4.,12.66])/np.square([6.5,7.5,5.])
        normals[dome]=gradient/np.linalg.norm(gradient,axis=2,keepdims=True)
    with Path('game/terrain/places/terminal91'+suffix+'.bin').open('wb') as f:
        for block in (v@basis+[9881.99,88.3,9859.27],normals@basis,c.repeat(3,axis=0)/255):
            raw=block.astype('<f4').tobytes()
            blob=zlib.compress(raw,9)
            f.write(struct.pack('<II',len(raw),len(blob))+blob)
    print(len(v),'triangles')


def verify_bays():
    # Measure the steepest direction on the actual float32 triangles.
    # A longitudinal-only measurement misses crossfall on the runout.
    with Path('game/terrain/places/terminal91.bin').open('rb') as file:
        def block():
            count,length=struct.unpack('<II',file.read(8))
            raw=zlib.decompress(file.read(length))
            assert len(raw)==count
            return np.frombuffer(raw,'<f4')
        points=block().reshape(-1,3,3)
        block()  # normals
        paint=block().reshape(-1,3,4)
    surface=points[np.rint(paint[:,0,3]*255)==14]
    distance=(surface-[9881.99,88.3,9859.27])@np.array([-.3429,0.,-.9394])
    stalls=distance.min(axis=1)>RUNOUT-.005
    edges=surface[:,1:]-surface[:,:1]
    normal=np.cross(edges[:,0],edges[:,1])
    grade=np.linalg.norm(normal[:,[0,2]],axis=1)/np.abs(normal[:,1])
    assert np.isfinite(grade).all()
    assert grade[stalls].max()<=.02 and grade[~stalls].max()<=.10
    print("Parking: %d faces, bays %.4f%%, runout %.4f%%" %
          (len(grade),100*grade[stalls].max(),100*grade[~stalls].max()))


if __name__=='__main__':
    porch()
    entrance()
    roof()
    subgrade()
    sash()
    returns()
    vaulted_hall()
    from rail_halls import read
    scheme = next(h for h in read('旧城区/房子设计/大房子/大房子.json') if h['编号']==91)
    station_walls(scheme)
    from rail_halls import Hall
    hall=Hall(0,read('共用/火车加宽/月台边.json')['月台边'])
    seating(hall)
    interchange(hall)
    planters(hall)
    write()
    verify_bays()
    from rail_halls import restore_room
    Path('game/terrain/places/halls_91.bin').write_bytes(restore_room())
    for sign,label in [(-1,'_left'),(1,'_right')]:
        FACES.clear()
        COLORS.clear()
        leaf(sign)
        write(label)
