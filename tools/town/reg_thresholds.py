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


def _obstacle(t,D,entries,tree,xy,depth,floor):
    candidates=tree.query(sh.box(*xy.min(axis=0),*xy.max(axis=0)))
    top,kind=-np.inf,None
    for n in candidates:
        label,poly=entries[n]
        mask=sh.intersects_xy(poly,*xy.T)
        if not mask.any():
            continue
        x,y=xy[mask].T
        if label=='platform':
            levels=np.full(len(x),reg_track.DATUM[D.name])
        elif label in ('pier','quay','deck'):
            from reg_port import _level
            levels=_level(label,t,x,y)
        else:
            levels=t.road(x,y)+(.12 if label=='人行道石板' else 0.)
            if label=='bridge' and levels.min()>floor+3.6:
                continue  # separate overhead structure
        # Outside the landing, allow a short run of steps (1:2) when there
        # is room. A step cannot span a several-metre retaining wall.
        high=levels>floor+.055+np.maximum(0.,depth[mask]-.8)*.5
        if not high.any():
            continue
        h=levels[high].max()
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
    original=t._bed.copy()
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
        v=np.linspace(0.,1.8,10)[:,None]
        xy=np.array(f.at(u,v)[:2]).reshape(2,-1).T
        depth=np.repeat(v,len(u))
        landing=xy[depth<=.8]
        before=float(t.ground(*landing.T).max())
        floor=float(levels[k][0])
        fixed,label=_obstacle(t,D,entries,tree,xy,depth,floor)
        if fixed<=floor+.055 and before<=floor+.01:
            continue
        new=floor
        if fixed>floor+.055:
            new=round(fixed+.12,3)
            t.snow_floors[k]=new
        if before>new+.01:
            _trim(t,f,w,new)
        after=float(t.ground(*landing.T).max())
        changes.append(dict(id=k,xy=[round(f.x,3),round(f.y,3)],floor=floor,
             corrected=new,ground=round(before,3),after=round(after,3),
             surface=label if new>floor else 'terrain',survey_door=bool(p.get('door'))))
    # Remove the interpolated road halo under garden paths and thresholds.
    # The solid pavement and bridge decks still use their original levels.
    j,i=np.nonzero(t._bed<original)
    if len(i):
        on_slab=np.zeros(len(j),bool)
        hits,_=tree.query(sh.points(i+t.bounds[0],j+t.bounds[1]),predicate='intersects')
        on_slab[hits]=True
        key=j[~on_slab],i[~on_slab]
        t._surface[key]=t._bed[key]
    _terraces(t,homes,changes,entries)
    return changes


def _terraces(t,homes,changes,entries):
    # Carry large sill corrections through the footprint. Blend in the yard,
    # preserving surveyed road/rail beds and neighbours' original foundations.
    from scipy.ndimage import distance_transform_edt as edt, gaussian_filter
    import town_traffic
    x,y=t.bounds[:2]
    raised={r['id']:r['corrected'] for r in changes if r['corrected']-r['floor']>.65}
    drives=[g for p,g in t.plots if p['kind'].startswith('dv') and not g.is_empty]
    tree=sh.STRtree(drives)
    vehicles=[g for p,g in t._rows('小物件') if p['kind'] in town_traffic.CARS]
    if not raised and not vehicles:return
    protect=[g for _,g in entries]
    protect.extend(g for p,g in t.plots if p['kind'] in ('water','ice','platform'))
    protect.extend(g for p,g in t._rows('道路') if p['kind']=='steps')
    guard=edt(t._mask((g,1) for g in protect)==0)
    fixed=edt(t._mask((g,1) for p,g in homes if p['id'] not in raised)==0)
    free=(1-t._fade(fixed,1.,4.))*(guard>1.45)
    free[(t._bed<0.)|(t._mask([(t.wet,1)])>0)]=0
    old=t._bed.copy()
    if raised:
        rows=[(g,raised[p['id']]-.21) for p,g in homes if p['id'] in raised]
        ids=t._mask((g,k) for k,(g,h) in enumerate(rows,1))
        dist,near=edt(ids==0,return_indices=True)
        pad=np.asarray([0.]+[h for g,h in rows],np.float32)[ids[tuple(near)]]
        pad+=(gaussian_filter(pad,2.)-pad)*(1-t._fade(dist,.6,4.))
        t._bed+=np.maximum(0.,pad-t._bed)*t._fade(dist,1.36,12.)*free
    # Grade only steep private bays. Use the end at the sidewalk as datum.
    t.bay_changes=[]
    for g in vehicles:
        hits=tree.query(g,predicate='intersects')
        if not len(hits):continue
        drive=drives[hits[0]]
        if drive.area>110:continue
        a,b,c,d=drive.bounds
        sl=np.s_[max(0,int(b)-y-5):int(d)-y+6,max(0,int(a)-x-5):int(c)-x+6]
        j,i=np.mgrid[sl]
        points=sh.points(i+x,j+y)
        dist=sh.distance(drive,points)
        bay=dist<=.35
        if not bay.any():continue
        bed=t._bed[sl]
        if np.ptp(bed[bay])<.54:continue
        lip=bay&(guard[sl]<=2.1)
        h=float(np.median(t._road[sl][lip]))+.03 if lip.any() else float(np.median(bed[bay]))
        if abs(h-float(np.median(bed[bay])))>9:continue
        before=float(t.ground(g.x,g.y))
        bed+=(h-bed)*t._fade(dist,1.15,4.6)*free[sl]
        t.bay_changes.append([[g.x,g.y],round(before,3),round(float(t.ground(g.x,g.y)),3)])
    for p,g in homes:
        if p['id'] in raised or not p.get('door'):continue
        u,v=p['door']
        if not (x<=u<t.bounds[2] and y<=v<t.bounds[3]):continue
        sl=np.s_[max(0,int(v)-y-2):int(v)-y+4,max(0,int(u)-x-2):int(u)-x+4]
        t._bed[sl]=np.minimum(t._bed[sl],old[sl])
    changed=t._bed!=old
    t._surface[changed]=t._bed[changed]
