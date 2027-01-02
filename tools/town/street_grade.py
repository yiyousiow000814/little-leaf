"""Fit entrances to the adjacent walk, not to a distant hill behind the house."""
import json
import numpy as np
import shapely as sh
from scipy.ndimage import distance_transform_edt, gaussian_filter

LEGACY = {'海边小镇','小叶镇','沙漠绿洲'}
SLOPES = {'云端城市','旧城区','森林小镇','西湾村','茶坡','雪山村庄'}


def fit(t, district, front, rows=None):
    from reg_thresholds import _trim
    homes=list(t._rows('房子'))
    levels={k:h for k,*h in json.loads((t._dir/'房子高度.json').read_bytes())['房子']}
    if rows is None:
        rows=[]
        t.snow_floors={}
        front.configure(homes,list(t._rows('小物件')))
    records={r['id']:r for r in rows}
    for k,z in t.snow_floors.items():
        levels[k][0]=z
    walks=[(p['material'],g) for p,g in t.paves]
    tree=sh.STRtree([g for label,g in walks])
    before=t._bed.copy()
    targets={}
    faces=[]
    for p,g in homes:
        if not p.get('door') or p['kind'] in ('footbridge','canopy'):continue
        if p['kind']=='pdeck' and district!='雪山村庄':continue
        if p['kind']=='tower' and district!='小叶镇':continue
        k=p['id']
        info=front.frontage(p,g,levels)
        f,width=info['f'],info['width']
        u,v=p['door']
        floor=levels[k][0]
        # Probe in front of the opening. A side road or the rear of a hairpin
        # must never supply the elevation of this entrance.
        reach=5.4 if district=='雪山村庄' else 3.6
        ray=sh.LineString([(f.x,f.y), f.at(0,reach)[:2]])
        candidates=[]
        for i in tree.query(ray,predicate='intersects'):
            label,poly=walks[i]
            line=ray.intersection(poly)
            nearest=sh.shortest_line(sh.Point(f.x,f.y),line)
            x,y=nearest.coords[-1]
            datum=float(t.road(x,y))+(.12 if label=='人行道石板' else 0)
            candidates.append((nearest.length,datum,label))
        height=floor
        reason='landing'
        if p['kind']=='tower':
            # The belfry has a raised landing on a separate stone skirt.
            height=floor
        elif candidates:
            dist,level,label=min(candidates)
            if floor<level-.02 or floor>level+.54+dist*.23:
                height=round(level+(.02 if p['kind']=='pdeck' else .155+min(.21,dist*.11)),3)
                reason=label
        elif district in LEGACY:
            step=float(t.ground(*f.at(0,1.16)[:2]))
            if step>floor+.32:height=round(step+.14,3)
        depth=np.linspace(0,.8,6)[:,None]
        points=np.array(f.at(np.linspace(-width/2,width/2,7),depth)[:2]).reshape(2,-1)
        points=np.column_stack((points,[u,v]))
        prior=float(t.ground(*points).max())
        if height!=floor or prior>floor+.01 or float(t.ground(g.centroid.x,g.centroid.y))>height+.32:
            targets[k]=height
            t.snow_floors[k]=height
            r=records.get(k)
            if r is None:
                r=dict(id=k,xy=[u,v],floor=floor,ground=round(prior,3),survey_door=True)
                rows.append(r)
                records[k]=r
            r.update(corrected=height,surface=reason)
        faces.append((k,f,width,height,points))
    # Keep both sides of a steep block on their own terraces. Pin all
    # approaches on the existing road, river and rail network.
    if targets:
        pads=[(p['id'],g) for p,g in homes if p['kind']!='footbridge']
        ids=t._mask((g,i) for i,(k,g) in enumerate(pads,1))
        dist,ix=distance_transform_edt(ids==0,return_indices=True)
        owner=ids[tuple(ix)]
        del ix
        levels_at=np.array([0]+[targets.get(k,-1e5)-.16 for k,g in pads],np.float32)[owner]
        locked=t._mask([(g,1) for _,g in walks]+[(t.wet,1)]+[
            (g.buffer(3.),1) for p,g in t._rows('铁路')]+[
            (g,1) for p,g in t._rows('地块') if p['kind'] in ('water','platform','pier','deck','ice')])
        mask=(locked==0)&(levels_at>-1e4)
        weight=t._fade(dist,.94,5.7)*mask
        t._bed+=(levels_at-t._bed)*weight
        # Soften nearest-lot boundaries on steep ground without eroding
        # a flat footprint or changing the survey at the road edge.
        fringe=mask*(1.-t._fade(dist,.12,1.9))*t._fade(dist,4.5,5.7)
        for _ in range(2):
            t._bed+=(gaussian_filter(t._bed,1.2)-t._bed)*fringe
        # Keep the interpolated yard below the adjoining sill, including the
        # back of a low house against the next higher terrace.
        for k,f,w,z,xy in faces:
            if t.ground(*xy).max()>z+.006:
                _trim(t,f,w,z)
                x,y=t.bounds[:2]
                u,v=xy[:,-1]
                i,j=int(u)-x,int(v)-y
                if 0<=i<t._bed.shape[1] and 0<=j<t._bed.shape[0]:
                    b=t._bed[j:j+2,i:i+2]
                    np.minimum(b,z-.07,out=b)
        changed=(before!=t._bed)&(locked==0)
        t._surface[changed]=t._bed[changed]
        for k,f,w,z,xy in faces:
            if k in records:records[k]['after']=round(float(t.ground(*xy).max()),3)
    return rows
