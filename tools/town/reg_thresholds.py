"""Street-level entrance clearances after the road and station passes.

Probe the actual frontage chosen by the building pass. '_road' and '_surface'
extend beyond paving and are *not* evidence that a slab exists at the sill.
"""
from math import ceil
import json

import numpy as np
import shapely as sh

import reg_homes
import reg_track


def _surfaces(D,t):
    entries=[(p['material'],g) for p,g in t.paves]
    entries.extend(('platform',g) for g in reg_track.decks(D))
    entries.extend((p['kind'],g) for p,g in t.plots if p['kind'] in ('pier','quay','deck'))
    bridges=[g for p,g in t._rows('桥和隧道') if p['kind']=='bridge' and p['on']=='road']
    if bridges:
        lines=json.loads((D/'地图'/'道路高度.json').read_bytes())['道路']
        axes=[(sh.LineString(np.asarray(row['线形'])[:,:2]),row) for row in lines if len(row['线形'])>1]
        for g in bridges:
            road=min(axes,key=lambda pair:pair[0].distance(g.centroid))[1]
            entries.append(('bridge',g.buffer(road['宽']*.5+road['人行道宽'],cap_style='flat')))
    return entries,sh.STRtree([g for kind,g in entries])


def _obstacle(t,D,entries,tree,xy,floor):
    candidates=tree.query(sh.box(*xy.min(axis=0),*xy.max(axis=0)))
    top,kind=-np.inf,None
    for n in candidates:
        label,poly=entries[n]
        mask=sh.intersects_xy(poly,*xy.T)
        if not mask.any():
            continue
        x,y=xy[mask].T
        if label=='platform':
            h=reg_track.DATUM[D.name]
        elif label in ('pier','quay','deck'):
            from reg_port import _level
            h=_level(label,t,x,y).max()
        else:
            h=t.road(x,y).max()+(.12 if label=='人行道石板' else 0.)
            if label=='bridge' and h>floor+3.6:
                continue  # separate overhead structure
        if h>top:
            top,kind=float(h),label
    return top,kind


def _trim(t,f,width,h):
    # Include every grid corner that contributes to the sampled 0.8 m
    # landing. Blend only the shoulder outside it, and never lift a cut.
    x,y=t.bounds[:2]
    radius=ceil(width/2)+6
    i,j=int(f.x)-x,int(f.y)-y
    sl=np.s_[max(0,j-radius):j+radius+1,max(0,i-radius):i+radius+1]
    j,i=np.mgrid[sl]
    dx,dy=i+x-f.x,j+y-f.y
    u=np.maximum(0,np.abs(dx*f.c+dy*f.s)-width*.5)
    v=np.maximum(0,np.abs(dy*f.c-dx*f.s-.4)-.4)
    bed=t._bed[sl]
    weight=t._fade(np.hypot(u,v),1.42,3.1)
    bed-=np.maximum(0.,bed-h+.07)*weight


def fit(D,topo):
    """Return JSON-safe edits. Store effective building floor overrides in the
    same lookup used by regions.homes; the input survey and road stay intact."""
    t=topo
    if D.name!='雪山村庄':
        t.snow_floors={}
    levels={k:row for k,*row in json.loads((D/'地图'/'房子高度.json').read_bytes())['房子']}
    homes=list(t._rows('房子'))
    reg_homes.configure(D,t,homes,list(t._rows('小物件')))
    for k,z in {**getattr(t,'snow_floors',{}),**reg_homes.platforms}.items():
        levels[k][0]=z
    entries,tree=_surfaces(D,t)
    ground=t._surface==t._bed
    changes=[]
    for p,g in homes:
        if p['kind'] in ('footbridge','wheel','canopy'):
            continue
        k=p['id']
        info=reg_homes.frontage(p,g,levels)
        f=info['f']
        if not (t.bounds[0]<=f.x<=t.bounds[2] and t.bounds[1]<=f.y<=t.bounds[3]):
            continue
        w=info['width']
        u=np.linspace(-w*.5,w*.5,7)
        v=np.linspace(0.,.8,5)[:,None]
        xy=np.array(f.at(u,v)[:2]).reshape(2,-1).T
        before=float(t.ground(*xy.T).max())
        floor=float(levels[k][0])
        fixed,label=_obstacle(t,D,entries,tree,xy,floor)
        if fixed<=floor+.055 and before<=floor+.01:
            continue
        new=floor
        if fixed>floor+.055:
            new=round(fixed+.12,3)
            t.snow_floors[k]=new
        if before>new+.01:
            _trim(t,f,w,new)
        after=float(t.ground(*xy.T).max())
        changes.append(dict(id=k,xy=[round(f.x,3),round(f.y,3)],floor=floor,
             corrected=new,ground=round(before,3),after=round(after,3),
             surface=label if new>floor else 'terrain',survey_door=bool(p.get('door'))))
    t._surface[ground]=t._bed[ground]
    return changes
