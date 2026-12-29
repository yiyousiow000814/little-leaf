"""Authorised #740 path stair replacements. Stations are horizontal map metres.

The map keeps its original centreline and records overrides separately. Do
not add a second layer over roads, crosswalks, bespoke return stairs or
out-of-tile continuations. Return the actual intervals so omissions remain
visible in the baked audit, including the early wheat villages.
"""
import json
from math import ceil
import numpy as np
import shapely as sh
from scipy.ndimage import gaussian_filter1d

from mesh import Frame


def plans(place):
    source=place.parent/'共用/停车的地方/补台阶.json'
    if not source.exists():return {}
    updates=json.loads(source.read_bytes())['小路'].get(place.name,[])
    if not updates:return {}
    profiles=json.loads((place/'地图/道路高度.json').read_bytes())['道路']
    result={}
    for row in updates:
        i,=[j for j,p in enumerate(profiles) if p['线形'][0]==row['从']
            and p['线形'][-1]==row['到'] and p['宽']==row['宽'] and p['种类']=='path']
        if i in result or profiles[i]['台阶'] not in (row['原来的台阶'],row['台阶']):
            raise ValueError((place.name,i,'path station override no longer matches'))
        result[i]=dict(profiles[i],台阶=row['台阶'])
    return result


def _xy(axis,s):
    return sh.get_coordinates(sh.line_interpolate_point(axis,s))


def _ribbon(axis,s,width):
    mid=_xy(axis,s)
    tangent=_xy(axis,np.minimum(s+.44,axis.length))-_xy(axis,np.maximum(s-.44,0))
    scale=np.maximum(.001,np.linalg.norm(tangent,axis=1))
    delta=tangent[:,::-1]*[-1,1]*(width/scale)[:,None]
    return mid-delta,mid+delta


def _rail(side,z,idx,doors):
    # Never extend a handrail into the level street beyond the last riser.
    if doors is not None:
        # At oblique approaches the uphill and downhill rails reach the
        # doorway at different stations. Trim them independently and leave
        # the landing and both sides of the open door clear.
        strip=sh.linestrings(np.stack([side[:-1],side[1:]],axis=1))
        hits,_=doors.query(strip,predicate='dwithin',distance=1.42)
        if len(hits):
            keep=np.ones(len(strip),bool)
            keep[hits]=False
            for lo,hi in _runs(keep):
                part=side[lo:hi+1]
                if sh.LineString(part).length<.65:continue
                interior=idx[(idx>lo)&(idx<hi)]-lo
                _rail(part,z[lo:hi],interior,None)
            return
    f=Frame(key='Timber')
    posts=np.unique(np.r_[0,idx,len(side)-1])
    for i,j in enumerate(posts):
        x,y=side[j]
        v=z[min(j,len(z)-1)]
        if 0<j<len(z):v=(z[j-1]+z[j])*.5
        p=(x,y,v+.955)
        f.b(x,y,v+.387,.087,.087,1.22,'674534')
        f.b(x,y,v+.998,.102,.102,.052,'b49160')
        if i:
            f.rod(prev,p,.049,'8a6346',n=6,solid=True)
            f.rod((*prev[:2],prev[2]-.43),(x,y,p[2]-.43),.029,'79543d',n=5)
        prev=p


def _runs(mask):
    return np.flatnonzero(np.diff(np.r_[False,mask,False])).reshape(-1,2)


