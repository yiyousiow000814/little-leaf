"""Two surveyed 60 cm hedge runs, inside the original gates. Run at repo root."""
from pathlib import Path
import hashlib
import json
import struct
import zlib

import numpy as np
from scipy.interpolate import CubicSpline

ROOT = Path("game")
SOURCE = "wheat/luoyu/village.bin"
HERE = Path("game/terrain/places")
# The quarter-turn at 12313 has two legs. Keep both inside ends buried.
CUTS = {
    12311: [[139140,139253,139366,139479,139592,139686,139780,139874,139968]],
    12313: [[146312,146444,146576,146708],[146708,146802,146896]],
}
UP = np.array([0.,1.,0.])


def unit(x):
    return x / np.linalg.norm(x,axis=-1,keepdims=True)


def block(fp):
    n,m=struct.unpack("<II",fp.read(8))
    b=zlib.decompress(fp.read(m))
    assert len(b)==n
    return b


def trim(uid, spans, leg, src, door):
    # The original hidden support rails encode the central axis and the actual
    # root elevation at each joint, including the slope across the doorstep.
    rails=[src[j-4:j,:,:3] for j in spans[1:]]
    centres=[(r[0,0]+r[2,0])/2 for r in rails]
    centres.append((rails[-1][0,1]+rails[-1][2,1])/2)
    centres=np.array(centres,dtype=float)+UP*.05
    lengths=np.linalg.norm(np.diff(centres[:,[0,2]],axis=0),axis=1)
    knots=np.r_[0,np.cumsum(lengths)]
    s=np.unique(np.r_[knots,np.arange(.102,knots[-1]-.04,.102)])
    s=s[np.r_[True,np.diff(s)>.014]]
    path=CubicSpline(knots,centres,axis=0)
    base=path(s)
    side=unit(np.cross(path(s,1),UP))
    along=unit(np.cross(UP,side))
    # Rounded shoulders on the trimmed hedge, gently lowered along the sightline.
    # 12313 turns out from the reveal, and is clipped around the exposed bend.
    d=(base-door)[:,[0,2]]
    if uid==12311:
        cut=.042*np.exp(-np.sum(d*d,axis=1)/2.9)
    else:
        edge=knots[-1]-s if leg==0 else s
        cut=.026*np.exp(-edge**2/.23)
    crown=1.174-cut+.010*np.sin(3.6*s)+.007*np.cos(6.7*s)
    outline=np.array([[-.237,-.155],[-.286,.31],[-.29,.69],[-.282,.89],
        [-.267,.97],[-.242,1.033],[-.208,1.087],[-.15,1.134],
        [-.079,1.166],[0.,1.174],[.079,1.166],[.15,1.134],[.208,1.087],
        [.242,1.033],[.267,.97],[.282,.89],[.29,.69],[.286,.31],[.237,-.155]])
    # Leave enough material around the braces even where the centre is lower.
    outline[4:8,1]+=[.025,.043,.023,.004]
    outline[11:15,1]+=[.004,.023,.043,.025]
    outline[[5,13],0]*=1.044
    a,h=outline.T
    edge=np.sin(s[:,None]*5.76+a*5.8+h*1.35)
    tuft=np.cos(s[:,None]*10.15-a*8.7+h*4.1)
    u=a*(1.+.011*edge+.007*tuft)
    y=h+(crown[:,None]-1.174)*np.clip((h-.83)/.34,0,1)**2+.006*edge+.003*tuft
    # Clusters of shoots press against one another, mostly on the lit side.
    # Keep their relief in the continuous surface to avoid freestanding flecks.
    land=np.clip((h-.55)/.55,0.,1.)
    t=s[:,None]
    q=a+h*.64
    group=np.sin(11.4*t-6.7*q+np.sin(3*t))+np.cos(7*t+12*q)
    tuft=np.sin(20*t+22*q+np.sin(t*8.73)) * np.cos(9*t-17*q)
    ridges=1.-abs(np.sin(14*t-11*q+np.cos(t*9+6*q)) * np.sin(10*t+14*q))
    y+=land*(.020*group+.023*tuft+.016*(ridges-.6))
    u+=np.sign(a)*.014*group*np.clip((h-.43)/.42,0,1)*np.clip((1.18-h)/.145,0,1)
    # Maintain a continuous shoulder over the existing 105 cm support rails.
    for i in [5,13]:
        y[:,i]=np.maximum(y[:,i],1.071+.006*tuft[:,i])
        u[:,i]=np.sign(a[i])*np.maximum(abs(u[:,i]),.255)
    y[:,6:13]=np.maximum(y[:,6:13],1.083+.007*tuft[:,6:13])
    P=base[:,None,:]+u[:,:,None]*side[:,None,:]+y[:,:,None]*UP
    if uid==12311:
        # The last rail ends at the lane step. Turn the upper edge inward
        # without moving the ends of the rails or extending into the walk.
        r=np.clip((s-s[-1]+.30)/.30,0.,1.)**2
        drop=np.clip((y-1.06)/.14,0.,1.)
        crown_bevel=.070*drop**1.5+.02*np.clip((abs(u)-.247)/.06,0,1)
        P-=along[:,None,:]*(r[:,None]*crown_bevel)[:,:,None]
    N=unit(np.cross(np.gradient(P,axis=1),np.gradient(P,axis=0)))
    N=unit(N+UP*.42)
    tint=np.clip(.02+.83*y+.09*N[:,:,1]+.024*edge+.012*tuft,0,1)
    C=([75,96,44]+tint[:,:,None]*np.array([53,51,21]))
    C*=1.+(.03*group+.08*tuft+.125*(ridges-.5))[:,:,None]
    C=np.concatenate((C/255.,np.ones((*C.shape[:2],1))),axis=2)
    buf=np.concatenate((P,N,C),axis=-1)
    shell=np.stack((buf[:-1,:-1],buf[1:,:-1],buf[1:,1:],buf[:-1,1:]),axis=2)
    mesh=[shell[:,:,[0,1,2]].reshape(-1,3,10),shell[:,:,[0,2,3]].reshape(-1,3,10)]
    # Seal only the exposed ends. No crosswise fans at internal joints.
    for i,sign in ((0,-1),(-1,1)):
        cap=buf[i].copy()
        cap[:,3:6]=unit(cap[:,3:6]*.54+along[i]*sign+UP*.29)
        ends=np.stack([np.repeat(cap[:1],len(cap)-2,axis=0),cap[1:-1],cap[2:]],axis=1)
        mesh.append(ends if i==0 else ends[:,::-1])
    # Rails must remain identical, including winding and their original tags.
    mesh.extend(src[j-4:j] for j in spans[1:])
    result=np.concatenate(mesh).astype("<f4")
    assert np.isfinite(result).all()
    print(uid,leg,"%.2f m"%s[-1],len(result),"faces")
    return result


