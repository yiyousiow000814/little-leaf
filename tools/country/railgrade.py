"""Blend the landscape into the railway shoulders, leaving bridges and tunnels intact."""
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree

if __package__:
    from .rails import surveyed,within
else:
    from rails import surveyed,within


def configure(D):
    global _tree,_points,_edges,_edges2,_limit
    profile=[]
    windows=[]
    segments=[]
    for r in surveyed(Path(D)/'城外/全图'):
        s=np.linspace(0.,r.length,int(np.ceil(r.length/1.25))+1)
        windows.append(r.sample(s[::8])[:,:2])
        windows.append(r.sample([s[-1]])[:,:2])
        p=r.sample(s)
        mask=~within(.5*(s[1:]+s[:-1]),r.tunnels,.55)
        bridge=within(.5*(s[1:]+s[:-1]),r.bridges,1.4)
        profile.append(np.where(bridge[mask],.755,.565))
        segments.append(np.stack([p[:-1][mask],p[1:][mask]],axis=1))
    p=np.vstack(segments)
    _limit=np.concatenate(profile)
    _points=p[:,0]
    _edges=p[:,1]-_points
    _edges2=np.sum(_edges[:,:2]**2,axis=1)
    _tree=cKDTree(np.mean(p[:,:,:2],axis=1))
    return np.vstack(windows)


def grade(x,y,original):
    result=np.asarray(original,dtype=float).copy()
    where=np.column_stack([x,y])
    distance,index=_tree.query(where,distance_upper_bound=6.2)
    include=distance<6.2
    ids=index[include]
    delta=where[include]-_points[ids,:2]
    edge=_edges[ids,:2]
    ratio=np.clip((delta*edge).sum(axis=1)/_edges2[ids],0.,1.)
    offset=np.linalg.norm(delta-edge*ratio[:,None],axis=1)
    rail=_points[ids,2]+ratio*_edges[ids,2]
    blend=np.clip((5.8-offset)/3.2,0,1)
    # Flat 5.2 m formation, with a little ballast embedded in the soil.
    # Never create a ridge where the underlying survey is already lower.
    result[include]-=np.maximum(result[include]-rail+_limit[ids],0.)*blend*blend*(3.-2.*blend)
    return result
