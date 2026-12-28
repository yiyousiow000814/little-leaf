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


def _obstacle(t,D,entries,tree,xy,depth,floor,parcel):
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
        if D.name=='樱花小镇' and label=='人行道石板':
            # Walkways climb across the face of the shops. Size the step at
            # the threshold, allowing the distant sidewalk to rise away.
            h=(levels[high]-np.maximum(0.,depth[mask][high]-.4)*.46).max()
        if D.name=='枫林城' and parcel in (18651,18652,5865,3957,3981,18746) and label in ('人行道石板','步道红砖'):
            # At these six steep frontages the top of the far pavement was
            # incorrectly setting the full storey height across the entrance.
            h=(levels[high]-np.maximum(0.,depth[mask][high]-.24)*.68).max()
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


def _downhill(t,homes,levels,entries,tree):
    # A doorway can clear the DEM yet be an entire storey above the pavement.
    # Lower whole lots with their entries, not the surveyed street or bridges.
    rows=[]
    for p,g in homes:
        if not p.get('door') or p['kind'] in ('footbridge','canopy','arcade'):continue
        door=sh.Point(p['door'])
        label,poly=entries[tree.nearest(door)]
        if label in ('platform','deck','quay','pier','bridge'):continue
        line=sh.shortest_line(door,poly)
        if line.length>2.75:continue
        k=p['id']
        x,y=line.coords[-1]
        curb=float(t.road(x,y))+(.12 if label=='人行道石板' else 0.)
        if levels[k][0]-curb>.54+.38*line.length:
            h=round(curb+.16+min(.27,line.length*.19),3)
            rows.append((g,k,h))
    if not rows:return
    from scipy.ndimage import distance_transform_edt as edt
    lots=t._mask((g,i) for i,(g,k,h) in enumerate(rows,1))
    dist,idx=edt(lots==0,return_indices=True)
    pad=np.array([0.]+[h-.155 for g,k,h in rows])[lots[tuple(idx)]]
    ids={k for _,k,_ in rows}
    adjacent=edt(t._mask((g,1) for p,g in homes if p['id'] not in ids)==0)
    free=(1.-t._fade(adjacent,.25,2.25))*t._fade(dist,.85,6.8)
    free[(lots!=0)]=1.
    free[t._mask((g,1) for _,g in entries)!=0]=0.
    t._bed-=np.maximum(0.,t._bed-pad)*free
    for _,k,h in rows:
        levels[k][0]=h
        t.snow_floors[k]=h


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
    if D.name in ('枫林城','白鹤城','樱花小镇','灯河港'):_downhill(t,homes,levels,entries,tree)
    changes=[]
    landings=[]
    for p,g in homes:
        if p['kind'] in ('footbridge','wheel','canopy'):
            continue
        k=p['id']
        info=reg_homes.frontage(p,g,levels)
        f=info['f']
        if not (t.bounds[0]<=f.x<=t.bounds[2] and t.bounds[1]<=f.y<=t.bounds[3]):
            # Neighbouring parcel partly inside this tile. Only trim the DEM
            # shoulder overlapping the cropped entrance, never move the house.
            if D.name=='樱花小镇' and k==12375:
                _trim(t,f,info['width'],levels[k][0])
            continue
        w=info['width']
        u=np.linspace(-w*.5,w*.5,7)
        v=np.linspace(0.,1.8,10)[:,None]
        xy=np.array(f.at(u,v)[:2]).reshape(2,-1).T
        depth=np.repeat(v,len(u))
        landing=xy[depth<=.8]
        before=float(t.ground(*landing.T).max())
        floor=float(levels[k][0])
        fixed,label=_obstacle(t,D,entries,tree,xy,depth,floor,k)
        if fixed<=floor+.055 and before<=floor+.01:
            continue
        new=floor
        if fixed>floor+.055:
            new=round(fixed+.12,3)
            t.snow_floors[k]=new
        landings.append((f,w,new,landing))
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
    _hillsides(t,homes,levels,changes,entries)
    if len(changes)>len(landings):
        by_id={p['id']:(p,g) for p,g in homes}
        for r in changes[len(landings):]:
            p,g=by_id[r['id']]
            info=reg_homes.frontage(p,g,levels)
            f,w=info['f'],info['width']
            uv=f.at(np.linspace(-w*.5,w*.5,7),np.linspace(0.,.8,5)[:,None])
            landings.append((f,w,r['corrected'],np.array(uv[:2]).reshape(2,-1).T))
    _terraces(t,homes,changes,entries)
    if D.name in ('西湾村','风沙驿','千层湾'):
        # A private bay may end less than one metre from the porch. In
        # that case finish both at one grade before trimming the landing.
        by_id={p['id']:(p,g) for p,g in homes}
        tracked={r['id'] for r in changes}
        for p,g in homes:
            k=p['id']
            if k in tracked or not p.get('door') or p['kind']=='footbridge':continue
            u,v=p['door']
            h=levels[k][0]
            if t.ground(u,v)<=h:continue
            f=reg_homes.frontage(p,g,levels)
            uv=f['f'].at(np.linspace(-f['width']*.5,f['width']*.5,7),np.linspace(0.,.8,5)[:,None])
            landings.append((f['f'],f['width'],h,np.array(uv[:2]).reshape(2,-1).T))
            changes.append(dict(id=k,xy=[u,v],floor=h,corrected=h,ground=round(float(t.ground(u,v)),3),
                                surface='hillside',survey_door=True))
        for r,(_,_,_,landing) in zip(changes,landings):
            if r['surface']!='hillside':continue
            u,v=r['xy']
            adjoining=[a[0] for a in t.bay_changes if np.hypot(u-a[0][0],v-a[0][1])<5.35]
            if not adjoining:continue
            slab=max(float(t.ground(*xy)) for xy in adjoining)
            if slab>r['corrected']+.10:
                r['corrected']=round(slab+.14,3)
                t.snow_floors[r['id']]=r['corrected']
                g=by_id[r['id']][1]
                a,b,c,d=g.bounds
                x,y=t.bounds[:2]
                sl=np.s_[max(0,int(b)-y-5):min(t._bed.shape[0],int(d)-y+6),
                 max(0,int(a)-x-5):min(t._bed.shape[1],int(c)-x+6)]
                j,i=np.mgrid[sl]
                dist=sh.distance(g,sh.points(i+x,j+y))
                bed=t._bed[sl]
                amount=np.maximum(slab-.13-bed,0)*t._fade(dist,1.4,5.1)
                amount[t._surface[sl]!=bed]=0
                bed+=amount
                t._surface[sl]+=amount
    # A neighbouring raised lot can spill onto a lower landing. Recheck
    # the finished field and keep the change log tied to the final surface.
    snapshot=t._bed.copy()
    for r,(f,w,new,landing) in zip(changes,landings):
        new=r['corrected']
        if t.ground(*landing.T).max()>new+.01:_trim(t,f,w,new)
    cuts=(t._bed<snapshot)&(t._surface==snapshot)
    t._surface[cuts]=t._bed[cuts]
    for r,(_,_,_,landing) in zip(changes,landings):
        r['after']=round(float(t.ground(*landing.T).max()),3)
    for a in t.bay_changes:a[2]=round(float(t.ground(*a[0])),3)
    return changes


