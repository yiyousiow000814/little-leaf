"""Retaining sections at the surveyed edge of a parking apron or hill path.

All distances in map metres. prepare runs once, before the terrain is written.
The one-metre terrain is only the substrate. The actual change of level is
drawn in build as a wall with a vertical face, coping and a graded verge.
"""
import numpy as np
import shapely as sh
from mesh import Frame, collision

THICK = .28
COPING = .09
BENCH = 1.50
BLEND = 2.2
# Ground cover, independent of roof snow or the region's name.
SNOW = {'雪山村庄'}


def _obstacles(t, platforms):
    # Leave the entire drive, entries, rail, bridge and tunnel mouths open.
    block = [g for p,g in t.paves]
    for p,g in t._rows('房子'):
        block.append(g.buffer(.22))
        if p.get('door'):
            block.append(sh.Point(p['door']).buffer(1.52))
    for p,g in t._rows('小物件'):
        if p.get('kind') in ('entry', 'dropk', 'dropw','drive','tactile'):
            block.append(g.buffer(1.4))
    for layer, margin in [('桥和隧道',2.3), ('铁路',2.1)]:
        block.extend(g.buffer(margin) for p,g in t._rows(layer))
    for p,g in getattr(t,'plots',()):
        if p['kind'] in ('step','platform','deck','water','plaza','pkwalk','walk'):
            block.append(g)
    block.extend(sh.get_parts(platforms))
    return sh.STRtree(block)


def _edges(geometry, trail):
    # Split a straight run into equal panels. Adjacent panels use the exact
    # same bisector and post at corners, including the last/first seam.
    for part in sh.get_parts(sh.orient_polygons(geometry)):
        if part.geom_type != 'Polygon' or part.area < .4:
            continue
        for ring in (part.exterior,*part.interiors):
            xy = np.array(ring.simplify(.045 if trail else .008).coords)[:-1,:2]
            xy = xy[np.linalg.norm(np.roll(xy,-1,0)-xy,axis=1)>.025]
            if len(xy)<3:
                continue
            vec = np.roll(xy,-1,0)-xy
            length = np.linalg.norm(vec,axis=1)
            normal = vec[:,::-1]*[1,-1]/np.maximum(length[:,None],.001)
            prev = np.roll(normal,1,0)
            miter = (normal+prev)/np.maximum(1+(normal*prev).sum(1),.55)[:,None]
            count = np.maximum(1,np.rint(length/2.4).astype(int))
            side = np.repeat(np.arange(len(count)),count)
            k = ((np.arange(len(side))-np.repeat(np.cumsum(count)-count,count))/count[side])[:,None]
            inner = xy[side]+k*vec[side]
            direction = miter[side]*(1-k)+miter[(side+1)%len(xy)]*k
            yield inner, direction, side, normal[side]


def _blocked(tree, geometries, distance=0.):
    busy = np.zeros(len(geometries),bool)
    if distance:
        busy[tree.query(geometries,predicate='dwithin',distance=distance)[0]]=True
    else:
        busy[tree.query(geometries,predicate='intersects')[0]]=True
    return busy


def _next(x):
    return np.roll(x,-1,0)


def _pair(x):
    return np.stack((x,_next(x)),1)


