"""Check that retained internal braces are covered by hedge foliage."""
from pathlib import Path
import struct
import zlib

import numpy as np


def block(f):
    n, m = struct.unpack("<II", f.read(8))
    raw = zlib.decompress(f.read(m))
    assert len(raw)==n
    return np.frombuffer(raw, "<f4")


def canopy(xz,tri):
    a,b,c=np.moveaxis(tri,1,0)
    u=(b-a)[:,[0,2]]
    v=(c-a)[:,[0,2]]
    w=xz-a[:,[0,2]]
    def cross(x,y):
        return x[:,0]*y[:,1]-x[:,1]*y[:,0]
    den=cross(u,v)
    den[abs(den)<1e-10]=np.nan
    U=cross(w,v)/den
    V=cross(u,w)/den
    valid=(U>=-1e-6)&(V>=-1e-6)&(U+V<1.000001)
    return np.max((a[:,1]+U*(b[:,1]-a[:,1])+V*(c[:,1]-a[:,1]))[valid],initial=-1)


def visible_ribs(tri,pts,eye):
    # Project from the two original 1.7 m cameras, including the side of each rib.
    a,b,c=np.moveaxis(tri,1,0)
    e1,e2=b-a,c-a
    delta=eye-a
    cr=np.cross(delta,e1)
    num=(e2*cr).sum(1)
    for j in range(0,len(pts),96):
        rays=pts[j:j+96,None,:]-eye
        cross=np.cross(rays,e2)
        den=np.sum(e1*cross,axis=-1)
        den[abs(den)<1e-10]=np.nan
        u=np.sum(delta*cross,axis=-1)/den
        v=rays[:,0]@cr.T/den
        t=num/den
        blocked=(u>=0)&(v>=0)&(u+v<=1)&(t>0)&(t<1)
        if not blocked.any(1).all():return True
    return False


with Path("game/terrain/places/luoyu_hedge.bin").open("rb") as stream:
    for uid,count in [(12311,16),(12313,10)]:
        stream.read(40)
        xyz=block(stream).reshape(-1,3,3)
        block(stream)
        col=block(stream).reshape(-1,3,4)
        mask=np.all(np.abs(col[:,0,:3]*255-[86,117,51])<.004,axis=1)
        out=[]
        points=[]
        for triangle in xyz[mask]:
            ends=triangle[triangle[:,1].argsort()[1:]]
            if np.ptp(ends[:,1])>.45:continue
            points.extend(np.linspace(*ends,161)[1:-1])
            for p in np.linspace(*ends,81)[1:-1]:
                out.append(canopy(p[[0,2]],xyz[~mask])-p[1])
        print(uid,len(out),"samples, lowest canopy over brace %.2f mm"%(min(out)*1000))
        assert len(out)==count*79 and min(out)>0
        eye=[6521.2155,76.77,7108.3712] if uid==12311 else [6500.004,78.81,7072.8762]
        assert not visible_ribs(xyz[~mask],np.asarray(points),np.asarray(eye))
        print(uid,len(points),"rays, all ribs covered")