def kasa_landings(t):
    """Hold back the staircase until it clears the whole doorway, even
    where the path meets the eaves diagonally. Only cut the path substrate.
    The numbered entrances use the facade centres, not the road endpoints.
    """
    from four_homes import specs
    place=t._dir.parent
    t.trail_ends={}
    protected=[]
    paths=plans(place)
    houses=specs(place)
    for i,number in ((8,261),(9,265),(11,268),(16,276),(17,278),(25,292)):
        if i not in paths:continue
        design=houses[str(number)]['位置']
        door=np.asarray(design['门面正中'])
        right=np.asarray(design['往右'])
        out=-np.asarray(design['往屋里'])
        axis=sh.LineString(paths[i]['线形'])
        if axis.interpolate(axis.length).distance(sh.Point(door))>1.5:continue
        # Project the two ends of the bottom riser onto the facade normal.
        # The whole 1.20 m apron must fit on the dry side of this riser.
        width=min(1.24,paths[i]['宽']*.435)
        s=np.arange(axis.length-4,axis.length,.025)
        a,b=_ribbon(axis,s,width)
        j=np.flatnonzero(np.minimum((a-door)@out,(b-door)@out)>1.21)[-1]
        cut=s[j]
        corners=[door+right*x+out*y for x in (-1.12,1.12) for y in (0,1.20)]
        apron=sh.MultiPoint(corners+[a[j],b[j]]).convex_hull
        target=design['一楼地板海拔']-.065
        x0,y0=t.bounds[:2]
        x,y=np.round(door-[x0,y0]).astype(int)
        sl=np.s_[y-9:y+10,x-9:x+10]
        yy,xx=np.mgrid[sl]
        pts=sh.points(xx+x0,yy+y0)
        dist=sh.distance(pts,apron)
        approach=sh.distance(pts,axis)
        ahead=np.clip(cut-sh.line_locate_point(axis,pts),0,6)
        # Under-cut one full grid cell past each edge. A neighbouring DEM
        # triangle must not poke through the new level stone.
        weight=np.maximum(t._fade(dist,1.06,1.96),
                       t._fade(approach,width+.96,width+1.65)*t._fade(ahead,3.1,5.7))
        end_z=target-.10+.26*np.maximum(0,ahead-.95)
        for layer in (t._road,t._surface,t._bed):
            old=layer[sl]
            old+=weight*np.minimum(0,end_z-old)
        # The snow huts have slightly recessed entrances. Continue the
        # stone under the timber sill to hide the strip of lawn behind it.
        inset=[door+right*x-out*.34 for x in (-1.12,1.12)]
        apron=sh.MultiPoint([*corners,*inset,a[j],b[j]]).convex_hull
        t.trail_ends[i]=(cut,target,apron,number)
        # The segmented outer guard belongs to the graded path, not
        # the staircase. Its rails used to hang above the new treads.
        from shapely.ops import substring
        protected.append(substring(axis,paths[i]['台阶'][-1][0],axis.length)
                         .buffer(max(1.94,paths[i]['宽']/2+.24)))
    if protected:t.stair_rails=sh.STRtree(protected)


def _apron(landing):
    cut,target,poly,number=landing
    f=Frame(h=target,key='Stone')
    f.flat(poly,0,'b4ac9b',True)
    ring=list(sh.orient_polygons(poly).exterior.coords)
    for a,b in zip(ring,ring[1:]):
        f.q((*b,0),(*a,0),(*a,-1.16),(*b,-1.16),'8b8074',True)


def _climb(t,axis,s,width,village,snow,doors,landing=None):
    # Grade against the *baked* footprint. Paved tie-ins are often already
    # flatter than the source height field. Never raise a whole stair on the
    # strength of a single high point outside the walking corridor.
    left,right=_ribbon(axis,s,width)
    xy=np.linspace(left,right,7)
    source=t.z if village else t.road
    support=np.maximum(source(xy[:,:,0],xy[:,:,1])+(.038 if village else 0),
                       t.ground(xy[:,:,0],xy[:,:,1]))
    h=np.max(support,axis=0)
    height=gaussian_filter1d(h,1.6,mode='nearest')
    # Keep flat approaches flat. Quantise only the residual rise, preserving
    # 16 cm faces even where the way changes grade partway through a flight.
    # A short flat where the survey steepness has disappeared needs no rail.
    dz=.169 if np.max(abs(np.diff(height)/np.diff(s)))>.53 else .16
    base=height.min()+.032
    if landing is not None:
        # Keep the last tread one riser above a descending landing, or
        # flush on an uphill arrival. Pilot the last metres into the deck.
        target=landing[1]
        blend=max(0,np.searchsorted(s,s[-1]-4.15)-1)
        base=target
        height[blend:]=np.linspace(height[blend],target-.032,len(s)-blend)
    level=np.ceil((height-base+.024)/dz).astype(int)
    edges=np.maximum(level[1:],level[:-1])
    if np.ptp(height)<.115:return 0,[]
    if not np.ptp(edges):edges[:]=1
    if (np.abs(np.diff(edges))>1).any():
        return 0,[]
    end=np.r_[0,np.flatnonzero(np.diff(edges))+1,len(edges)]
    # The sampling grid is not a tread grid. Move adjacent nosings apart
    # toward 30cm, limited to 7cm height deviation at an abrupt bank. A
    # cliff without space for 30cm treads is reported for redesign.
    z=base+dz*edges[end[:-1]]
    stops=s[end]
    limit=.073/np.maximum(.32,abs(np.gradient(height,s)[end]))
    limit[[0,-1]]=0
    raw=stops.copy()
    for _ in range(24):
        short=np.maximum(.302-np.diff(stops),0)
        if not short.any():break
        change=np.r_[0,short]-np.r_[short,0]
        stops=np.clip(stops+.43*change,raw-limit,raw+limit)
    # Sample curved platforms too. They must stay level along the bend.
    samples=[stops[0]]
    levels=[]
    for i,(a,b) in enumerate(zip(stops,stops[1:])):
        n=max(1,ceil((b-a)/.65))
        samples.extend(np.linspace(a,b,n+1)[1:])
        levels.extend([z[i]]*n)
    s=np.asarray(samples)
    z=np.asarray(levels)
    left,right=_ribbon(axis,s,width)
    mat=Frame(key='Stone')
    palette=('bfc5c6','ccd1d2','c5cace') if snow else ('bda98f','c2b39d','c4b49f')
    depth=1.20 if landing else .39
    for i,top in enumerate(z):
        v=[(*p,top) for p in (left[i],left[i+1],right[i+1],right[i])]
        mat.q(*v,palette[i%3],True)
        for a,b in zip(v,v[1:]+v[:1]):
            mat.q(b,a,(*a[:2],top-depth),(*b[:2],top-depth),'867664',True)
    posts=np.searchsorted(s,np.arange(s[0]+1.65,s[-1]-.34,1.65))
    for a,b in ((left,right),(right,left)):
        _rail(a+.055*(b-a),z,posts,doors)
    return len(end)-1,[[round(float(s[i]),3),round(float(z[i]),3)]
                      for i in np.r_[0,np.flatnonzero(np.diff(z))+1]]