def _profiles(t,P,geometry,block,fences,trail,alpine):
    for q,m,side,n in _edges(geometry,trail):
        mid = (q+_next(q))*.5
        # Sample slightly into the surface, not exactly on the overlay line.
        test = mid-.11*n
        ground = t._sample(P.raw,*(mid+n*(1.55 if trail else .64)).T)
        if trail:
            level = t.road(*test.T)
        else:
            level = P.at(*test.T)
        drop = ground-level
        keep = (np.abs(drop)>.60) if trail else ((drop>.22)|(drop<-.40))
        if not keep.any():
            continue
        face = q+THICK*m
        # The positive setback avoids classifying their own apron as a clash.
        band = sh.polygons(np.stack((q+.015*m,_next(q+.015*m),_next(face+.04*m),face+.04*m),1))
        keep &= ~_blocked(block,band)
        keep &= np.sum((_next(q)-q)*(_next(face)-face),axis=1)>.001
        if not keep.any():
            continue
        # Estimate the level at each corner from the two adjoining faces.
        if trail:
            base=t.road(*q.T)
        else:
            base=P.at(*(q-m*.025).T)
            alt=np.where(np.isfinite(level),level,np.roll(level,1))
            base=np.where(np.isfinite(base),base,alt)
        near=t._sample(P.raw,*(q+m*(1.55 if trail else .64)).T)
        rise=np.maximum(0.,near-base)
        rise=np.where(keep|np.roll(keep,1),rise,0.)
        # A crest in the middle of a side must not make the cap undulate.
        # Use one slope and carry the end heights around both corners.
        up=np.where(keep,np.maximum(drop,0.),0.)
        rise=np.maximum(rise,np.maximum(up,np.roll(up,1))*.75)
        corner=np.flatnonzero(np.r_[True,np.diff(side)!=0])
        idx=np.r_[corner,len(q)]
        r=np.interp(np.arange(len(q)),idx,np.r_[rise[corner],rise[0]])
        base=np.interp(np.arange(len(q)),idx,np.r_[base[corner],base[0]])
        cable=alpine and not trail and np.min(np.linalg.norm(q-[11600.,2841.],axis=1))<8.
        if cable:
            # Tie both ends of the bench into the hillside wherever terrain
            # would otherwise stand above the capped lower wall.
            back=t._sample(P.raw,*(q+(2*THICK+BENCH)*m).T)
            high=np.maximum(back-base,r)
            high=np.interp(np.arange(len(q)),idx,np.r_[high[corner],high[0]])
            two=keep & (drop>.22) & (np.maximum(high,_next(high))>2.4)
            shifted=q+(THICK+BENCH)*m
            end=shifted+THICK*m
            two &= ~_blocked(block,sh.polygons(np.stack((face,_next(face),_next(end),end),1)))
            two &= np.sum((_next(q)-q)*(_next(end)-end),axis=1)>.01
            ledge = two|np.roll(two,1)
            r=np.where(ledge,np.maximum(.18,high*.5),r)
        else:
            two=np.zeros(len(q),bool)
        h=base+np.clip(r,.10,2.60)
        if cable and np.any(two):
            # The two snow shelves share a horizontal coping on each tier.
            level=np.min(base[ledge])+1.49
            h[ledge]=level
        use=keep&np.isfinite(h)&np.isfinite(_next(h))
        low=np.maximum(h-2.60,np.minimum(base,near)-.14)
        for tier in (0,1):
            here=use if not tier else use&two
            if not here.any():
                continue
            outer=q if not tier else shifted
            cap=h if not tier else h+np.clip(base+high-h,.16,2.60)
            if tier and cable:
                cap[:]=level+1.49
            toe=low if not tier else np.maximum(h-.11,cap-2.60)
            run=sh.linestrings(_pair(outer+.14*m))
            rail=(np.abs(drop)>1. if not tier else cap-h>1.)&~_blocked(fences,run,.47)
            if cable:
                rail |= two
            # A stair riser or service entrance may split a side.
            for i in np.flatnonzero(here):
                j=(i+1)%len(q)
                points=[i,j]
                yield (outer[points],m[points],cap[points],toe[points],
                       bool(rail[i]), bool(two[i] and not tier), trail,tier,drop[i]>.0)

def _nearest(axes,xy):
    # Nearest wall segment, signed lateral offset and continuous station.
    p=sh.points(xy)
    k=axes.nearest(p)
    edge=sh.get_coordinates(axes.geometries[k]).reshape(-1,2,2)
    u=edge[:,1]-edge[:,0]
    length=np.maximum(.001,np.linalg.norm(u,axis=1))
    rel=xy-edge[:,0]
    side=(rel*u[:,::-1]*[1,-1]).sum(1)/length
    a=np.clip((rel*u).sum(1)/length**2,0,1)
    return k,side,a,np.linalg.norm(rel-a[:,None]*u,axis=1)


