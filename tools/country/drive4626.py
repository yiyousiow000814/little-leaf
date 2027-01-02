"""#740 4e1b9fef snow 4626. Restore the bay instead of using the loading zone."""
import struct
import numpy as np
from scipy.ndimage import map_coordinates
from entry_corridor import GAME,PLACES,dw,encode
from crane_flights import trim
from places import read

A=-.4986
C,S=np.cos(A),np.sin(A)
O=np.array([11543.10,2953.50])
ROT=np.array([[C,-S],[S,C]])
SLOPE=np.array([.0174,-.0098])
FRAME=[0,O[0],338.,O[1],C,S]
ops={}


def packet(file,idx):
    addr=f'town/snow/{file}00.bin',idx
    with (GAME/addr[0]).open('rb') as f:
        f.seek(idx)
        data=np.concatenate([np.frombuffer(dw.packet(f),'<f4').reshape(-1,3,n)
                             for n in (3,3,4)],axis=2)
        assert not dw.packet(f)
    return addr,data


def plane(u,t):
    return 338.83+np.array([u,t])@ROT.T@SLOPE


def unproject(u,t,y):
    x,z=O+np.array([u,t])@ROT.T
    return np.array([x,y,z])


def patch(addr,cut,extra):
    spans=np.flatnonzero(np.diff(np.r_[0,cut.astype(int),0])).tolist()
    ops[addr]=spans,[(-1,np.array(extra,dtype='<f4'))] if len(extra) else []


def face(out,pts,color):
    a,b,c,d=pts
    # Godot surfaces use clockwise winding from outside.
    n=np.cross(c-a,b-a)
    n/=np.linalg.norm(n)
    tint=[int(color[i:i+2],16)/255 for i in (0,2,4)]
    for poly in [(a,b,c),(a,c,d)]:
        out.append([[*v,*n,*tint,1.] for v in poly])


def quad(out,u,v,l,r,z,color):
    face(out,[unproject(x,t,z(x,t)) for x,t in [(u,l),(v,l),(v,r),(u,r)]],color)


def wall(out,u,v,l,r,h,j,col):
    pts=[unproject(x,t,y) for y in [h,j] for x,t in [(u,l),(v,l),(v,r),(u,r)]]
    for inds in [(4,5,6,7),(0,3,2,1),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]:
        face(out,[pts[i] for i in inds],col)


def bank():
    root=GAME/'terrain'
    with (root/'atlas/full.bin').open('rb') as f:
        grid=read(f).reshape(2934,4668)
    key='15_3.bin'
    with (root/'atlas'/key).open('rb') as f:
        lift=read(f).reshape(-1)
    records=[]
    for x in range(11536,11551):
        for z in range(2946,2963):
            u,t=(np.array([x,z])-O)@ROT
            if not (-4.9<u<4.8 and abs(t)<3.9):continue
            n=(z-2307)*769+x-11523
            base=map_coordinates(grid,[[(z-3)/6],[(x-3)/6]],order=1)[0]
            original=base+lift[n]
            depth=max(0.,u-3.12,abs(t)-2.12,-4.-u)
            floor=plane(u,t)-.08
            target=floor+(max(0.,original-floor))*min(1.,depth/1.27)**2
            if target<original:
                records.append((n,target-base))
    print('snow ground points',len(records))
    (PLACES/'snow4626.bin').write_bytes(struct.pack('<16sI',key.encode(),len(records))
                                      +np.array(records,dtype='<u4,<f4').tobytes())


def vehicle():
    addr,d=packet('town_traffic',2946341)
    xz=d[:,:,[0,2]]-[11540.7,2964.9]
    local=xz@ROT
    mask=(np.abs(local)<[1.45,2.8]).all((1,2))
    assert mask.sum()==1020
    xyz=d[mask,:,:3].reshape(-1,3).astype(float)
    lateral,along=local[mask].reshape(-1,2).T
    # Fit the old four contact points, then untwist the street camber.
    wheels=[]
    for p in [1,-1]:
        for q in [1,-1]:
            wheels.append(np.argmin(np.where((lateral*p>0)&(along*q>0),xyz[:,1],1e9)))
    fn=np.linalg.lstsq(np.column_stack([lateral,along,np.ones(len(xyz))])[wheels],xyz[wheels,1],rcond=None)[0]
    # Rebuild orthonormal car frames, preserving every wheel/body dimension.
    def basis(lat,fwd):
        y=np.cross(lat,fwd)
        y/=np.linalg.norm(y)
        fwd/=np.linalg.norm(fwd)
        return np.stack([np.cross(fwd,y),y,fwd],axis=1)
    before=basis(np.array([C,fn[0],S]),np.array([-S,fn[1],C]))
    after=basis(np.array([-S,ROT[:,1]@SLOPE,C]),np.array([-C,-ROT[:,0]@SLOPE,-S]))
    rot=before@after.T
    pts=(xyz-[11540.7,fn[2],2964.9])@rot+[O[0],338.83,O[1]]
    errs=pts[:,1]-338.83-(pts[:,::2]-O)@SLOPE
    pts[:,1]-=errs.min()
    print('wheel offsets',np.round(errs[wheels]-errs.min(),5))
    q=d[mask].copy()
    q[:,:,:3]=pts.reshape(-1,3,3)
    q[:,:,3:6]=q[:,:,3:6]@rot
    patch(addr,mask,q)


