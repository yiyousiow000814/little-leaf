"""Maple City's low-entry electric shuttle. Metres, nose -Z, driver +X.
Rebuild with road_fleet.py. No triangles from the reduced bus shell are retained.
"""
from math import cos, sin, pi, tau

import numpy as np
import shapely as sh


# sRGB swatches, then the shared Leaf material and light circuits.
def swatch(hexcode, material=0, bank=0):
    return (np.array(list(bytes.fromhex(hexcode)))/255.)**2.2, material, bank


RED = swatch("b95d47")
SHADE = swatch("833630")
CREAM = swatch("ffe9c0")
IVORY = swatch("fff3d7", 1)
DARK = swatch("374746", 1)
TEAL = swatch("3d605f", 1)
GASKET = swatch("363d41", 3)
BRONZE = swatch("b89160", 4)
BRASS = swatch("dab480", 4)
STEEL = swatch("a6b5b1", 4)
TIRE = swatch("32333a", 3)
RIM = swatch("eedbbb", 1)
MIRROR = swatch("829ca5", 4)
FABRIC = swatch("577b76", 7)
PIPING = swatch("adb296", 7)
WOOD = swatch("a87853", 6)
DECK = swatch("74726b", 3)
RUNNER = swatch("798781", 7)
EDGING = swatch("b7ab8f", 7)
LINING = swatch("d8c9a9", 1)
LIGHT = swatch("fff3cf", 5, 1)
TAIL = swatch("f83523", 5, 2)
TURN = swatch("ffac38", 5, 3)
CABIN = swatch("ffe9ae", 5, 4)
GLASS = swatch("ffffff")
X, Y, Z = np.eye(3)
SIDE = 1.16
END = 3.87
HALF_BAY = .60  # add one 1.2 m passenger bay, anchored on the centre door
AXLES = [[1.014, .458, 2.345+HALF_BAY], [1.014, .458, -2.22-HALF_BAY]]
GATES = [(-3.826-HALF_BAY, -2.815-HALF_BAY), (-.46, .79)]


def rectangle(w, h, r, n=4):
    r = min(r, .495*w, .495*h)
    if r == 0:
        return np.array([[w,h], [-w,h], [-w,-h], [w,-h]])*.5
    return np.array([[(w*.5-r)*a+r*cos(t), (h*.5-r)*b+r*sin(t)]
                     for i,(a,b) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1)))
                     for t in np.linspace(i*pi/2, (i+1)*pi/2, n+1)])


def axis_vec(v):
    return v / np.linalg.norm(v, axis=-1, keepdims=True).clip(1e-10)


def plane(axis):
    return ((Z,Y), (X,Z), (X,Y))[axis]


def around(center, coords, axis):
    return center + coords @ np.array(plane(axis))


def join(count, closed=True):
    a = np.arange(count if closed else count-1)
    b = (a+1)%count
    return np.vstack((np.stack([a,b,b+count],1),np.stack([a,a+count,b+count],1)))


