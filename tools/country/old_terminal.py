"""Finish #91 in its existing door frame. Metres right, inward, up.
Run python tools/country/old_terminal.py from the checkout root.
"""
from math import pi, sin, cos
from pathlib import Path
import struct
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


def spindle(x,y,profile,col,steps=30):
    for (r,h),(s,k) in zip(profile,profile[1:]):
        for i in range(steps):
            a,b=2*pi*i/steps,2*pi*(i+1)/steps
            def p(t,r,z):return (x+r*cos(t),y+r*sin(t),z)
            quad(p(a,r,h),p(b,r,h),p(b,s,k),p(a,s,k),col)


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
            box(x,-3.765,k*.45,.51+(k%2)*.19,.13,.432,STONE)
        box(x,-3.68,10.1,.42,.52,1.71,STONE)
        spindle(x,-3.68,[(.28,11.81),(.16,11.92),(.23,12.09),(0,12.44)],LIP,8)
    for i in range(39):
        box(-6.17+i*.33,-3.785,9.62,.17,.25,.25,STONE)
    for z,d,h,c in [(9.88,.57,.14,LIP),(10.02,.32,.21,STONE),(11.36,.45,.17,LIP)]:
        if z>11:
            for sign in [-1,1]:box(.1+sign*3.93,-3.74,z,5.28,d,h,c)
        else:box(.1,-3.74,z,13.32,d,h,c)
    box(.1,-3.75,10.23,12.28,.14,1.13,STONE,1)
    # Existing clock and hands move together in rail_halls.gd.
    arch(.1,-3.961,11.23,1.045,.077,IRON,True,.22)
    arch(.1,-3.943,11.23,1.122,.21,STONE,True,.21)
    arch(.1,-3.972,11.23,1.326,.054,LIP,True,.24)
    # The map noticeboard occupies the left bay. Set the columns inside its line.
    for x in (-2.1,2.3):
        spindle(x,-5.95,[(.178,0),(.178,.24),(.126,.36),(.082,.45),(.072,3.25),(.16,3.49)],IRON,16)
        for sign in (-1,1):
            for i in range(9):
                def pt(j,t):
                    a=j*pi/18
                    return x+sign*(.62-.62*cos(a)),-5.97,2.88+.62*sin(a)+t
                quad(pt(i,0),pt(i+1,0),pt(i+1,.065),pt(i,.065),IRON)
    box(.1,-4.88,3.46,9.95,2.70,.15,IRON)
    box(.1,-4.88,3.608,9.84,2.64,.06,"829a89")
    for i in range(25):
        box(-4.81+i*.408,-4.93,3.661,.028,2.65,.039,IRON)
    for i in range(65):
        x=-4.77+i*.152
        box(x,-6.185,3.317,.139,.08,.15,LIP)
        tri((x-.069,-6.225,3.317),(x,-6.225,3.25),(x+.069,-6.225,3.317),LIP)
    box(.1,-6.14,3.66,4.94,.166,1.02,IRON)
    panel(.1,-6.232,3.726,4.80,.89,"fff1c5")


def roof():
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
    for i in range(10):
        t=pi*i/5
        box(.1+.79*cos(t),4.+.79*sin(t),16.51,.115,.115,1.04,FRAME)
    spindle(.1,4.,[(.12,18.40),(.195,18.56),(.075,18.74),(0.,19.19)],BRASS,16)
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
    for start in range(94680,len(world),504):
        row=pos[start:start+504]
        assert np.allclose(colors[start+324,:3],np.array([173,110,70])/255)
        x,y,z=(row.min(0)+row.max(0))*.5
        base=row[:,2].min()+.075
        side=np.sign(row[-72:,1].mean()-y)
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
    for x,y in [(-32.8,25.45),(-11.45,28.1),(8.7,25.45),(-21.9,43.12),(9.1,43.12)]:
        z=.901-.004*x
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
        return x,a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t+.004
    rng=np.random.default_rng(91)
    start=len(FACES)
    for left,right,path in [(-9.94,.42,False),(.42,3.72,True),(3.72,30.18,False)]:
        breaks=sorted({left,right,*[x for x in [*edge[:,0],*walk[:,0]] if left<x<right]})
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
    pts=np.concatenate([pts,np.array(top)@basis+[9881.99,88.3,9859.27]])
    # Solid threshold across the gap between the door leaves and apron.
    box(.065,-3.942,-.245,2.76,.56,.199,"cfbe9f")
    # Plinths support each case independently on the crossfall.
    for x,y,z in [(5.061,-4.42,.509),(6.736,-4.5,1.106)]:
        box(x,y,-.28,1.208,.879,z+.243,"a7967f",1)
        box(x,y,z-.056,1.23,.912,.058,"dfcfb3")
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
                keep |= path & (center[:,1]>-15.1)&(center[:,1]<-3)&(center[:,0]>39)&(center[:,0]<44)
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
    with Path('game/terrain/places/terminal91_ground.bin').open('wb') as file:
        for (x,z),y in sorted(caps.items()):
            file.write(struct.pack('<HHf',x,z,y))


def write():
    v=np.array(FACES)
    c=np.array(COLORS)
    n=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0])
    keep=np.linalg.norm(n,axis=1)>1e-7
    v,c,n=v[keep],c[keep],n[keep]
    n/=np.linalg.norm(n,axis=1)[:,None]
    basis=np.array([[.9394,0,-.3429],[-.3429,0,-.9394],[0,1,0]])
    with Path('game/terrain/places/terminal91.bin').open('wb') as f:
        for block in (v@basis+[9881.99,88.3,9859.27],(n@basis).repeat(3,axis=0),c.repeat(3,axis=0)/255):
            raw=block.astype('<f4').tobytes()
            blob=zlib.compress(raw,9)
            f.write(struct.pack('<II',len(raw),len(blob))+blob)
    print(len(v),'triangles')


if __name__=='__main__':
    porch()
    roof()
    subgrade()
    seating()
    sash()
    write()