def _substrate(t,P,panels,block):
    axes=sh.STRtree([sh.LineString(q) for q,*_ in panels])
    caps=np.array([p[2] for p in panels])
    feet=np.array([p[3] for p in panels])
    cut=np.array([p[-1] for p in panels])
    terrace=np.array([p[5] for p in panels])
    def wall_top(x,y):
        shape=np.broadcast_shapes(np.shape(x),np.shape(y))
        points=np.column_stack([i.ravel() for i in np.broadcast_arrays(x,y)])
        k,s,a,d=_nearest(axes,points)
        h=caps[k,0]*(1-a)+caps[k,1]*a
        return np.where((s>-.2)&(d<.49),h,np.nan).reshape(shape)
    t.wall_top=wall_top
    # Keep raster triangles below the vertical face. Restore soil at the back
    # with a fitted mesh; exact road, footpath and house samples stay untouched.
    x0,y0,x1,y1=t.bounds
    centres=np.stack([q.mean(0) for q,*_ in panels])
    nearby=np.unique((np.rint(centres[:,None,:])+np.mgrid[-5:6,-5:6].reshape(2,-1).T).reshape(-1,2).astype(int),axis=0)
    x,y=nearby.T
    nearby=nearby[(x>=x0)&(x<=x1)&(y>=y0)&(y<=y1)]
    k,s,a,d=_nearest(axes,nearby)
    take=(s>=-.05)&(d<THICK+BLEND)&~_blocked(block,sh.points(nearby))
    if not take.any():
        return
    x,y=nearby[take].T
    ij=(y-y0,x-x0)
    old=t._bed[ij]
    h=caps[k,0]*(1-a)+caps[k,1]*a
    lo=feet[k,0]*(1-a)+feet[k,1]*a
    w=np.clip((d-THICK)/BLEND,0.,1.)
    w=w*w*(3-2*w)
    edge=np.where(cut[k],h-.08,lo+.13)
    edge=np.where(terrace[k],h-.09,edge)
    original=P.raw[ij]
    smooth=edge[take]+w[take]*(original-edge[take])
    # The adjacent raster vertex can affect the inside face out to sqrt(2) m.
    # Keep the wall cut clear of this interpolation on the uphill side.
    ground=np.where((d[take]<1.42)&cut[k[take]],np.minimum(smooth,lo[take]+.02),smooth)
    t._surface[ij]=np.where(abs(t._surface[ij]-old)<.01,ground,t._surface[ij])
    t._bed[ij]=ground


def _yard_cut(t,P):
    # At the Fire Street pair of drives the original ridge sits five metres
    # above the apron just inside the chalet footprint. Cut a narrow shelf
    # there as well, so its masonry plinth replaces the exposed raster peaks.
    for pad,plane,_ in P.items:
        if not pad.covers(sh.Point(11457.3,3158.7)):
            continue
        x0,y0,x1,y1=t.bounds
        a,b,c,d=pad.buffer(9).bounds
        y,x=np.mgrid[max(int(b),y0):min(int(d)+1,y1+1),max(int(a),x0):min(int(c)+1,x1+1)]
        ix=y-y0,x-x0
        along=(x-11457.3)*.974-(y-3158.7)*.227
        across=(y-3158.7)*.974+(x-11457.3)*.227
        # Continue the bench past the chalet corner. Along the climbing path
        # the shoulder rises at one grade and rejoins its uphill edge.
        ceiling=290.27+.066*along+.68*np.maximum(along-7.6,0.)
        ceiling+=.53*np.maximum(abs(across)-6.30,0.)**2
        ceiling+=.40*np.maximum(1.-along,0.)**2
        protected=t._mask([(g,1) for _,g in t.paves])[ix]>0
        ceiling=np.where(protected,np.inf,ceiling)
        P.raw[ix]=np.minimum(P.raw[ix],ceiling)
        old=t._bed[ix]
        ground=np.minimum(old,ceiling-.04)
        t._surface[ix]=np.where(abs(t._surface[ix]-old)<.01,ground,t._surface[ix])
        t._bed[ix]=ground


