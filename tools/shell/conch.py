"""Survey-shaped conch dwellings, ferry hall and the free-standing campanile."""
from math import atan2, asin, cos, exp, hypot, log, pi, sin, sqrt, tau
from functools import lru_cache
from shapely.geometry import LineString,Polygon
from mesh import shade

def lerp(a,b,t):
    return tuple(x+t*(y-x) for x,y in zip(a,b))

def clamp(t):
    return max(0.,min(1.,t))

def smooth(t):
    t=clamp(t)
    return t*t*(3.-2*t)

def bell(m,dy):
    # An actual hollow bronze casting: shoulder, lip, return and clapper.
    x,y=0,dy-1.42
    m.b(x,y,5.38,3.85,.29,.31,'68422d')
    for side in (-1,1):
        m.rod((side*1.34,y,5.37),(side*1.97,y,4.73),.083,'86573d',n=5)
        m.b(side*.228,y,5.01,.096,.134,.609,'534031')
    m.rod((0,y,4.85),(0,y,3.19),.048,'403730',n=10)
    m.ball(0,y,3.13,.126,'845332',1,1.18,12)
    profile=[(.03,4.92),(.25,4.92),(.31,4.81),(.422,4.78),(.478,4.65),
             (.509,4.35),(.567,3.98),(.683,3.65),(.82,3.475),(.92,3.416),
             (.951,3.34),(.919,3.298),(.796,3.298),(.758,3.38),(.581,3.64),
             (.466,3.98),(.388,4.621),(.02,4.655)]
    for i,((r,z),(R,Z)) in enumerate(zip(profile,profile[1:])):
        def pt(j,r,z):return (r*sin(j*tau/36),y+r*cos(j*tau/36),z)
        for j in range(36):
            m.q(pt(j,r,z),pt(j+1,r,z),pt(j+1,R,Z),pt(j,R,Z),
                '79512a' if i>11 else 'e8ac5e' if i in (2,8,10) else 'b57b42')
    for z,r in [(4.54,.506),(4.49,.511),(3.6,.733),(3.56,.764)]:
        for j in range(36):m.rod(pt(j,r,z),pt(j+1,r,z),.018,'dfab60',n=5)

