"""Regional bus tyres. Build in axle space before the body width adjustment."""
from math import cos, sin, tau

import numpy as np

from maple_shuttle import X, Y, Z, STEEL, BRONZE, SHADE, WOOD, LINING, axis_vec, join, swatch

CASING = swatch("242730", 3)
SAND = swatch("524940", 3)
WINTER = swatch("343b46", 3)
ROCK = swatch("403936", 3)
IRON = swatch("505964", 4)
BAND = swatch("afb6b8", 4)
LINK = swatch("919dac", 4)
LINER = swatch("17212b", 3)


def radial(t):
    return Y*cos(t)+Z*sin(t)


def tread(bus,hub,side,width,radius,winter,sand):
    # Stagger left/right shoulders. The wider sand tread has a shallower
    # swept pattern and rounded shoulder; winter blocks have two narrow ribs.
    rubber=WINTER if winter else SAND if sand else ROCK
    count=40 if winter else 32 if sand else 28
    step=tau/count
    depth=.009 if sand else .016
    # Phase a full-height block at the contact patch.
    sweep=.21 if sand else .35
    half=.385 if sand else .348
    phase=.86*half-(.93*.038+.07*.49)*sweep
    points=[]
    normals=[]
    indices=[]
    for i in range(count):
        for s in [-1,1]:
            t=(i+.31*(s>0)+phase)*step
            for lo,hi in [(.038,.49),(.552,1.)]:
                angle=t+(.17*step if lo>.5 else 0.)
                length=step*half
                def corner(u,d):
                    a=angle+d+u*step*sweep
                    return hub+X*(s*width*u)+radial(a)*(radius-.003*max(0,u-.6)/.4)
                # A shallow chamfer catches the light along the block edge.
                face=np.array([corner(lo,-length),corner(hi,-length),
                               corner(hi,length),corner(lo,length)])
                n=radial(angle+.15*step)
                mid=face.mean(0)
                outer=mid+.86*(face-mid)
                for j in range(4):
                    ring=axis_vec((outer[j]-hub)*[0,1,1])
                    outer[j,1:]=hub[1:]+ring[1:]*(radius-(.003 if hi==1. and j in (1,2) else 0.))
                lower=face-depth*n
                start=len(points)
                corners=axis_vec(face-mid)
                points.extend([*lower,*(face-.003*n),*outer])
                normals.extend([*corners,*axis_vec(corners+.45*n),*axis_vec(n+.16*corners)])
                indices.extend(block+start)
    bus.add(points,indices,normals,rubber)


block=np.vstack((join(4),join(4)+4,[[8,9,10],[10,11,8]]))


def cable(bus,path,normal,paint):
    # Share rings through the shoulders, including the bend onto the sidewall.
    directions=axis_vec(np.diff(path,axis=0))
    tangent=axis_vec(np.vstack((directions[0],directions[:-1]+directions[1:],directions[-1])))
    u=axis_vec(np.cross(tangent,normal))
    v=np.cross(tangent,u)
    a=np.arange(8)[:,None]*tau/8
    n=u[:,None,:]*np.cos(a)+v[:,None,:]*np.sin(a)
    vertices=np.array(path)[:,None,:]+.008*n
    idx=np.vstack([join(8)+8*i for i in range(len(path)-1)])
    bus.add(vertices.reshape(-1,3),idx,n.reshape(-1,3),paint)


def chains(bus,hub,side):
    # Two retaining cables joined by ten continuous diamond runs. Anchor
    # both ends to the sidewalls, keeping all hardware on the rolling joint.
    axis=X*side
    for s in (-1,1):
        section=[(.149+.007*cos(t),.365+.007*sin(t)) for t in np.linspace(0,tau,9)]
        bus.profile(hub,0,[(s*x,r) for x,r in (section[::-1] if s>0 else section)],LINK,60)
    step=tau/10
    for j in range(10):
        t=j*step
        for s in (-1,1):
            def point(x,r,dt=0.):
                return hub+axis*x*s+radial(t+dt*step)*r
            a=point(.154,.365)
            b=point(.15,.402)
            c=point(.106,.444)
            cable(bus,[a,b,c],radial(t+tau/4),BAND)
            # Cross the entire tread in one run to the opposite sidewall.
            if s>0:
                for sign in (-1,1):
                    half=[point(.106*(1-k/4),[.444,.448,.450,.450,.450][k],sign*.125*k)
                          for k in range(5)]
                    path=half+[p-2*axis*np.dot(p-hub,axis) for p in half[-2::-1]]
                    cable(bus,path,radial(t+sign*.25*step),LINK)
                    bus.tube(c-.011*axis,c+.011*axis,.011,BAND,8)
                # Crimp and swivel at the tensioner, outside face only.
                bus.tube(a-.012*axis,a+.012*axis,.017,BRONZE,10)
                bus.tube(a+.012*axis,a+.016*axis,.008,IRON,8)