def _return_walls(sections,block):
    # Continue both outside corners of the cut along the alignments of the
    # two snow yards. The north return stops short of the neighbouring car,
    # the south return stops before the pedestrian ramp.
    centre=np.array([11457.3,3158.7])
    back=np.array([.974,-.227])
    for q,m,h,lo,_,_,trail,_,cut in sections.copy():
        if trail or not cut:
            continue
        for i,end in enumerate(q):
            if np.linalg.norm(end-centre)>1.80:
                continue
            normal=np.sign(end[1]-centre[1])*np.array([.227,.974])
            extent=4.21 if i==0 else 4.18
            a=end.copy()
            u=h[i]
            for dist in (.5,1.):
                b=end+normal*extent*dist
                z=h[i]-.32*dist
                outer=np.stack((b,a) if i==0 else (a,b))
                ray=np.stack([back,back])
                alt=np.array((z,u) if i==0 else (u,z))
                if block.query(sh.LineString(outer+.12*back+.16*normal),predicate='dwithin',distance=.09).size:
                    break
                sections.append((outer,ray,alt,alt-2.6,True,False,False,0,True))
                a,u=b,z


def _grade_backfill(t,P,sections,block):
    # Continue the upper shelf into a 1:1.5 snow slope, respecting paths
    # and foundations, before fitting the finely sampled skin at the coping.
    upper=[p for p in sections if p[7]]
    if not upper:
        return
    lines=[sh.LineString(q+THICK*m) for q,m,*_ in upper]
    edge=sh.union_all(lines)
    a,b,c,d=edge.buffer(14).bounds
    x0,y0,x1,y1=t.bounds
    y,x=np.mgrid[max(int(b),y0):min(int(d)+1,y1+1),max(int(a),x0):min(int(c)+1,x1+1)]
    pts=sh.points(x.ravel(),y.ravel())
    dist=sh.distance(pts,edge)
    free=(dist<14)&~_blocked(block,pts)
    ij=y.ravel()[free]-y0,x.ravel()[free]-x0
    cap=min(p[2].min() for p in upper)
    limit=cap+dist[free]/1.5
    old=t._bed[ij]
    corrected=np.minimum(limit,old)
    t._surface[ij]=np.where(abs(t._surface[ij]-old)<.01,corrected,t._surface[ij])
    t._bed[ij]=corrected
    P.raw[ij]=np.minimum(P.raw[ij],limit)


def _terrace_cut(t,sections,block):
    # No terrain triangle may rise through the walkable bench, even where
    # the original surface climbs several metres within a single grid cell.
    x0,y0,x1,y1=t.bounds
    for q,m,h,lo,_,bench,_,tier,_ in sections:
        if not bench and not tier:
            continue
        edge=q+m*(THICK+BENCH if bench else THICK)
        band=sh.Polygon([*q,*edge[::-1]])
        a,b,c,d=band.buffer(1.44).bounds
        y,x=np.mgrid[max(int(b),y0):min(int(d)+1,y1+1),max(int(a),x0):min(int(c)+1,x1+1)]
        points=sh.points(x.ravel(),y.ravel())
        ok=(sh.distance(points,band)<1.43)&~_blocked(block,points)
        ij=y.ravel()[ok]-y0,x.ravel()[ok]-x0
        limit=(h if bench else lo).min()-.14
        old=t._bed[ij]
        adjusted=np.minimum(limit,old)
        t._surface[ij]=np.where(abs(t._surface[ij]-old)<.01,adjusted,t._surface[ij])
        t._bed[ij]=adjusted


