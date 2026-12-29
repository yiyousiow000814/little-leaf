"""Single centreline and cutting envelope shared by the terrain and road bakers."""
import json
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree

def configure(D):
    global xy, distance, tree, elevation, tunnel, nodes
    root = Path(D)/'城外'/'全图'
    road = json.loads((root/'高速.json').read_bytes())
    xy = np.asarray(road['中线'], dtype=float)
    distance = np.r_[0.,np.cumsum(np.linalg.norm(np.diff(xy,axis=0),axis=1))]
    elevation = np.array(road['每100米的路面高度'])
    tunnel = [(i['从'],i['到']) for i in road['分段'] if i['样子']=='隧道']
    nodes = np.unique(np.r_[distance,np.arange(0,distance[-1],5.)])
    tree = cKDTree(profile(nodes)[:,:2])
    return tree.data.copy()

def profile(s):
    # The last full sample is at 40,200 m. Its 3% grade continues to
    # the first surveyed point of the 9 m terminal link (road 2429).
    stations=np.arange(len(elevation))*100.
    levels=elevation
    if len(elevation)==403 and elevation[-1]==39.9 and 40278.<distance[-1]<40279.:
        stations=np.r_[stations,distance[-1]]
        levels=np.r_[elevation,42.3]
    z=np.interp(s,stations,levels)
    return np.column_stack([np.interp(s,distance,xy[:,0]),np.interp(s,distance,xy[:,1]),z])

def grade(x,y,original):
    pts=np.column_stack([x,y])
    gap,k=tree.query(pts,distance_upper_bound=29.)
    keep=np.flatnonzero(gap<29.)
    result=np.asarray(original,dtype=float).copy()
    if not len(keep):return result
    best=np.full(len(keep),np.inf)
    arc=np.zeros(len(keep))
    for offset in [-1,0]:
        j=np.clip(k[keep]+offset,0,len(nodes)-2)
        p=tree.data[j]
        axis=tree.data[j+1]-p
        length=nodes[j+1]-nodes[j]
        axis/=length[:,None]
        delta=pts[keep]-p
        u=np.clip((axis*delta).sum(axis=1),0,length)
        d=np.linalg.norm(delta-u[:,None]*axis,axis=1)
        arc=np.where(d<best,nodes[j]+u,arc)
        best=np.minimum(best,d)
    deck=profile(arc)[:,2]
    blend=np.clip((best-14.)/14.,0.,1.)
    blend=blend*blend*(3.-2.*blend)
    for lo,hi in tunnel:
        blend[(arc>=lo+5.)&(arc<=hi-5.)]=1.
    result[keep]-=(1.-blend)*np.maximum(0.,result[keep]-deck+.29)
    return result