def build(place,t,hard=None,village=False):
    rows=plans(place)
    summary={'version':2,'routes':list(rows),'treads':0,'runs':[]}
    if not rows:return summary
    if hard is None:
        hard=sh.union_all([g for p,g in t.paves if p['material']!='步道红砖'])
    doors=sh.STRtree([sh.Point(p['door']) for p,g in t._rows('房子') if p.get('door')])
    bounds=sh.box(*t.bounds)
    sh.prepare(hard)
    def allowed(xy):
        return sh.contains_xy(bounds,*xy.T)&~sh.contains_xy(hard,*xy.T)
    for i,p in rows.items():
        axis=sh.LineString(p['线形'])
        width=min(1.24,p['宽']*.435)
        for a,b in p['台阶']:
            report={'road':i,'stations':[a,b],'parts':[]}
            summary['runs'].append(report)
            s=np.linspace(a,min(axis.length,b),max(3,ceil((b-a)/.064)+1))
            landing=getattr(t,'trail_ends',{}).get(i)
            if landing and b>landing[0]:
                s=np.r_[s[s<landing[0]-.025],landing[0]]
                _apron(landing)
                report['apron']=[landing[3],round(landing[1],3)]
            else:
                landing=None
            xy=_xy(axis,s)
            ok=allowed(xy)
            if not ok.any():
                report['reason']='hardscape' if sh.contains_xy(bounds,*xy.T).any() else 'outside'
                continue
            # Keep purpose-built switchbacks and the upper terminus.
            if place.name=='雾泉乡' and i==3:
                ok&=(s<9.8)|(s>66.6)
                report['existing']='valley'
            if place.name=='雪山村庄' and i==46:
                ok&=s<4.0
                report['existing']='cable'
            # Narrow only when needed to avoid a corner in the sidewalk.
            for w in (width,min(width,.86),min(width,.61)):
                l,r=_ribbon(axis,s,w)
                keep=ok&allowed(l)&allowed(r)
                if keep.sum()>=.83*ok.sum():break
            for start,end in _runs(keep):
                if s[end-1]-s[start]<.24:continue
                n,levels=_climb(t,axis,s[start:end],w,village,place.name in ('雪山村庄','雪口驿','雪笠村'),doors,
                                landing if end==len(s) else None)
                if not n:continue
                summary['treads']+=n
                report['parts'].append({'half':round(w,3),'levels':levels,'end':round(float(s[end-1]),3)})
            if not report['parts'] and 'existing' not in report:report['reason']='grade_or_space'
    return summary


def apply(place,t,counts):
    result=build(place,t)
    if result['routes']:
        counts['path_stairs']=result
        counts['treads']+=result['treads']
        counts['stair_runs']+=sum(len(r['parts']) for r in result['runs'])
    return result['routes']