def prepare(t,P,D):
    """Run after the platform and street fits, before any mesh is baked."""
    apron=sh.union_all([g.union(r) for g,_,r in P.items])
    path=sh.union_all([g for p,g in t.paves if p['material']=='步道红砖'])
    block=_obstacles(t,apron)
    fences=sh.STRtree([g for p,g in t._rows('线状物')
                       if p['kind'] in ('fence','mudwall','lowwall','whitewall','wall2','stonewall')])
    sections=[]
    for trail,shape in [(False,apron),(True,path)]:
        sections.extend(_profiles(t,P,shape,block,fences,trail,D.name=='雪山村庄'))
    if D.name=='雪山村庄':
        _return_walls(sections,block)
    P.wall_sections=sections
    P.wall_block=block
    if sections:
        if D.name=='雪山村庄':
            _grade_backfill(t,P,sections,block)
        _substrate(t,P,sections,block)
        if D.name=='雪山村庄':
            _yard_cut(t,P)
            _terrace_cut(t,sections,block)
    else:
        t.wall_top=lambda x,y:np.full(np.broadcast_shapes(np.shape(x),np.shape(y)),np.nan)
    return len(sections)


def _solid(f,footprint,low,high,colour,lid):
    # The two outer points are ordered backwards for a closed solid.
    lo=[(*v,h) for v,h in zip(footprint,low[[0,1,1,0]])]
    hi=[(*v,h) for v,h in zip(footprint,high[[0,1,1,0]])]
    for j in range(4):
        f.q(lo[j],lo[j-1],hi[j-1],hi[j],colour,True)
    if lid:
        f.q(*hi[::-1],lid,True)


def _rail(f,q,h,seen):
    for a,z in zip(q,h):
        k=tuple(np.round(a,3))
        if k in seen:
            continue
        seen.add(k)
        f.b(*a,z+.56,.115,.115,1.14,'79523b')
        f.b(*a,z+1.14,.14,.14,.052,'c6a276')
    a,b=q
    for u in (.38,.73,1.10):
        f.rod((*a,h[0]+u),(*b,h[1]+u),.054 if u>1 else .038,'ab7751',n=6)
    v,w=(*a,h[0]),(*b,h[1])
    r,s=(*a,h[0]+1.14),(*b,h[1]+1.14)
    collision.extend(((v,w,s),(v,s,r)))