def build(f,row,poly,door,height,color,width):
    """Local +Y points at the surveyed door. All lengths are in metres."""
    H=height
    tower=row.get('名字')=='海螺钟楼'
    tall=tower or '高海螺' in row.get('贝壳','')
    hall=row.get('房子')==13482
    key=row.get('旧编号',row.get('房子',0))
    outer=f.sub(0,0,key=f.key+'|outer')
    pearl=f.sub(0,0,key=f.key+'|nacre')
    glass=f.sub(0,0,key=f.key+'|glass')
    metal=f.sub(0,0,key=f.key+'|frame')
    dx,dy=door
    # The same doorway and plan govern both volumes of a joined shell. The
    # end indices pick the two re-entrant corners in the supplied outline.
    join={12111:(0,7),12113:(27,4),12127:(0,12)}.get(key)
    throat=2.245
    if join:
        start,stop=join
        outline=list(poly.exterior.coords)[:-1]
        doubled=outline*2
        wing=doubled[start:stop+1+(len(outline) if stop<start else 0)]
        poly=Polygon(doubled[stop:start+1+(len(outline) if start<stop else 0)])
        start_a,end_a=atan2(*wing[0]),atan2(*wing[-1])
        sweep=(end_a-start_a)%tau
        def through(a):return (a-start_a)%tau<sweep
        # A radial, low cap meets the main shell over a clear opening.
        cap=Polygon(wing)
        cx,cy=cap.centroid.coords[0]
        summit=throat+min(1.52,sqrt(cap.area)*.434)
        for i,(A,B) in enumerate(zip(wing,wing[1:]+wing[:1])):
            n=max(4,int(16*hypot(A[0]-B[0],A[1]-B[1])))
            last=None
            for j in range(n+1):
                x,y=lerp(A,B,j/n)
                a=atan2(x-cx,y-cy)
                def meridian(t,d):
                    s=cos(t)*(1-.29*sin(t)**2)
                    r=hypot(x-cx,y-cy)
                    r=s*(r-.079*(.5+.5*cos(17*a))**2*sin(t*2)-d*.219)
                    return cx+r*sin(a),cy+r*cos(a),throat+(summit-throat-d*.216)*sin(t)
                shell=[[meridian(j*pi/30,d) for j in range(16)] for d in [0,1]]
                if i<len(wing)-1:
                    for strand in shell:
                        px,py,z=strand[0]
                        for m in range(1,9):
                            u=m/8
                            w=.078*(.5+.5*cos(17*a))**2*sin(pi*u)
                            strand.insert(0,(px-w*sin(a),py-w*cos(a),z-u*(z+.28)))
                if last:
                    for d,skin in enumerate((outer,pearl)):
                        for m in range(len(shell[d])-1):
                            strip=(last[d][m],shell[d][m],shell[d][m+1],last[d][m+1])
                            skin.q(*(strip if d else strip[::-1]),shade(color,.96+.04*sin(17*a)) if not d else 'f4e3d4',d and m<8 and i<len(wing)-1)
                last=shell
    else:
        def through(a):return False
    # Direction of the rolled lip. A few surveys also include a limpet wing.
    hand=-1 if key in (12111,12119,12120,12127,12136,12147,13482) else 1
    @lru_cache(None)
    def radius(a):
        ray=LineString([(0,0),(16*sin(a),16*cos(a))])
        return ray.intersection(poly).length
    mean=sum(radius(i*tau/32) for i in range(32))/32
    # q is the unwrapped number of turns. The envelope radius falls by 54%
    # per turn, while pitch controls the low whorl or pointed spire.
    pitch=.53 if tower else .687 if tall else 1.285
    power=1.36 if tall else 1.94
    count=6.55 if tower else 5.46 if tall else 3.52
    def elev(q):
        return H*(1-exp(-pitch*q))**(1/power)
    def turns(z):
        return -log(max(1.e-10,1-(max(0,z)/H)**power))/pitch
    def seam(a):
        return (.105+hand*a/tau)%1
    def point(a,z,depth=0):
        s=max(0,z/H)
        q=turns(z)
        u=(q-seam(a))%1
        # A rounded shoulder followed by a deep narrow sutural channel.
        v=sin(pi*u)
        fade=smooth((z-.12)/1.16)
        base=radius(a)
        r=base+(mean-base)*smooth((q-.26)/.95)
        r*=.46**q
        # The footprint records the projection of the shoulder, not a
        # straight skirt. Draw the foot inward, then roll out toward it.
        profile=sin(min(pi*.5,s*(4.23 if tall else 2.6)))
        r*=.846+(.516 if tall else .332)*profile
        if not tower:
            r+=base*.112*(1-profile)*smooth((cos(a)-.5)*2)
        r*=1-fade*(1-.79*smooth((cos(a)-.69)/.19)*clamp((mouth_h-z+.49)/.58))*(.22*exp(-v*6.8)+.12*(1-v)**2)
        r*=1+.0048*sin(a*33+q*3.1+1.23*sin(2*a))+.0026*cos(a*53-q*6.3)
        r*=1-smooth((q-count+.435)/.435)
        r=min(base,r)
        # Keep headroom over the furnishings, including the service room
        # inside the little side shell. Carry the surveyed sill under it.
        if not tower:
            protect=1-smooth((z-2.22)/1.06)
            safe=base*sqrt(1-clamp((z-.4)/(H-.4))**2)-.044
            if r<safe:r+=(safe-r)*protect
            if join and (through(a) or abs(a-end_a)<.00001):
                r+=(base-r)*(1-smooth((z-throat)/1.02))
        # Nacre returns along the inside of the flared lip. The small tip
        # has a solid crown so the two surfaces never invert.
        r-=depth*min(.225,r*.462)*(1-.36*s**4)
        cz=z-depth*.224*s**4
        return r*sin(a),r*cos(a),cz
    mouth_h=6.68 if tower else min(5.21,H*(.522 if tall else .817))
    left=.718 if tower else (.682 if hand<0 else .845)
    right=.718 if tower else (.845 if hand<0 else .682)
    if key==12151:left=.378 # Preserve the window seat at the western cheek.
    # Paired vertices on the two cheeks. Include the exact door-head level
    # so there are no triangles intruding into the rectangular clear opening.
    levels=sorted([pi*.5*j/23 for j in range(24)]+[asin(2.15/mouth_h)])
    cheeks=[(-left*cos(t),right*cos(t),mouth_h*sin(t)) for t in levels]
    cheeks[-1]=(0.,0.,mouth_h)
    columns=[(-pi+(pi-left)*i/29,0.) for i in range(29)]
    columns += [(a,z) for a,b,z in cheeks]+[(b,z) for a,b,z in cheeks[-2::-1]]
    columns += [(right+(pi-right)*i/29,0.) for i in range(1,30)]
    for x,y in list(poly.exterior.coords)[:-1]:
        a=atan2(x,y)
        if (-left<a<right) or any(abs(a-u)<.00001 for u,v in columns):continue
        columns.append((a,0.))
    columns.sort()
    def strip(a,base):
        heights=[base,H]
        # Concentrate samples on both sides of each moving suture, rather
        # than quantising the helix to fixed horizontal rings.
        for n in range(-1,7):
            for offset in (-.293,-.162,-.08,-.038,-.014,0.,.012,.033,.064,.127,.216,.349,.515):
                q=n+seam(a)+offset
                if 0<q<count and elev(q)>base+.004:heights.append(elev(q))
        for j in range(1,22):
            z=H*j/26
            if z>base+.005 and min(abs(z-u) for u in heights)>.027:heights.append(z)
        if base==0:
            heights.append(-.46)
            if join:heights.append(throat)
        heights.sort()
        def vertex(z):
            u=sin(pi*(turns(z)-seam(a)))
            factor=1-.32*exp(-abs(u)*7.5)*smooth(z/.86)
            return (z,point(a,z),point(a,z,1),factor)
        return [vertex(z) for z in heights]
    previous=None
    for a,z in columns:
        current=strip(a,z)
        if previous:
            i=j=0
            rib=1+.026*sin(31.53*a+key)+.013*sin(a*74)
            link=through((a+last_a)/2)
            if not link and z==0 and last_z==0:
                l,r=point(last_a,.047),point(a,.047)
                metal.rod(l,r,.091,shade('c5af92',.91+.074*cos(11*a)),n=6)
            while i+1<len(previous) or j+1<len(current):
                A,B=previous[i],current[j]
                if j+1==len(current) or i+1<len(previous) and previous[i+1][0]<current[j+1][0]:
                    i+=1
                    C=previous[i]
                else:
                    j+=1
                    C=current[j]
                darkness=(A[3]+B[3]+C[3])/3
                if link and max(A[0],B[0],C[0])<=throat:continue
                if min(A[0],B[0],C[0])>=0 or (z==0 and last_z==0):
                    outer.tri(A[1],C[1],B[1],shade(color,rib*darkness))
                    pearl.tri(A[2],B[2],C[2],shade('faebda',.862+.119*darkness),min(A[0],B[0],C[0])<2.65)
        previous=current
        last_z,last_a=z,a
    def lip(a,z):
        return point(a,z),point(a,z,1)
    for side in range(2):
        last=None
        for a,b,z in cheeks:
            out,inside=lip((a,b)[side],z)
            # Polished rolled margin, with a warm band just inside the mouth.
            rim=[]
            for u in (0,.142,.32,.43,.55,.815,1.):
                x,y,h=lerp(out,inside,u)
                rim.append((x,y+.072*sin(u*pi),h-.045*sin(u*pi)*z/mouth_h))
            if last:
                for i in range(6):
                    pearl.q(last[i],last[i+1],rim[i+1],rim[i],
                            ['ffe7c6','f9e7cf','d99e88','efc2a0','fff6dd','f6dabe'][i])
            last=rim
    if tower:
        metal.flat(poly,.018,'c4ab88',True)
        metal.rod((-2.94,dy-1.42,5.38),(2.94,dy-1.42,5.38),.112,'75533b',n=6)
        bell(metal,dy)
    else:
        # Curved glazing meets the inset door frame exactly. The lead rays
        # follow the same ruled surface, on both sides of the window.
        def row_points(a,b,z):
            l=point(a,z,.92)
            r=point(b,z,.92)
            t=smooth((z-2.15)/(mouth_h-2.15))
            span=width*.5*(1-t)
            y=(dy-.22)*(1-t)+(l[1]+r[1])*.5*t
            centre=(dx,y,z)
            arr=[]
            for side,p in [(-1,l),(1,r)]:
                corner=(dx+side*span,y,z)
                arc=[]
                for j in range(10):
                    u=j/9
                    x,Y,Z=lerp(corner,p,u)
                    arc.append((x,Y+.104*sin(pi*u)*(1-t),Z))
                arr.append(arc)
            return arr,centre
        prev=None
        for a,b,z in cheeks:
            arcs,mid=row_points(a,b,z)
            if prev:
                for old,new in zip(prev,arcs):
                    for j in range(9):
                        glass.q(old[j],old[j+1],new[j+1],new[j],'ffffff',True)
                    metal.rod(old[-1],new[-1],.041,'613f32',n=7)
                if pz>=2.15-1e-6:
                    for s in (0,1):
                        glass.q(pm,prev[s][0],arcs[s][0],mid,'ffffff',True)
            prev,pm,pz=arcs,mid,z
        for side in (0,1):
            for idx in (3,6,9,13,17,20):
                a,b,z=cheeks[idx]
                old=None
                for j in range(14):
                    u=j/13
                    h=1.56+(z-1.56)*u
                    t=asin(h/mouth_h)
                    arcs,_=row_points(-left*cos(t),right*cos(t),h)
                    lo=min(8,int(9*u))
                    p=lerp(arcs[side][lo],arcs[side][lo+1],9*u-lo)
                    if old:metal.rod(old,p,.036,'52382c',n=6)
                    old=p
    # Small oval lights set on the expanding whorls. Sample the shell
    # under each light so it follows the slope and curvature of the shoulder.
    def light(a,z,w,h):
        R=hypot(*point(a,z)[:2])
        def pt(t,u,offset):
            aa=a+w/R*sin(t)*u
            zz=z+h*cos(t)*u
            x,y,_=point(aa,zz)
            return x+offset*sin(aa),y+offset*cos(aa),zz
        for j in range(24):
            t,v=j*tau/24,(j+1)*tau/24
            for k in range(3):
                a1,b1=k/3,(k+1)/3
                glass.q(pt(t,a1,.046),pt(t,b1,.046),pt(v,b1,.046),pt(v,a1,.046),'ffffff')
            for r,s,h1,h2,c in [(1,1.093,.043,.105,'ecc698'),(1.093,1.23,.105,.097,'fff2dc'),(1.23,1.33,.097,-.048,'e4b98c')]:
                outer.q(pt(t,r,h1),pt(t,s,h2),pt(v,s,h2),pt(v,r,h1),c)
        for j in range(8):
            metal.rod(pt(0,j*.25-1,.062),pt(0,j*.25-.75,.062),.017,'664a39',n=5)
    if tower:
        for n in range(3):
            for j in range(5):
                a=tau*(j/5+.067*n)
                q=n+seam(a)+.46
                if elev(q)>mouth_h+.81 or cos(a)<.6:
                    light(a,elev(q),.39*.68**n,.641*.66**n)
    else:
        for j in range(5):
            a=.95+j*1.066
            q=seam(a)+.33 if seam(a)<.595 else seam(a)-.252
            light(a,elev(q),.267,.256 if tall else .177)