def _hillsides(t,homes,levels,changes,entries):
    # A raised street needs an embankment through the block, rather than
    # independent towers under the houses on the high side. Diffuse a
    # grade envelope from affected lots and pin other paths and tracks.
    from scipy.ndimage import distance_transform_edt as edt
    seeds={r['id']:r['corrected'] for r in changes if r['corrected']-r['floor']>2.5}
    if not seeds:return
    x0,y0=t.bounds[:2]
    grade=np.full_like(t._bed,-10000.)
    slopes=.205 if t._dir.parent.name in ('西湾村','风沙驿','千层湾') else .32
    if t._dir.parent.name in ('西湾村','风沙驿','千层湾'):
        paving=[g for p,g in t.paves if p['material']=='人行道石板']
        walks=sh.STRtree(paving)
        for p,g in homes:
            if not p.get('door') or not paving:continue
            door=sh.Point(*p['door'])
            edge=sh.shortest_line(door,paving[walks.nearest(door)])
            if edge.length>5.:continue
            curb=float(t.road(*edge.coords[-1]))+.12
            h=levels[p['id']][0]
            if curb-h>1.12:
                seeds[p['id']]=max(seeds.get(p['id'],h),curb+.125)
                t.snow_floors[p['id']]=seeds[p['id']]
                r=next((r for r in changes if r['id']==p['id']),None)
                if r is None:
                    r=dict(id=p['id'],xy=p['door'],floor=h,ground=round(float(t.ground(*p['door'])),3),survey_door=True)
                    changes.append(r)
                r.update(corrected=round(seeds[p['id']],3),after=round(curb,3),surface='street apron')
    for p,g in homes:
        if p['id'] not in seeds:continue
        x,y,X,Y=g.bounds
        sl=np.s_[max(0,int(y)-y0-59):int(Y)-y0+60,max(0,int(x)-x0-59):int(X)-x0+60]
        j,i=np.mgrid[sl]
        dist=sh.distance(g,sh.points(i+x0,j+y0))
        pad=seeds[p['id']]-.27-slopes*np.maximum(0.,dist-1.4)
        grade[sl]=np.maximum(grade[sl],pad)
    locks=[poly for _,poly in entries]
    locks.extend(g.buffer(3.2) for p,g in t._rows('铁路'))
    locks.extend(g.buffer(1.) for p,g in t._rows('道路') if p['kind']=='steps')
    locks.extend(g for p,g in t.plots if p['kind'] in ('water','ice','platform','pier'))
    protected=t._mask((g,1) for g in locks)>0
    wet=(t._bed<.15)|(t._mask([(t.wet,1)])>0)
    influence=1-t._fade(edt(~(protected|wet)),1.45,6.)
    influence=np.where((grade<t._road-.11)&(~protected)&(~wet)&(influence<1),1.,influence)
    influence[protected|wet]=0
    prior=t._bed.copy()
    delta=np.maximum(grade-prior,0.)
    t._bed+=delta*influence
    changed=(t._bed>prior)&(~protected)
    t._surface[changed]=t._bed[changed]
    records={r['id']:r for r in changes}
    for p,g in homes:
        k=p['id']
        if k in seeds or k in reg_homes.platforms or p['kind'] in ('footbridge','wheel','canopy'):continue
        xy=sh.get_coordinates(g.segmentize(1.3))
        floor=levels[k][0]
        base=t.snow_floors.get(k,floor)
        diff=t.ground(*xy.T)-t._sample(prior,*xy.T)
        if diff.max()<.12:continue
        u,v=p.get('door') or g.centroid.coords[0]
        top=t.ground(*xy.T)[diff>.1]
        level=round(max(float(np.percentile(top,74)),float(t.ground(u,v)))+.17,3)
        if t._dir.parent.name=='樱花小镇' and k==5039:
            # The rear touches an uphill terrace. Retain that bank behind
            # the house rather than raising its front to the rear elevation.
            level=min(level,round(float(t.road(u,v))+.34,3))
        if level<=base+.08:continue
        t.snow_floors[k]=level
        if k not in records:
            records[k]=dict(id=k,xy=[round(u,3),round(v,3)],floor=floor,ground=round(float(t._sample(prior,u,v)),3),
                            after=round(float(t.ground(u,v)),3),survey_door=bool(p.get('door')))
            changes.append(records[k])
        records[k].update(corrected=level,surface='hillside')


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
    t.bay_changes=[]
    if not raised and not vehicles:return
    protect=[g for _,g in entries]
    protect.extend(g for p,g in t.plots if p['kind'] in ('water','ice','platform'))
    protect.extend(g for p,g in t._rows('道路') if p['kind']=='steps')
    guard=edt(t._mask((g,1) for g in protect)==0)
    fixed=edt(t._mask((g,1) for p,g in homes if p['id'] not in raised)==0)
    free=(1-t._fade(fixed,1.,4.))*(guard>1.45)
    all_clear=edt(t._mask((g,1) for p,g in homes)==0) if any(r['surface']=='hillside' for r in changes) else fixed
    # Keep the apron below adjacent sills even beside newly graded homes.
    driveway_free=free*(1-t._fade(all_clear,.7,2.6)) if all_clear is not fixed else free.copy()
    free[(t._bed<0.)|(t._mask([(t.wet,1)])>0)]=0
    driveway_free[free==0]=0
    old=t._bed.copy()
    if raised:
        rows=[(g,raised[p['id']]-.21) for p,g in homes if p['id'] in raised]
        ids=t._mask((g,k) for k,(g,h) in enumerate(rows,1))
        dist,near=edt(ids==0,return_indices=True)
        pad=np.asarray([0.]+[h for g,h in rows],np.float32)[ids[tuple(near)]]
        pad+=(gaussian_filter(pad,2.)-pad)*(1-t._fade(dist,.6,4.))
        t._bed+=np.maximum(0.,pad-t._bed)*t._fade(dist,1.36,12.)*free
    # Grade only steep private bays. Use the end at the sidewalk as datum.
    for g in vehicles:
        hits=tree.query(g,predicate='intersects')
        if not len(hits):continue
        drive=drives[hits[0]]
        if drive.area>110:continue
        a,b,c,d=drive.bounds
        sl=np.s_[max(0,int(b)-y-5):min(t._bed.shape[0],int(d)-y+6),
                 max(0,int(a)-x-5):min(t._bed.shape[1],int(c)-x+6)]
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
        bed+=(h-bed)*t._fade(dist,1.15,4.6)*driveway_free[sl]
        t.bay_changes.append([[g.x,g.y],round(before,3),round(float(t.ground(g.x,g.y)),3)])
    for p,g in homes:
        if p['id'] in raised or not p.get('door'):continue
        u,v=p['door']
        if not (x<=u<t.bounds[2] and y<=v<t.bounds[3]):continue
        sl=np.s_[max(0,int(v)-y-2):int(v)-y+4,max(0,int(u)-x-2):int(u)-x+4]
        t._bed[sl]=np.minimum(t._bed[sl],old[sl])
    if t._dir.parent.name in ('西湾村','风沙驿','千层湾'):
        # A vehicle straddling the feathered boundary needs a single contact
        # plane. Set the whole four-wheel patch, then feather *outside* it.
        for p,g in t._rows('小物件'):
            if p['kind'] not in town_traffic.CARS:continue
            u,v=g.coords[0]
            i,j=int(u)-x,int(v)-y
            sl=np.s_[max(0,j-8):j+10,max(0,i-8):i+10]
            yy,xx=np.mgrid[sl]
            dx,dy=xx-i-(u-int(u)),yy-j-(v-int(v))
            c,s=np.cos(p['angle']),np.sin(p['angle'])
            a,b=town_traffic.CARS[p['kind']][:2]
            scale=p.get('scale',1.)
            outside=np.hypot(np.maximum(0,np.abs(dx*c+dy*s)-.44*a*scale),
                             np.maximum(0,np.abs(dy*c-dx*s)-.51*b*scale))
            bed=t._bed[sl]
            patch=outside<.95
            if not patch.any() or np.ptp(bed[patch])<.23:continue
            lip=patch&(guard[sl]<=1.5)
            h=float(np.median(t._road[sl][lip]))+.025 if lip.any() else float(np.median(bed[patch]))
            weight=t._fade(outside,.99,3.48)*(guard[sl]>1.)*((all_clear[sl]>0)|((bed>h)&(outside<1.)))
            # Let a higher kerb feather down, never raise the carriageway.
            weight=np.where((guard[sl]>0)&(guard[sl]<=1.)&(bed>h),t._fade(outside,.99,2.),weight)
            if not any(a[0]==[u,v] for a in t.bay_changes):
                t.bay_changes.append([[u,v],round(float(t.ground(u,v)),3),h])
            bed+=(h-bed)*weight
    changed=t._bed!=old
    t._surface[changed]=t._bed[changed]