def bake():
    with (ROOT/SOURCE).open("rb") as f:
        f.seek(10429184)
        src=np.concatenate([np.frombuffer(block(f),"<f4").reshape(-1,3,n) for n in (3,3,4)],axis=2)
    assert len(src)==622386
    with (HERE/"passage.bin").open("rb") as f:
        _,bank=json.loads(f.read(int.from_bytes(f.read(4),"little")))
        assert bank[SOURCE]==[10429184,321628]
        f.seek(bank[SOURCE][1],1)
        info=np.frombuffer(block(f),"<i4",8)
        assert info.tolist()==[7,-1,69,-2,84213,84326,84409,84413]
    doors=json.loads((ROOT/SOURCE).with_suffix(".json").read_bytes())["entries"]
    with (HERE/"luoyu_hedge.bin").open("wb") as stream:
        for uid,runs in CUTS.items():
            door=np.array(doors[str(uid)][0][:3])
            lo,hi=runs[0][0],runs[-1][-1]
            raw=src[lo:hi,:,:3].copy().tobytes()
            # The street's existing passage cut removes 117 triangles earlier.
            stream.write(struct.pack("<II",lo-117,hi-117)+hashlib.sha256(raw).digest())
            clipped=np.concatenate([trim(uid,r,j,src,door) for j,r in enumerate(runs)])
            for channel in (clipped[:,:,:3],clipped[:,:,3:6],clipped[:,:,6:]):
                packed=channel.tobytes()
                packet=zlib.compress(packed,9)
                stream.write(struct.pack("<II",len(packed),len(packet))+packet)


if __name__=="__main__":
    bake()
