"""Heated setts, shovelled lanes and windrows in 雪山村庄 (#740 99704103)."""
import json
import math
import numpy as np
from scipy.ndimage import map_coordinates
import shapely as sh

import streets as st
from mesh import Frame


_rng = np.random.default_rng(1904).normal(size=(253,253))


def wind(x,y,wave=1.):
    return map_coordinates(_rng,[y/wave,x/wave],order=1,mode="grid-wrap")


def reveal(poly,inset,variation):
    """Inset in the inward normal of each oriented ring, including holes."""
    result=[]
    for part in sh.get_parts(sh.orient_polygons(poly).segmentize(.34)):
        if part.geom_type!='Polygon' or part.area<.12:continue
        def shrink(ring):
            xy=sh.get_coordinates(ring)[:-1]
            d=np.roll(xy,-1,0)-np.roll(xy,1,0)
            n=np.column_stack([-d[:,1],d[:,0]])/np.maximum(np.linalg.norm(d,axis=1)[:,None],1.e-6)
            x,y=xy.T
            change=.76*wind(x,y,5.6)+.33*wind(x,y,1.8)+.14*wind(x,y,.5)
            width=np.clip(inset+change*variation,-.08,1.18)
            return xy+n*width[:,None]
        reduced=sh.Polygon(shrink(part.exterior),[shrink(k) for k in part.interiors])
        result.append(reduced.buffer(0).intersection(part))
    return sh.union_all(result).buffer(0).simplify(.023)


