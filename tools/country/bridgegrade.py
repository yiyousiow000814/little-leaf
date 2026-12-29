"""Only lower ground encroaching on the surveyed road bridge deck."""
from pathlib import Path
import json
import numpy as np
from scipy.spatial import cKDTree

def configure(D):
    global tree,a,b,d,w
    aa,bb,ww=[],[],[]
    for bridge in json.loads((Path(D)/"城外"/"全图"/"城外公路桥.json").read_bytes())["桥"]:
        start,end=bridge["两头"]
        nodes=[start]+[[x,y,h] for x,y,_,h,*_ in bridge["墩"]]+[end]
        for p,q in zip(nodes,nodes[1:]):
            length=np.linalg.norm(np.array(q)[:2]-p[:2])
            v=np.linspace(p,q,max(2,int(np.ceil(length/4))+1))
            aa.extend(v[:-1]);bb.extend(v[1:])
            ww.extend([bridge["宽"]*.5+bridge["人行道宽"]]*(len(v)-1))
    a,b,w=np.array(aa),np.array(bb),np.array(ww)
    d=b-a
    tree=cKDTree((a[:,:2]+b[:,:2])*.5)
    return tree.data.copy()

def grade(x,y,original):
    xy=np.column_stack([x,y])
    ret=np.array(original,dtype=float)
    gap,k=tree.query(xy,distance_upper_bound=19.)
    keep=np.flatnonzero(gap<19.)
    if not len(keep):return ret
    j=k[keep]
    delta=xy[keep]-a[j,:2]
    t=np.clip((delta*d[j,:2]).sum(axis=1)/np.maximum(.00001,(d[j,:2]**2).sum(axis=1)),0.,1.)
    dist=np.linalg.norm(delta-t[:,None]*d[j,:2],axis=1)
    profile=a[j,2]+t*d[j,2]
    blend=np.clip((dist-w[j]-.8)/8.,0.,1.)
    ret[keep]-=(1.-blend*blend*(3.-2.*blend))*np.maximum(0.,ret[keep]-profile+.21)
    return ret