def wheels(bus):
    winter=bus.region in ('dun','pass')
    sand=bus.region=='sha'
    for i,(x,r,z) in enumerate(bus.axles,1):
        chained=winter and i==1
        outer=r-.015 if chained else r
        w=.17 if sand else .144 if winter else .158
        depth=.009 if sand else .016
        for side in (-1,1):
            bus.joint=(i,side)
            hub=np.array([side*x,r,z])
            axis=X*side
            bus.profile(hub,0,[(-w+.015,0),(-w,.376),(-w+.007,outer-.041),
                          (-w+.028,outer-depth+.001),(w-.028,outer-depth+.001),
                          (w-.007,outer-.041),(w,.376),(w-.004,.323),(w-.021,.29)],CASING,64)
            tread(bus,hub,side,w-.022,outer,winter,sand)
            if chained:chains(bus,hub,side)
            # Recessed hub, a rolled lip and eight captive wheel nuts.
            bus.profile(hub,0,[(w-.013,.312),(w+.002,.306),(w+.004,.292),
                          (w-.015,.281),(w-.034,.238),(w-.035,0)],BAND,48)
            bus.profile(hub,0,[(w-.032,.235),(w-.026,.218),(w-.025,.125)],IRON,48)
            bus.profile(hub,0,[(w-.033,.144),(w-.003,.131),(w+.004,.107),
                          (w+.004,.092),(w-.005,.088),(w-.005,0)],SHADE,40)
            bus.profile(hub,0,[(w,.108),(w+.007,.104),(w+.007,.097),(w,.094)],STEEL,40)
            for a in np.arange(8)*tau/8:
                p=hub+.182*radial(a)
                bus.tube(p+axis*(w-.026),p+axis*(w-.003),.021,STEEL,6)
                p=hub+.255*radial(a+tau/16)
                bus.tube(p+axis*(w-.032),p+axis*(w-.017),.018,IRON,10)
    bus.joint=(0,0)


def clear_wells(bus):
    # Split the deck, side lining and seat bases at the wheel housings.
    # Retain the outer shell, the door leaves and all axle geometry.
    shells=[]
    for _,_,z in bus.axles:
        for s in (-1,1):
            shells.append((s,z))
    fixed=[]
    for p,n,q,rgb,k,b,joint in bus.groups[0]:
        if joint==(0,0) and p[:,1].min()<.951 and np.abs(p[:,0]).max()>.725 and np.abs(p[:,0]).min()<1.153:
            for s,z in shells:
                if not len(q):break
                if (p[:,0]*s).max()<=.725 or p[:,2].min()>=z+.497 or p[:,2].max()<=z-.497:continue
                p,n,q=outside(p,n,q,s,z)
        if len(q):fixed.append((p,n,q,rgb,k,b,joint))
    bus.groups[0]=fixed
    for s,z in shells:
        bus.panel(0,[s*.724,.625,z],1.012,.665,.014,.014,LINER)
        for a in (-1,1):
            bus.panel(2,[s*.935,.632,z+a*.498],.43,.652,.009,.012,LINER)
        bus.panel(1,[s*.935,.952,z],.43,1.002,.009,.01,LINER)
        # A kick panel faces the cabin only. Keep the black inner shell on
        # the tyre side and stop the trim below the seat pan.
        bus.panel(0,[s*.708,.739,z],1.023,.41,.057,.022,LINING,5,.007)
        bus.panel(0,[s*.696,.903,z],.973,.043,.019,.012,WOOD)
        for y in (.597,.631,.665):
            bus.panel(0,[s*.695,y,z],.754,.012,.006,.008,BRONZE,2)


def outside(p,n,q,s,z):
    # Clip a triangle against the four planes of the open wheel well.
    # Positions and smooth normals share each cut parameter.
    triangles=[]
    for tri in np.column_stack((p,n))[q]:
        poly=list(tri)
        for axis,sign,edge in ((0,s,.725),(1,-1,-.951),(2,1,z-.497),(2,-1,-z-.497)):
            if not poly:break
            keep=[]
            rest=[]
            a=poly[-1]
            da=sign*a[axis]-edge
            for v in poly:
                dv=sign*v[axis]-edge
                if (da>0)!=(dv>0):
                    cross=a+(v-a)*(da/(da-dv))
                    rest.append(cross)
                    keep.append(cross)
                (rest if dv>0 else keep).append(v)
                a,da=v,dv
            triangles.extend((keep[0],keep[j],keep[j+1]) for j in range(1,len(keep)-1))
            poly=rest
    if not triangles:return p,n,q[:0]
    v=np.asarray(triangles).reshape(-1,6)
    q=np.arange(len(v)).reshape(-1,3)
    a,b,c=v[q,:3].transpose(1,0,2)
    return v[:,:3],axis_vec(v[:,3:]),q[np.linalg.norm(np.cross(b-a,c-a),axis=1)>1.e-10]