def _verge(t,P,panels,snow):
    """A ruled strip joins each side, including mitred corner cross-sections."""
    import streets
    if not panels:
        return
    q=np.stack([p[0] for p in panels])
    m=np.stack([p[1] for p in panels])
    cap=np.stack([p[2] if p[-1] else p[3]+.17 for p in panels])
    bench=np.array([p[5] for p in panels])
    if snow and any(p[7] for p in panels):
        # Long alpine panels can bridge several terrain triangles. Sample
        # their backfill along the wall too so peaks do not pierce the bank.
        dense=np.array([p[7] for p in panels],bool)
        parts=np.where(dense,np.ceil(np.linalg.norm(q[:,1]-q[:,0],axis=1)/.21).astype(int),1)
        parts=np.maximum(1,parts)
        section=np.repeat(np.arange(len(q)),parts)
        first=np.repeat(np.cumsum(parts)-parts,parts)
        f=(np.arange(len(first))[:,None]-first[:,None]+np.array([0,1]))/parts[section,None]
        def refine(values):
            a,b=values[section,0],values[section,1]
            frac=f if a.ndim==1 else f[:,:,None]
            return a[:,None]+frac*(b-a)[:,None]
        q,m,cap,bench=refine(q),refine(m),refine(cap),bench[section]
    else:
        section=np.arange(len(q))
    # Blend back to the real terrain. Intermediate stations carry a level
    # shelf where there is a second wall. Avoid crossing concave mitres.
    length=np.where(bench,BENCH+.043,BLEND)
    samples=23 if snow and any(p[7] for p in panels) else 7
    run=length[:,None]
    if samples>7:
        x,y=q.transpose(2,0,1)
        run=run+np.array([p[7] for p in panels])[section,None]*(1.24+.12*np.sin(x*2.4+y*1.8)+.08*np.cos(x*4.1-y*3.5))
    xy=q[:,:,None,:]+m[:,:,None,:]*(THICK-.013+run[:,:,None,None]*np.linspace(0,1,samples)[None,None,:,None])
    x,y=xy.reshape(-1,2).T
    raw=t._sample(P.raw,x,y).reshape(xy.shape[:-1])
    bed=t.ground(x,y).reshape(raw.shape)
    w=np.linspace(0,1,samples)
    w=w*w*(3-2*w)
    z=cap[:,:,None]-.048
    z=np.where(bench[:,None,None],z,z+w[None,None,:]*(raw-z))
    if snow:
        # Bridge the lowered raster at the back of the terrace. Smooth
        # the climb rather than copying the one-metre steps of the DEM.
        tier=np.array([p[7] for p in panels],bool)[section]
        f=np.linspace(0.,1.,samples)
        grade=cap[:,:,None]-.038+run[:,:,None]*f/1.5
        bank=np.maximum(np.minimum(grade,raw+.10),bed+.097)
        z=np.where(tier[:,None,None],bank,z)
        bench=bench|tier
    z=np.where(bench[:,None,None],z,np.maximum(z,bed+.024))
    edge=np.concatenate((xy,z[...,None]),axis=-1)
    A,B=edge[:,0,:-1],edge[:,1,:-1]
    C,E=edge[:,1,1:],edge[:,0,1:]
    tri=np.stack([np.stack((A,B,C),2),np.stack((A,C,E),2)],2).reshape(-1,3,3)
    a,b,c=tri.transpose(1,0,2)
    area=(b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(c[:,0]-a[:,0])*(b[:,1]-a[:,1])
    tri=tri[area<-.0001]
    keep=~_blocked(P.wall_block,sh.polygons(tri[:,:,:2]))
    streets._geometry('SandRoad' if snow else 'Paving',tri[keep,::-1],
                      'eef2f7' if snow else '9aa56b',True)


def build(t,P,D):
    snow=D.name in SNOW
    f=Frame(key='Stone')
    rail=Frame(key='Timber')
    posts=set()
    stats=dict(walls=0,rails=0,terraces=0,paths=0)
    for q,m,h,lo,safety,bench,trail,tier,cut in P.wall_sections:
        a,b=q
        c,d=q+m*THICK
        body=('a9a59e','b2ada5','a19d96')[stats['walls']%3]
        # The interior side of the run is on the left of the oriented ring.
        _solid(f,[a,b,d,c],lo,h-COPING,body,None)
        _solid(f,[a,b,d+.027*m[1],c+.027*m[0]],h-COPING,h,
               'ccd6df' if snow else 'cbc6bc','f3f6fa' if snow else 'd6d2ca')
        stats['walls']+=1
        stats['paths']+=int(trail)
        stats['terraces']+=tier
        if safety:
            _rail(rail,q+m*THICK/2,h,posts)
            stats['rails']+=1
    _verge(t,P,[p for p in P.wall_sections if p[-1]],snow)
    if D.name=='雪山村庄':
        # On the downhill side the surveyed snow sometimes falls away faster
        # than the 2.6 m wall limit. Build a toe bank under the exposed edge.
        downhill=[]
        for p in P.wall_sections:
            q,m,cap,toe=p[:4]
            if p[-1]:
                continue
            edge=q+m*THICK
            probes=np.vstack([edge,edge.mean(0)])
            if np.any(t.ground(*probes.T)<np.r_[toe,toe.mean()]+.05):
                downhill.append(p)
        _verge(t,P,downhill,snow)
        stats['toe_banks']=len(downhill)
    return stats