def prepare(t,P,D):
    import reg_roads as roads
    areas,road,paved=roads._areas(t,roads._palette(D,t))
    side=areas['人行道石板']
    heated=areas['炉火街自己的铺地']
    level=st._Levels(t,road,roads._objects(D))
    P.walk=level.walk
    P.wet=reveal(heated,.095,.24)
    P.thaw=P.wet.buffer(.19,quad_segs=3).intersection(heated).difference(P.wet)
    # Intermittent residue on the pedestrian route. Keep the middle passable.
    core=side.buffer(-.85,quad_segs=3).buffer(.30,quad_segs=3)
    swept=reveal(side,.34,.87).union(core).intersection(side)
    xyz=np.array(sh.get_coordinates(side.boundary.segmentize(2.4)))
    rng=np.random.default_rng(34)
    offsets=xyz[rng.choice(len(xyz),len(xyz)//5,replace=False)]+rng.uniform(-1.6,1.6,(len(xyz)//5,2))
    offsets=offsets[sh.contains_xy(swept,*offsets.T)]
    theta=np.arange(17)*math.tau/17.
    shape=np.array([np.cos(theta)*.24,np.sin(theta)*.58]).T
    flurries=[]
    for c in offsets:
        direction=rng.uniform(0,math.pi)
        u,v=math.cos(direction),math.sin(direction)
        pattern=shape*rng.uniform(.59,1.3,(17,1))*rng.uniform(.36,1.43)
        flurries.append(sh.Polygon(c+pattern@np.array([[u,v],[-v,u]])))
    tact=sh.union_all([g.buffer(.04) for p,g in t.plots if p['kind']=='tact'])
    P.swept=swept.difference(sh.union_all(flurries)).union(tact).intersection(side).buffer(0)
    P.lanes={}
    for name,g in areas.items():
        if name in ('炉火街自己的铺地','步道红砖','平石收边') or name=='人行道石板': continue
        if name.endswith('自己的铺地') or name in ('石砖','巷子'):
            P.lanes[name]=reveal(g,.4,.66)
    P.pavement=paved
    P.side=side


def surfaced(t,name,poly,level):
    """Partition the receiving mesh itself so tyre tracks and paint remain on top."""
    P=t.parking
    if name=='炉火街自己的铺地':
        parts=[(P.wet,'WetSetts','5a6470'),(P.thaw,'SandRoad','bdcbd8')]
    elif name=='人行道石板':
        parts=[(P.swept,'Sidewalk','b6b7b9')]
    elif name in P.lanes:
        parts=[(P.lanes[name],'Paving','a3aab2')]
    else:
        return None
    surface=level.walk if name=='人行道石板' else t.road
    out=[]
    for part,material,tone in [*parts,(poly,'SandRoad','eaf1fa')]:
        skin=part.intersection(poly).buffer(0) if part is not poly else poly
        if skin.area<.0001:continue
        tri=st._surfaced(skin,1.05,surface,t)
        if len(tri):
            st._geometry(material,tri,tone,True)
            out.append(tri)
        poly=poly.difference(skin).buffer(0)
    return np.concatenate(out) if out else None


def exclusions(t,P,D):
    protected=[g.buffer(.78) for p,g in t._rows('房子')]
    protected.extend(g.buffer(.74) for p,g in t.plots
                     if p['kind'].startswith('dv') or p['kind'] in
                     ('pkwalk','parking','step','deck','platform'))
    protected.extend(g.buffer(2.) for p,g in t._rows('小物件') if p['kind'] in
                     ('dropk','dropw','cgate_w2','cgate_w1','gate','pgate','bstep','gdoor','tactile'))
    protected.extend(g.union(ramp).buffer(1.15) for g,_,ramp in P.items)
    protected.extend(sh.Point(p['door']).buffer(2.35) for p,g in t._rows('房子') if p.get('door'))
    routes=json.loads((D/'地图/道路高度.json').read_bytes())['道路']
    protected.extend(sh.LineString(np.array(r['线形'])[:,:2]).buffer(r['宽']/2+1.35)
                     for r in routes if r['种类'] in ('path','trail','steps') and len(r['线形'])>1)
    if hasattr(P,'stairs'): protected.append(P.stairs.buffer(.8))
    if hasattr(t,'snow_openings'): protected.append(t.snow_openings.buffer(.75))
    return sh.union_all(protected)


def build(t,P,D):
    from snowdrifts import build as wall_drifts
    stats={'bank_faces':wall_drifts(t,P,D)}
    blocked=exclusions(t,P,D)
    # Keep the banks away from the kerb face, which stays open for pedestrians.
    perimeter=P.pavement.buffer(.05).buffer(-.05).boundary
    perimeter=perimeter.intersection(P.side.buffer(.13)).difference(blocked)
    terrain=P.pavement.union(blocked)
    sh.prepare(terrain)
    markers=Frame(key='Paint')
    count=posts=0
    for line in sh.get_parts(sh.line_merge(perimeter)):
        if line.length<2.65:continue
        s=np.linspace(0.,line.length,int(math.ceil(line.length/.37))+1)
        xy=sh.get_coordinates(sh.line_interpolate_point(line,s))
        tangent=np.gradient(xy,axis=0)
        n=np.column_stack((-tangent[:,1],tangent[:,0]))/np.maximum(np.linalg.norm(tangent,axis=1)[:,None],1.e-6)
        if sh.contains_xy(P.pavement,*(xy+n*.32).T).mean()>.5:n=-n
        x,y=xy.T
        taper=np.clip(np.minimum(s,line.length-s)/1.36,0,1)
        width=np.clip(1.03+.32*wind(x,y,3.7)+.12*wind(x,y,.82),.59,1.47)
        # Fit the full shoulder between the pedestrian edge and the closest obstacle.
        for w in (1.46,1.06,.74,.45,.20):
            width=np.where(sh.contains_xy(terrain,*(xy+n*w).T),np.minimum(width,w-.08),width)
        taper*=np.clip((width-.22)/.46,0,1)
        if taper.max()<.48: continue
        height=taper*np.clip(.69+.39*wind(x,y,2.67)+.16*wind(x,y,.64),.2,1.2)
        z=P.walk(*(xy-n*.07).T)
        strips=[]
        for f,rise in ((-.072,0),(.08,.43),(.22,.81),(.41,1),(.62,.87),(.83,.46),(1.,0)):
            q=xy+n*(width*f)[:,None]
            bed=t.ground(*q.T)
            ground=z+(bed-z)*max(0,f)
            crest=height*rise*(.95+.05*np.cos(s*3.72+f*6.))
            strips.append(np.column_stack((q,ground+crest-(.063 if rise==0 else .0))))
        for j,(l,r) in enumerate(zip(strips,strips[1:])):
            batch=np.stack((l[:-1],l[1:],r[1:],l[:-1],r[1:],r[:-1]),axis=1)
            batch=batch[(height[:-1]+height[1:])>.04].reshape(-1,3,3)
            flip=np.cross(batch[:,1]-batch[:,0],batch[:,2]-batch[:,0])[:,2]<0
            batch[flip]=batch[flip,::-1]
            st._geometry('SnowDrift',batch,('dbe7f1','e8eff9','f4f7fa','f5f9fc','edf4fb','e2edf5')[j])
        count+=1
        for pos in np.arange(min(4.,line.length*.5),line.length-1.,17.):
            i=np.argmin(abs(s-pos))
            if height[i]<.18:continue
            a,b=xy[i]+n[i]*.17
            for band in range(6):
                low=z[i]-.10+band*.35
                markers.rod((a,b,low),(a,b,low+.35),.037,'c7453d' if band%2 else 'f8f3e9',n=8)
            posts+=1
    stats.update(banks=count,posts=posts,heated_m2=round(P.wet.area,1),swept_m2=round(P.swept.area,1),
                 lanes_m2=round(sum(g.area for g in P.lanes.values()),1))
    return stats