# The house and gate have a different local axis from the vehicle bay.
DOOR=[0,11548.8454,340.27,2959.2822,.4531,.8915]

def door_paving(out):
    # Stair-free entry from the existing apron down to the kerb.
    def at(x,d,h):
        return np.array([DOOR[1]+x*.4531-d*.8915,h,DOOR[3]+x*.8915+d*.4531])
    def deck(l,r,y0,y1,c):
        # Project local X to viewer right and depth out into the street.
        t=.72
        def p(x,d,y):
            return at(x,d,y+.048*x*(d/5.83))
        face(out,[p(-t,l,y0),p(t,l,y0),p(t,r,y1),p(-t,r,y1)],c)
        for x in [-t,t]:
            side=[p(x,l,y0),p(x,r,y1),p(x,r,y1-.84),p(x,l,y0-.84)]
            face(out,side if x<0 else side[::-1],'777369')
    deck(1.82,2.21,340.24,340.23,'ac9e8d')
    deck(2.21,5.82,340.23,339.37,'b5a99a')
    # End rail support. The post opposite already exists beside x=-0.66.
    for x in [.79]:
        y=339.35
        a=[at(i,d,h) for h in [y,y+1.18] for i,d in
            [(x-.07,5.49),(x+.07,5.49),(x+.07,5.67),(x-.07,5.67)]]
        for inds in [(4,5,6,7),(0,3,2,1),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]:
            face(out,[a[i] for i in inds],'735345')


def paving():
    for name,idx in [('earth',849122),('earth',6949565),('streets',2280945),('streets',6272116),('streets',8730568)]:
        addr,d=packet(name,idx)
        cut,parts=trim(d,FRAME,[((-4.17,-1.68,-1.),(2.71,1.68,2.9))])
        out=list(parts)
        if idx==6949565:
            other,pieces=trim(d,DOOR,[((-.66,-6.11,-1.9),(.78,-4.55,1.2))])
            assert not (cut&other).any()
            cut|=other
            out.extend(pieces)
        if idx==6272116:
            door_paving(out)
            # Slightly raised sawn stone courses, 15.4% driveway transition.
            ramp=lambda x,t:plane(-3.02,t)+(-3.02-x)*.154
            quad(out,-4.17,-3.02,-1.68,1.68,ramp,'958e84')
            quad(out,-3.02,2.71,-1.68,1.68,plane,'a89e8f')
            for l,r,grade in [(-4.17,-3.02,ramp),(-3.02,2.71,plane)]:
                for t in (-1.68,1.68):
                    p=unproject(l,t,grade(l,t))
                    q=unproject(r,t,grade(r,t))
                    down=np.array([0.,.55,0.])
                    side=[p,q,q-down,p-down]
                    face(out,side if t>0 else side[::-1],'7c7469')
        if idx==2280945:
            # Retain the cut on the uphill edge, capped just above the snow.
            wall(out,2.68,3.55,-1.7,1.7,338.5,341.38,'978d84')
            wall(out,2.65,3.57,-1.73,1.73,341.38,341.49,'dddcd9')
        if idx==849122:
            # Two open wooden gate leaves folded against the inside fence.
            for sign in [-1,1]:
                t=sign*1.56
                # Hinge post and two fixed corner straps.
                wall(out,-3.49,-3.35,t-.072,t+.072,338.56,340.15,'624636')
                for y in [339.16,339.85]:
                    wall(out,-3.45,-3.28,t-.066,t+.066,y,y+.058,'404449')
                for u in [-1.98]:
                    wall(out,u-.052,u+.052,t-.055,t+.055,339.00,340.06,'684936')
                for i in range(-1,6):
                    y=339.13+i*.129
                    wall(out,-3.35,-2.02,t-.034,t+.034,y,y+.105,'836044')
                for y in [339.10,339.85]:
                    wall(out,-3.42,-1.98,t-.043,t+.043,y,y+.072,'583e34')
        patch(addr,cut,out)
    for idx in [962998,2734716]:
        addr,d=packet('yards',idx)
        cut,parts=trim(d,DOOR,[((-.58,-5.74,-1.3),(.78,-5.42,1.1))])
        assert cut.any()
        patch(addr,cut,parts)
    (PLACES/'drive4626.bin').write_bytes(encode([],ops))


if __name__=='__main__':
    bank()
    vehicle()
    paving()