class Coach:
    axles=AXLES
    gates=GATES
    end=END+HALF_BAY
    region='feng'
    def __init__(self):
        self.seats = []
        self.grips = []
        self.automatic=True
        self.groups = [[],[]]
        self.joint = (0,0)

    def add(self,p,q,n,paint,reverse=False):
        p = np.asarray(p,dtype=float)
        n = np.broadcast_to(n,p.shape)
        if paint is GLASS and np.dot(n.mean(0),p.mean(0))<0:n=-n
        q = np.array(q,dtype="i")
        a,b,c = p[q].transpose(1,0,2)
        cross = np.cross(b-a,c-a)
        flipped = (cross*n[q].mean(1)).sum(1)>0
        q[flipped]=q[flipped,::-1]
        q=q[np.linalg.norm(cross,axis=1)>1.e-10]
        rgb,kind,bank = paint
        pane = paint is GLASS
        self.groups[int(pane)].append((p,n,q,rgb,kind,bank,self.joint))
        if reverse:
            self.groups[int(pane)].append((p,-n,q[:,::-1],rgb,1 if pane else kind,bank,self.joint))

    def skin(self,a,b,paint,reverse=False):
        a,b = np.asarray(a),np.asarray(b)
        delta = a[1:]-a[:-1]
        normal = axis_vec(np.cross(delta,(b-a)[:-1]))
        self.add(np.concatenate((a,b)),join(len(a),False),
                 np.tile(np.vstack((normal,normal[-1])),(2,1)),paint,reverse)

    def disc(self,center,axis,coords,paint,reverse=False):
        normal=np.sign(axis)*np.eye(3)[abs(axis)-1]
        poly=sh.Polygon(coords)
        assert poly.is_valid
        tri=sh.get_parts(sh.constrained_delaunay_triangles(poly))
        pts=sh.get_coordinates(tri).reshape(-1,4,2)[:,:3].reshape(-1,2)
        self.add(around(center,pts,abs(axis)-1),np.arange(len(pts)).reshape(-1,3),
                 normal,paint,reverse)

    def panel(self,axis,at,w,h,r,depth,paint,n=3,bevel=.004,arched=False):
        # The given location is the centre of the part, not its outer face.
        normal=np.eye(3)[axis]
        bevel=min(bevel,depth*.33,r*.6)
        path=rectangle(w,h,r,n)
        face=rectangle(w-2*bevel,h-2*bevel,r-bevel,n)
        if arched:
            # Keep the front and rear faces on the same bend as the piping.
            # A triangle fan would span the centre with a flat chord.
            def rows(points):
                pieces=np.split(points,4)
                return np.vstack([part for j,arc in enumerate(pieces) for part in
                                  (arc,np.linspace(arc[-1],pieces[(j+1)%4][0],9)[1:-1] if j%2==0 else np.empty((0,2)))])
            path,face=rows(path),rows(face)
        mid=around(at,path,axis)
        edge=around(at,face,axis)
        normals=axis_vec(np.cross(np.roll(mid,-1,axis=0)-mid,normal))
        if np.dot(normals[0],mid[0]-at)<0:normals=-normals
        normals=axis_vec(normals+np.roll(normals,1,axis=0))
        indices=join(len(path))
        if depth>.0:
            step=normal*(depth/2-bevel)
            self.add(np.concatenate((mid-step,mid+step)),indices,np.tile(normals,(2,1)),paint)
        k=np.arange(len(path))
        fan=np.stack((k,(k+1)%len(k),0*k+len(k)),1)
        for side in ((1,-1) if depth else (1,)):
            s=normal*side
            top=edge+s*depth/2
            if bevel:
                self.add(np.concatenate((mid+step*side,top)),indices,
                         np.vstack((normals,axis_vec(normals*.32+s))),paint)
            if arched:
                half=len(top)//2
                self.add(np.vstack((top[:half],top[half:][::-1])),join(half,False),s,paint)
            else:
                self.add(np.vstack((top,at+s*depth/2)),fan,s,paint,not depth)

    def tube(self,a,b,r,paint,n=8,caps=True):
        a,b=np.array(a),np.array(b)
        axis=axis_vec(b-a)
        u=axis_vec(np.cross(axis,X if abs(axis[0])<.8 else Y))
        v=np.cross(axis,u)
        angles=np.arange(n)[:,None]*tau/n
        normals=np.cos(angles)*u+np.sin(angles)*v
        self.add(np.vstack((a+r*normals,b+r*normals)),join(n),
                 np.tile(normals,(2,1)),paint)
        if caps:
            k=np.arange(1,n-1)
            for s,point in ((-1,a),(1,b)):
                self.add(point+r*normals,np.stack((0*k,k,k+1),1),s*axis,paint)

    def trim(self,axis,at,w,h,r,width,paint,n=4):
        a=rectangle(w,h,r,n)
        b=rectangle(w-2*width,h-2*width,r-width,n)
        self.add(around(at,np.vstack((a,b)),axis),join(len(a)),
                 np.sign(at[axis])*np.eye(3)[axis],paint,True)

    def profile(self,center,axis,rings,paint,n=32):
        # Revolve a turned metal / rubber section round its axle.
        a=np.arange(n)[:,None]*tau/n
        u,v=plane(axis)
        rad=np.cos(a)*u+np.sin(a)*v
        direction=np.eye(3)[axis]*np.sign(center[axis])
        for (z,r),(z1,r1) in zip(rings,rings[1:]):
            normal=axis_vec(rad*(z1-z)+direction*(r-r1))
            self.add(center+np.vstack((rad*r+z*direction,rad*r1+z1*direction)),
                     join(n),np.tile(normal,(2,1)),paint)

    def wheels(self):
        for i,(x,r,z) in enumerate(self.axles,1):
            for side in (-1,1):
                self.joint=(i,side)
                hub=np.array([side*x,r,z])
                self.profile(hub,0,[(-.14,0),(-.14,.389),(-.124,.44),(-.098,r),(.098,r),
                             (.125,.446),(.144,.415),(.149,.354),(.144,.296),(.106,.29)],TIRE,48)
                self.profile(hub,0,[(.145,.397),(.151,.393),(.151,.383),(.145,.379)],RIM,48)
                self.profile(hub,0,[(.105,.302),(.153,.312),(.158,.282),(.121,.245),(.121,0)],STEEL)
                self.profile(hub,0,[(.121,.246),(.146,.223),(.146,.15)],RIM)
                self.profile(hub,0,[(.143,.153),(.154,.145),(.166,.11),(.17,0)],RED)
                self.profile(hub,0,[(.168,.082),(.176,.074),(.179,0)],TEAL,20)
                for t in np.arange(8)*tau/8:
                    bolt=hub+[0,.192*cos(t),.192*sin(t)]
                    self.tube(bolt+X*side*.144,bolt+X*side*.155,.013,BRONZE,6)
        self.joint=(0,0)

    def grab_loop(self,x,y,z,drop):
        # Rounded triangle swept with one shared section at each tangent.
        # The last span connects to the first; there are no exposed pipe ends.
        width=.056
        r=.023
        rise=.088
        top=y-drop
        self.grips.append([x*getattr(self,'sx',1.),top-2*r-rise,z])
        a=np.arctan2(width,rise)
        arcs=[(0.,top-r,a,pi-a),(-width,top-r-rise,pi-a,1.5*pi),
              (width,top-r-rise,1.5*pi,2*pi+a)]
        path=[]
        for u,v,start,end in arcs:
            for t in np.linspace(start,end,6):
                outward=cos(t)*Z+sin(t)*Y
                path.append(([x,v,z+u]+r*outward,outward))
        steps=10
        angle=np.arange(steps)[:,None]*tau/steps
        normals=np.array([np.cos(angle)*outward+np.sin(angle)*X for _,outward in path])
        p=np.array([point for point,_ in path])[:,None,:]+normals*.0125
        i=np.arange(len(path)*steps)
        j=(i//steps)*steps+(i+1)%steps
        k=(i+steps)%len(i)
        l=(j+steps)%len(i)
        faces=np.vstack((np.stack((i,j,k),1),np.stack((j,l,k),1)))
        self.joint=(0,8)  # closed loop; preserve topology in lower LODs
        self.add(p.reshape(-1,3),faces,normals.reshape(-1,3),IVORY)
        self.joint=(0,0)
        self.panel(0,[x,y-drop*.5,z],.033,drop+.012,.012,.019,WOOD,3)
        self.tube([x,y,z-.027],[x,y,z+.027],.025,BRONZE,12)
        self.panel(0,[x,top+.001,z],.052,.042,.012,.036,TEAL,3)
        self.tube([x-.021,top+.003,z],[x+.021,top+.003,z],.008,BRASS,10)

    def flanks(self):
        for side in (-1,1):
            stops=[-self.end]+([p for pair in self.gates for p in pair] if side<0 else [])+[self.end]
            spans=list(zip(stops[::2],stops[1::2]))
            for lo,hi in spans:
                edge=[(lo,.30)]
                for _,_,z in self.axles[::-1]:
                    if lo<z<hi:
                        edge.append((z-.535,.30))
                        arch=np.array([[z-.535*cos(t),.458+.535*sin(t)] for t in np.linspace(0,pi,25)])
                        edge.extend(arch)
                        edge.append((z+.535,.30))
                        outer=(arch-[z,.458])*1.076+[z,.458]
                        self.add(around([side*1.166,0,0],np.vstack((outer,arch)),0),
                                 join(25,False),side*X,BRONZE)
                        # The closed well shades the suspension, including the
                        # area above the tyres seen from a low camera.
                        self.skin(around([side*.84,0,0],arch,0),around([side*1.166,0,0],arch,0),DARK,True)
                        self.disc([side*.84,0,0],side,np.vstack(([z-.535,.31],arch,[z+.535,.31])),DARK)
                edge.extend([(hi,.30),(hi,1.157),(lo,1.157)])
                self.disc([side*SIDE,0,0],side,np.array(edge),RED,True)
                for y,h,clr in [(1.075,.018,BRASS),(1.125,.039,CREAM),(1.155,.024,BRONZE)]:
                    self.panel(0,[side*1.166,y,(lo+hi)*.5],hi-lo,h,0,.009,clr)
                # The sill and the lower moulding end at the wheel openings.
                stops=[lo]+[v for _,_,z in self.axles[::-1] if lo<z<hi for v in (z-.543,z+.543)]+[hi]
                for a,b in zip(stops[::2],stops[1::2]):
                    self.panel(0,[side*1.156,.337,(a+b)/2],b-a,.074,0,.023,DARK)
                    self.panel(0,[side*1.169,.418,(a+b)/2],b-a,.014,0,.009,BRONZE)
                # A row of separate rubber-bedded windows, opaque interior reveals.
                bay={"ying":1.52,"dou":1.48,"he":1.54,"wu":1.34,"jiu":.928,"xing":1.37,
                     "pass":.978,"dun":.94,"lu":1.44,"ye":1.38}.get(self.region,1.14)
                gaps=round((hi-lo)/bay)
                if not gaps:
                    self.panel(0,[side*1.134,1.86,(lo+hi)/2],hi-lo,1.44,0,.05,CREAM)
                    continue
                spacing=(hi-lo)/gaps
                for j in range(gaps):
                    zz=lo+(j+.5)*spacing
                    radius={"ying":.309,"dou":.265,"he":.224,"wu":.281,"jiu":.084,
                            "xing":.195,"ye":.081,"pass":.076,"yan":.062}.get(self.region,.18)
                    breezy=self.region in ("ye","hai") and zz> -self.end+.998
                    if breezy:
                        for y in ((1.34,1.564) if self.region=="ye" else (1.38,)):
                            self.tube([side*1.115,y,zz-spacing*.5],[side*1.115,y,zz+spacing*.5],.021,BRASS)
                        if self.region=="hai":
                            self.panel(0,[side*1.132,1.53,zz],spacing-.082,.712,.063,0,GLASS,5)
                            self.panel(0,[side*1.132,1.883,zz],spacing-.068,.037,.013,.056,TEAL)
                    else:
                        self.panel(0,[side*1.132,1.847,zz],spacing-.082,1.353,radius-.036,0,GLASS,5)
                    self.trim(0,[side*1.148,1.853,zz],spacing-.054,1.385,radius-.013,.032,GASKET)
                    self.trim(0,[side*1.155,1.853,zz],spacing-.024,1.427,radius,.028,CREAM)
                    # Opaque corners outside the rounded rubber channel.
                    for e in [-1,1]:
                        for k in [-1,1]:
                            arc=np.array([[e*(spacing*.5-.012-radius+radius*cos(t)),k*(.7135-radius+radius*sin(t))]
                                          for t in np.linspace(0,pi/2,5)])
                            corner=np.vstack(([e*spacing*.5,k*(.7135-radius)],arc,[e*(spacing*.5-.012-radius),k*.731],[e*spacing*.5,k*.731]))
                            self.disc([side*1.15,1.853,zz],side,corner,CREAM,True)
                    if breezy or self.region in ("he","ying","wu","feng","xing","dou"):continue
                    self.panel(0,[side*1.12,2.242,zz],spacing-.127,.025,0,.044,DARK)
                    self.panel(0,[side*1.15,2.254,zz],spacing-.115,.008,0,.013,BRONZE)
                for j in range(gaps+1):
                    end=j in (0,gaps)
                    at=lo+j*spacing+(.012 if j==0 else -.012 if end else 0.)
                    self.panel(0,[side*1.124,1.85,at],.042 if end else .068,1.407,0,.073,CREAM)
                self.panel(0,[side*1.119,1.172,(lo+hi)/2],hi-lo,.054,0,.074,DARK)
                self.panel(0,[side*1.115,2.548,(lo+hi)/2],hi-lo,.06,0,.08,CREAM)
            if self.region!="feng":
                for z in (-self.end+.114,self.end-.135):
                    self.panel(0,[side*1.17,.611,z],.121,.049,.019,.021,TURN)
                continue
            for z in (-1.596-HALF_BAY,1.74+HALF_BAY,3.64+HALF_BAY):
                self.panel(0,[side*1.17,.61,z],.151,.061,.026,.022,DARK)
                self.panel(0,[side*1.187,.61,z],.127,.034,.016,.016,TURN)
            # Access panels and radiator slots at the tail.
            self.trim(0,[side*1.164,.747,3.419+HALF_BAY],.694,.54,.036,.008,SHADE)
            for j in range(7):
                self.panel(0,[side*1.172,.596+.049*j,3.42+HALF_BAY],.54,.024,.01,.015,DARK,2)
            if side>0:
                for z in (-.94,.29):
                    self.trim(0,[1.162,.743,z],1.187,.53,.05,.009,SHADE)
                    self.panel(0,[1.173,.91,z],.165,.042,.015,.016,BRONZE)
        for j,(a,b) in enumerate(self.gates):
            self.doors(a,b,j if len(self.gates)>1 else 1)

    def doors(self,a,b,gate):
        # Plug doors first clear the body. Front panels telescope rearwards
        # at different distances, centre doors part in opposite directions.
        w=(b-a)*.5
        for i in range(2):
            mid=a+(i+.5)*w
            self.joint=((-2 if i==0 else -1),(2-i)*w+.029) if gate==0 else (-1,(-1 if i==0 else 1)*(w+.026))
            for sign in (-1,1):
                self.panel(0,[-1.148,1.369,mid+sign*(w*.5-.028)],.051,2.391,0,.045,DARK)
            self.panel(0,[-1.148,.477,mid],w-.013,.596,0,.044,TEAL)
            self.panel(0,[-1.148,2.485,mid],w-.012,.169,0,.043,DARK)
            self.panel(0,[-1.146,1.581,mid],w-.087,1.655,0,0,GLASS)
            self.trim(0,[-1.175,1.588,mid],w-.065,1.714,.055,.023,BRONZE)
            self.panel(0,[-1.15,1.132,mid],w-.052,.059,0,.048,DARK)
            self.panel(0,[-1.177,.42,mid],w-.048,.025,0,.009,BRASS)
            self.tube([-1.086,.99,mid],[-1.086,1.75,mid],.016,BRASS)
            for y in (1.025,1.736):
                self.tube([-1.146,y,mid-.205],[-1.086,y,mid],.014,STEEL)
        self.joint=(0,0)
        for j in range(2):
            self.panel(1,[-1.022+j*.224,.1945+j*.14,(a+b)/2],.225,b-a,0,.073,DECK)
            self.panel(1,[-1.108+j*.224,.234+j*.14,(a+b)/2],.045,b-a,0,.008,BRASS)
        self.panel(1,[-1.05,2.59,(a+b)/2],.29,b-a,.026,.068,CREAM)
        self.panel(1,[-1.128,2.551,(a+b)/2],.049,b-a-.13,.021,.016,CABIN)
        for end in (a,b):
            self.tube([-.801,.366,end],[-.801,2.49,end],.021,BRASS)
            self.tube([-.801,2.49,end],[-1.066,2.55,end],.022,BRONZE)

    def roof(self):
        # Rolled eaves, inset rain gutter and a softly crowned roof.
        levels=[(2.546,0,CREAM),(2.618,-.009,CREAM),(2.637,-.021,BRONZE),
                (2.674,-.02,TEAL),(2.898,.007,CREAM),(2.929,-.018,CREAM),
                (2.95,-.022,BRASS),(2.973,-.008,SHADE),(3.036,.014,RED),
                (3.097,.069,RED),(3.14,.162,RED),(3.157,.313,RED)]
        if self.region in ('feng','ying','dou','wu','he','hai','ye'):
            # A rolled cap with a longer, gentler shoulder on town routes.
            levels=levels[:5]+[(2.92,.002,BRASS),(2.965,.008,RED),
                (3.025,.033,RED),(3.083,.089,RED),(3.126,.184,RED),
                (3.149,.283,RED),(3.157,.377,RED)]
        last=None
        for y,shrink,paint in levels:
            shape=rectangle(2.32-shrink*2,8.29-shrink*2,.275-.54*shrink,8)
            path=around([0,y,0],shape,1)
            if last is not None:
                normals=axis_vec(np.cross(Y,np.roll(path,-1,axis=0)-np.roll(path,1,axis=0)))
                slope=(np.linalg.norm(last[:,[0,2]],axis=1)-np.linalg.norm(path[:,[0,2]],axis=1))/(y-last[0,1])
                normals=axis_vec(normals+Y*slope[:,None])
                self.add(np.vstack((last,path)),join(len(path)),np.tile(normals,(2,1)),paint,True)
            last=path
        for y,paint,s in [(3.157,RED,2),(2.572,IVORY,-2)]:
            self.disc([0,y,0],s,shape if s>0 else rectangle(2.26,8.08,.28,6),paint)
        self.panel(1,[0,3.17226,.53],1.45,2.35,.19,.065,CREAM,5,.02)
        for j in range(12):
            self.panel(1,[0,3.21026049,.77+j*.066],1.1,.029,.012,.012,TEAL,2)
        for s in (-1,1):
            self.panel(0,[s*1.168,2.779,-3.12],1.16,.195,.068,.047,TEAL)
            self.panel(0,[s*1.192,2.779,-3.12],1.089,.158,.045,.013,DARK)
    def ends(self):
        for s in (-1,1):
            # Rounded end caps share tangents with the long sides.
            def curve(inset):
                path=[]
                for side in (-1,1):
                    for a in np.linspace(0,pi/2,10)[::(-side)]:
                        path.append([side*(.885+(.275-inset)*cos(a)),0,s*(END+(.275-inset)*sin(a))])
                return np.array(path)

            levels=[(.30,.044,DARK),(.345,0,DARK),(.394,-.011,DARK),(.418,-.009,BRONZE),
                    (.45,0,RED),(.979,0,RED),(1.067,0,RED),(1.084,-.005,BRASS),
                    (1.103,0,RED),(1.147,0,CREAM),(1.168,0,BRONZE)]
            prev=None
            for y,inset,paint in levels:
                line=curve(inset)+Y*y
                if prev is not None:self.skin(prev,line,paint,True)
                prev=line
            self.panel(2,[0,.478,s*4.181],1.963,.143,.065,.107,DARK,5,.015)
            self.panel(2,[0,.493,s*4.232],1.851,.023,.011,.017,STEEL)
            self.panel(2,[0,.505,s*4.236],.493,.187,.026,.032,STEEL)
            self.panel(2,[0,.505,s*4.256],.457,.151,.013,.011,RED)
            for dx in (-1,1):
                self.panel(2,[.762*dx,.478,s*4.236],.142,.052,.021,.016,IVORY)
                self.panel(2,[.691*dx,2.81,s*4.146],.15,.049,.022,.045,TURN)
            self.panel(2,[0,2.795,s*4.143],1.095,.265,.103,.094,TEAL,6,.012)
            self.panel(2,[0,2.795,s*4.195],1.035,.22,.079,.017,BRONZE,6)
            self.panel(2,[0,2.795,s*4.207],.997,.19,.064,.013,DARK,6)
            # A single curved, slightly swept-back windscreen with a lower cowl.
            sill=1.184 if s<0 else 1.4
            base=curve(.009)+sill*Y
            upper=curve(.066)+2.566*Y
            if s>0:self.skin(prev,base,CREAM,True)
            else:self.skin(prev,base,DARK,True)
            self.skin(base,upper,GLASS,True)
            self.skin(upper,curve(0)+2.595*Y,DARK,True)
            self.skin(curve(0)+Y*2.53,curve(0)+Y*2.59,CREAM,True)
            for k in (0,9,10,19):
                self.tube(base[k]-Y*.016,upper[k]+Y*.02,.038 if k in (0,19) else .024,DARK)
            # Rain seal follows the radius rather than cutting across the glass.
            self.skin(base,base+Y*.045+Z*s*.006,GASKET,True)
            self.skin(upper,upper-Y*.049+Z*s*.006,GASKET,True)

        # A swept enamel waist runs behind the lights. Keep a flat nose
        # and one family of silhouettes, with separate lens tooling by route.
        heritage=self.region in ('feng','jiu','sen','cen','dou','ying')
        mountain=self.region in ('dun','pass','yan','sha','lu')
        u=np.linspace(-.712,.712,33)
        waist=np.stack((u,.822+.042*(u/.712)**2,np.full_like(u,-4.16)),1)
        self.skin(waist-.041*Y,waist+.041*Y,CREAM,True)
        self.skin(waist-.051*Y,waist-.041*Y,BRONZE,True)
        self.panel(2,[0,.822,-4.185],.255,.255,.127,.098,RED,8,.015)
        for dx in (-1,1):
            x=.685*dx
            if heritage:
                pos=np.array([x,.824,-4.158])
                self.profile(pos,2,[(0,.182),(.047,.174),(.061,.142)],CREAM)
                self.profile(pos,2,[(.061,.142),(.07,.133),(.07,.117)],BRONZE)
                self.profile(pos,2,[(.07,.117),(.083,.086),(.09,0)],LIGHT)
                self.panel(2,[x,.603,-4.163],.159,.046,.023,.046,TURN)
            else:
                w,h,r=(.365,.247,.064) if mountain else (.463,.176,.088)
                self.panel(2,[x,.868,-4.18],w,h,r,.079,CREAM,6,.019)
                self.panel(2,[x,.868,-4.222],w-.036,h-.035,r-.017,.03,TEAL,6,.008)
                self.panel(2,[x-.027*dx,.868,-4.239],w-.14,h-.076,r-.036,.023,LIGHT,6,.006)
                self.panel(2,[x+(w*.5-.066)*dx,.868,-4.239],.041,h-.092,.02,.022,TURN)
            self.panel(2,[.774*dx,.838,4.147],.245,.427,.10,.059,SHADE)
            for h,col in [(.918,TAIL),(.747,TURN)]:
                lamp=[.774*dx,h,4.175]
                self.profile(lamp,2,[(0,.09),(.029,.085),(.032,.074)],BRONZE,24)
                self.profile(lamp,2,[(.032,.075),(.041,.061),(.047,0)],col,24)
            # Wipers pivot from the cowl, mirrors on the body corners.
            self.tube([dx*.18,1.19,-4.161],[dx*.56,1.35,-4.158],.012,DARK)
            self.tube([dx*.215,1.25,-4.151],[dx*.832,1.415,-4.151],.015,GASKET)
            self.tube([dx*.995,2.57,-4.011],[dx*1.218301225,2.461,-4.006],.022,BRONZE)
            self.tube([dx*1.218301225,2.461,-4.006],[dx*1.218301225,2.178,-4.006],.019,DARK)
            self.panel(2,[dx*1.218301225,2.076,-4.013],.173,.342,.081,.105,TEAL,5,.024)
            self.panel(2,[dx*1.218301225,2.076,-3.952],.134,.297,.064,.02,MIRROR)
        self.panel(2,[0,.837,4.147],1.115,.343,.055,.028,SHADE)
        for i in range(6):
            self.panel(2,[0,.722+i*.045,4.17],.988,.023,.01,.024,DARK,2)
        # A maple brooch with a cast rim, on both faces of the bus.
        for side in (-1,1):
            at=np.array([0,.822 if side<0 else 1.272,side*(4.235 if side<0 else 4.148)])
            self.profile(at,2,[(0,.122),(.02,.115),(.025,.098)],BRASS)
            self.profile(at,2,[(.025,.099),(.025,0)],TEAL)
            half=[(0,1),(.23,.55),(.46,.69),(.37,.08),(.78,.46),(.8,.19),(1,.18),
                  (.58,-.28),(.66,-.49),(.066,-.426),(.058,-.87)]
            leaf=half+[(-x,y) for x,y in half[1:][::-1]]
            if self.region!='feng':
                petals=3+sum(map(ord,self.region))%5
                leaf=[(cos(t)*r,sin(t)*r) for t in np.arange(petals*2)*pi/petals
                      for r in [1 if cos(t*petals)>0 else .58]]
            self.disc(at+Z*side*.03,side*3,np.array(leaf)*.086,BRASS)

    # All dimensions are from the same floor datum, even across the axles.
    # The 63 mm cushion clears the sealed wheel liners (top .957 m).
    SEAT_TOP=1.046

    def seat(self,x,z):
        y=self.SEAT_TOP
        self.tube([x,.505,z],[x,y-.064,z],.043,DARK,12)
        self.panel(1,[x,.532,z],.236,.264,.04,.052,DARK)
        self.tube([x,y-.085,z],[x,y-.055,z],.087,BRONZE,16)
        self.panel(1,[x,y-.066,z],.525,.444,.081,.024,WOOD,5,.007)
        self.panel(1,[x,y-.0315,z],.533,.458,.086,.063,FABRIC,6,.02)
        self.panel(2,[x,y-.033,z-.229],.363,.005,.002,.005,PIPING,2)
        # Bent plywood shell, padded shoulders and narrow stitched channels.
        # Bow the layers together so the welt follows the upholstery.
        parts=self.groups[0]
        first=len(parts)
        self.panel(2,[x,y+.216,z+.189],.53,.564,.119,.061,WOOD,6,.017,arched=True)
        self.panel(2,[x,y+.219,z+.153],.511,.535,.112,.033,PIPING,6,.01,arched=True)
        self.panel(2,[x,y+.219,z+.128],.502,.525,.108,.066,FABRIC,6,.021,arched=True)
        for j in (-1,1):
            self.panel(2,[x+j*.149,y+.235,z+.094],.005,.357,.002,.008,PIPING,2)
            self.tube([x+j*.166,y+.424,z+.216],[x+j*.166,y+.424,z+.227],.009,BRONZE,10)
        # Shallow fabric literature sleeve on the back, with a folded lip.
        self.panel(2,[x,y+.158,z+.224],.363,.183,.035,.021,FABRIC,4,.007,arched=True)
        self.panel(2,[x,y+.24,z+.237],.354,.016,.008,.01,PIPING,3,arched=True)
        for i in range(first,len(parts)):
            p,n,*tail=parts[i]
            dx=p[:,0]-x
            p[:,2]+=.065*(p[:,1]-y-.25)-.33*dx**2
            parts[i]=(p,axis_vec(n+n[:,2:3]*(.66*dx[:,None]*X-.065*Y)),*tail)
        for j in (-1,1):
            self.tube([x+j*.246,y-.043,z+.126],[x+j*.246,y+.13,z+.126],.012,BRONZE)
            self.tube([x+j*.246,y+.113,z+.126],[x+j*.246,y+.113,z-.126],.012,BRONZE)
            self.panel(1,[x+j*.246,y+.135,z-.009],.056,.306,.027,.033,WOOD,5,.01)
            self.tube([x+j*.119,y+.523,z+.195],[x+j*.119,y+.471,z+.195],.014,BRONZE,10)
        self.panel(1,[x,y+.524,z+.195],.285,.048,.023,.037,WOOD,5,.011)

    def aisle(self,centre,length):
        self.panel(1,[0,.514,centre],.78,length,.045,.006,RUNNER)
        for s in (-1,1):
            if self.region in ("dun","pass","yan","lu"):
                for x in (.24,.285,.33):
                    self.panel(1,[s*x,.518,centre],.014,length-.13,.006,.006,DECK)
            self.panel(1,[s*.361,.517,centre],.009,length-.12,.004,.003,EDGING)

    def cockpit(self):
        self.panel(2,[0,.838,-4.084],1.88,.65,.048,.036,LINING)
        self.panel(2,[0,1.158,-4.081],1.901,.042,.019,.063,WOOD)
        if self.automatic:
            # Emergency intercom and a lockable service panel in place of
            # a wheel. Keep the forward view clear for passengers.
            self.panel(1,[.525,.982,-3.831],1.006,.497,.085,.146,TEAL,5,.034)
            self.panel(1,[.535,1.063,-3.84],.94,.432,.053,.035,WOOD)
            self.panel(2,[.531,1.18,-3.804],.536,.246,.046,.056,DARK)
            self.panel(2,[.485,1.18,-3.772],.328,.167,.025,.011,MIRROR)
            for i in range(4):
                self.tube([.377,1.135+i*.028,-3.761],[.452+.045*i,1.135+i*.028,-3.761],.006,CABIN)
            self.tube([.719,1.167,-3.778],[.719,1.167,-3.758],.046,BRASS,16)
            self.tube([.719,1.167,-3.756],[.719,1.167,-3.743],.031,RED,16)
            self.panel(2,[.521,.74,-3.863],.825,.503,.035,.202,CREAM)
            self.panel(2,[.521,.738,-3.753],.738,.353,.045,.028,TEAL,5)
            for i in range(6):
                self.panel(2,[.424,.663+i*.03,-3.732],.389,.012,.005,.017,DARK)
            self.panel(2,[.773,.749,-3.727],.087,.178,.025,.034,BRONZE)
            self.tube([.777,.752,-3.714],[.777,.752,-3.698],.023,DARK,12)
            for j in (-1,1):
                self.panel(2,[j*.66,1.169,-4.156],.216,.064,.03,.038,DARK)
                for i in (-1,1):
                    self.tube([j*.66+i*.044,1.169,-4.17],[j*.66+i*.044,1.169,-4.187],.02,MIRROR,16)
            return
        self.seat(.711,-3.018)
        self.panel(1,[.589,1.101,-3.806],.941,.552,.093,.226,TEAL,4,.046)
        self.panel(1,[.61,1.224,-3.807],.965,.527,.092,.057,WOOD)
        self.panel(2,[.706,1.318,-3.677],.403,.187,.054,.20,DARK)
        for x in (.628,.78):
            self.tube([x,1.315,-3.585],[x,1.315,-3.562],.062,BRASS,18)
            self.tube([x,1.315,-3.566],[x,1.315,-3.555],.05,TEAL,18)
            self.tube([x,1.315,-3.549],[x+.031,1.341,-3.549],.006,IVORY,5)
        self.tube([.711,.508,-3.694],[.711,1.484,-3.445],.038,DARK)
        self.joint=(4,0)
        c=np.array([.711,1.484,-3.445])
        for j in range(32):
            def on_wheel(t):
                return c+[.182*cos(t),.103*sin(t),-.15*sin(t)]
            self.tube(on_wheel(j*tau/32),on_wheel((j+1)*tau/32),.016,WOOD,7,False)
            if j in (0,16,24):self.tube(c,on_wheel(j*tau/32),.014,BRONZE)
        self.tube(c-[0,.02,.013],c+[0,.02,.013],.041,DARK,14)
        self.joint=(0,0)

    def since(self,fn,scale=1.,offset=0.,caps=False):
        # Move rigid end modules as units. Only the roof spans change length.
        start=[len(bank) for bank in self.groups]
        fn()
        for bank,n in zip(self.groups,start):
            for p in {id(r[0]):r[0] for r in bank[n:]}.values():
                if caps:p[:,2]+=np.sign(p[:,2])*(self.end-END)
                else:p[:,2]=p[:,2]*scale+offset

    def inside(self):
        extension=self.end-END
        # Step wells, nonslip floor, gangway and a continuous wheel housing.
        self.panel(1,[.153,.447,.0],1.677,8.129+2*extension,.079,.128,DECK)
        for a,b in [(-self.end,GATES[0][0]),(GATES[0][1],GATES[1][0]),(GATES[1][1],self.end)]:
            self.panel(1,[-.907,.446,(a+b)/2],.442,b-a,0,.121,DECK)
        self.panel(1,[1.066,.445,0],.154,7.77+2*extension,0,.125,DECK)
        self.aisle(.07,7.373+2*extension)
        for dx in (-1,1):
            for _,_,z in AXLES:
                self.panel(0,[dx*.942,.76,z],1.126,.406,.147,.383,DARK,5,.027)
            for z in (-2.13,.0,2.13):
                self.panel(1,[dx*.677,2.542,z],.116,1.946,.049,.063,WOOD)
                self.panel(1,[dx*.677,2.507,z],.072,1.82,.033,.018,CABIN)
            runs=[(-2.6-extension,-.64),(.96,3.69+extension)] if dx<0 else [(-2.6-extension,3.69+extension)]
            walls=[(GATES[0][1],GATES[1][0]),(GATES[1][1],self.end)] if dx<0 else [(-self.end,self.end)]
            for a,b in walls:
                self.panel(0,[dx*1.123,.842,(a+b)*.5],b-a,.626,.026,.027,LINING)
                self.panel(0,[dx*1.106,1.125,(a+b)*.5],b-a,.051,.017,.059,WOOD)
            for a,b in runs:
                self.tube([dx*.421,2.323,a],[dx*.421,2.323,b],.019,BRASS)
            for z in [-2.54,-.689,1.,2.26,3.59]:
                self.tube([dx*.421,2.323,z],[dx*.421,2.564,z],.018,BRONZE)
            for z in (-2.71,-2.04,-1.47,-.973,.048,.672,1.32,2.05,2.72,3.38,4.03):
                if dx<0 and -.8<z<1.:continue
                self.grab_loop(dx*.421,2.323,z,.172)
        # A low aisle runs between single seats. First pair faces the rear
        # so their feet clear the front tyres. Keep the centre exit clear.
        for dx in (-1,1):
            x=dx*.775
            row=[-1.405-extension,1.77,2.99,3.826+extension]
            if dx>0:row.insert(1,.413)
            for z in row:
                front=1 if z<0 else -1
                self.seats.append([x,self.SEAT_TOP,z,front])
                start=len(self.groups[0])
                self.seat(x,z)
                if front>0:
                    for p,n,q,*_ in self.groups[0][start:]:
                        p[:,2]=2*z-p[:,2]
                        q[:,[0,1]]=q[:,[1,0]]
                        # Normals can be broadcast and shared by both end caps.
                    for i in range(start,len(self.groups[0])):
                        p,n,*tail=self.groups[0][i]
                        self.groups[0][i]=(p,n*[1,1,-1],*tail)
        # Front console and fare reader.
        self.since(self.cockpit,offset=-extension)
        self.tube([-.423,.508,-3.68-extension],[-.423,1.251,-3.68-extension],.025,BRONZE)
        self.panel(0,[-.423,1.303,-3.68-extension],.203,.241,.041,.114,TEAL)
        self.panel(0,[-.485,1.331,-3.68-extension],.155,.089,.013,.022,MIRROR)
        self.panel(0,[-.485,1.251,-3.68-extension],.077,.019,.009,.02,CABIN)
        self.panel(2,[0,.942,4.094+extension],1.911,.883,.032,.016,TEAL)
        self.panel(1,[0,1.372,4.105+extension],1.853,.063,.025,.035,WOOD)
        for j in range(5):
            self.panel(2,[0,.937+j*.062,4.081+extension],.78,.027,.012,.017,DARK)
        # A recessed bell push on the boarding rail, on the cabin side.
        for z in [GATES[0][1],GATES[1][0]]:
            self.panel(0,[-.786,1.488,z],.094,.158,.035,.069,TEAL)
            self.tube([-.75,1.496,z],[-.736,1.496,z],.034,BRASS,16)
            self.tube([-.736,1.496,z],[-.725,1.496,z],.026,RED,16)
        for s in (-1,1):
            self.panel(1,[s*.918,2.553,0],.097,7.801+2*extension,.037,.048,TEAL)
            for k in range(6):
                self.panel(1,[s*.918,2.524,-3.725+k*1.49],.065,1.425,.03,.014,IVORY)
        for z in [-2.885,-1.13,1.505,2.922]:
            self.panel(1,[0,2.562,z],.75,.235,.078,.033,CREAM)
            for j in range(4):
                self.panel(1,[0,2.542,z-.065+.043*j],.565,.019,.009,.012,TEAL,2)


    def lounge(self):
        e=self.end
        h=self.region
        classic=h in ("jiu","dou","sen","feng","cen")
        coast=h in ("hai","ye","sha")
        winter=h in ("dun","pass","yan","lu")

        # Shallow light coves and transverse ceiling joints. The centre
        # stays above a standing adult throughout the vehicle.
        for s in (-1,1):
            self.panel(1,[.334*s,2.549,0],.059,2*e-.15,.019,.036,BRONZE)
            self.panel(1,[.334*s,2.527,0],.026,2*e-.189,.012,.013,CABIN)
        for z in np.linspace(-e+.473,e-.473,5):
            self.panel(1,[0,2.56,z],.609,.031,.014,.032,CREAM)
        for s in (-1,1):
            # One service panel above each windscreen. No invented stop IDs.
            if h=='feng' and s>0:continue
            z=s*(e+(.119 if s>0 else .041))
            for u in (-.574,.574):
                self.tube([u,2.468,z],[u,2.602,z],.025,BRONZE)
            self.panel(2,[0,2.38,z],1.587,.299,.076,.104,WOOD if classic else TEAL)
            self.panel(2,[0,2.38,z-s*.058],1.425,.225,.046,.029,DARK)
            for x in (-.599,.599):
                for j in (-1,0,1):
                    self.panel(2,[x,2.38+j*.038,z-s*.078],.121,.017,.008,.013,BRONZE)
            for x in (-.452,.452):
                self.tube([x,2.379,z-s*.078],[x,2.379,z-s*.086],.025,CABIN,12)
        # Reading lights, luggage rails and tie-downs stay clear of every
        # sliding leaf. Split sections at the entrance rather than bridging it.
        for s in (-1,1):
            bounds=[-e]+([p for pair in self.gates for p in pair] if s<0 else [])+[e]
            for a,b in zip(bounds[::2],bounds[1::2]):
                run=b-a-.28
                if run<.85:continue
                centre=(a+b)*.5
                if h=='lu':continue  # no furniture or straps in the antler zone
                if winter or h in ("wu","sen","cen"):
                    for x in (.743,.846,.949,1.052):
                        self.panel(1,[s*x,2.317,centre],.079,run,.034,.039,WOOD if not winter else TEAL)
                    self.tube([s*.697,2.393,a+.151],[s*.697,2.393,b-.151],.016,BRASS)
                    for k in [a+.18,b-.18]:
                        self.tube([s*.697,2.301,k],[s*.697,2.566,k],.015,BRONZE)
                        self.tube([s*.698,2.297,k],[s*1.107,2.297,k],.016,BRONZE)
                if coast or h in ("jiu","ying"):
                    for k in np.linspace(a+.281,b-.281,max(2,round(run/1.04))):
                        for j in range(4):
                            self.panel(0,[s*(1.015+.017*(j%2)),1.867,k+j*.039],.061,1.316,.025,.073,CREAM if j%2 else IVORY)
                        self.panel(0,[s*1.006,1.694,k+.06],.214,.082,.018,.123,BRONZE if classic else FABRIC)
                for k in np.linspace(a+.498,b-.498,max(1,round(run/1.125))):
                    self.panel(1,[s*.895,2.268 if winter or h in ("wu","sen","cen") else 2.492,k],.247,.301,.066,.052,BRONZE if classic else TEAL)
                    level=2.237 if winter or h in ("wu","sen","cen") else 2.461
                    self.tube([s*.917,level+.016,k],[s*.917,level-.022,k],.083,CABIN,14)
                    self.tube([s*.804,level+.01,k],[s*.804,level-.012,k],.019,TURN,8)
        for a,b in self.gates:
            # Recessed step markers and grab tabs on the jamb, not the glass.
            for z in (a+.057,b-.057):
                for j in range(2):
                    self.panel(1,[-1.016+.224*j,.233+j*.14,z],.087,.033,.012,.008,CABIN)
            for z in (a,b):
                for y in [1.045,1.872]:
                    self.tube([-.801,y,z],[-.801,y+.091,z],.027,TEAL,10)

    def build(self):
        self.wheels()
        self.flanks()
        self.since(self.roof,scale=self.end/END)
        self.since(self.ends,caps=True)
        self.inside()
        self.lounge()
        import terrain_tyres
        terrain_tyres.clear_wells(self)
        # Leave the running gear, door travel and seating pitch in metres.
        # Match only the bumper overhangs to the measured design envelope.
        for bank in self.groups:
            for p in {id(e[0]):e[0] for e in bank}.values():
                offset=np.sign(p[:,2])*HALF_BAY
                p[:,2]=offset+np.interp(p[:,2]-offset,[-4.265,-3.89,3.89,4.2615],[-4.20633459,-3.89,3.89,4.27753019])
        return self.groups, [[0,.505,-4.204-HALF_BAY],[0,.505,4.277+HALF_BAY]]
