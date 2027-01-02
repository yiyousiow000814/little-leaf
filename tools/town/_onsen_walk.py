"""Grade and walking surfaces specific to the surveyed hot-spring valley."""
from math import ceil
import json
import numpy as np
import shapely as sh
from scipy.ndimage import gaussian_filter as blur
from mesh import Frame


def axes(t):
    rows=json.loads((t._dir/'道路高度.json').read_bytes())['道路']
    roads=list(t._rows('道路'))
    for (_,axis),row in zip(roads,rows,strict=True):
        assert np.linalg.norm(np.subtract(axis.coords[0],row['线形'][0][:2]))<.2
        yield row,axis


def crown(t,dist):
    """Extend the nearest surveyed section to the full paving edge.

    In particular the blue-stone lane doubles back at its upper end on a
    shared landing. A single height must serve both directions there.
    """
    y,x=np.nonzero(dist<=6.8)
    pts=np.column_stack((x+t.bounds[0],y+t.bounds[1]))
    pedestrian=t._mask((g,1) for p,g in t.paves if p['material']=='步道红砖')[y,x]>0
    best=np.full(len(x),100.)
    z=t._road[y,x].copy()
    for i,(row,axis) in enumerate(axes(t)):
        kind=row['种类']
        if kind=='steps':continue
        half=row['宽']*.5+row['人行道宽']
        a,b,c,d=axis.bounds
        span=half+9.
        ids=np.flatnonzero((pts[:,0]>a-span)&(pts[:,0]<c+span)&
                           (pts[:,1]>b-span)&(pts[:,1]<d+span))
        if not len(ids):continue
        sample=np.asarray(row['线形'])
        h=sample[:,2]
        s=sh.line_locate_point(axis,sh.points(sample[:,:2]))
        s=np.maximum.accumulate(s)
        if row['名字']=='青石坡':
            # Top return and adjacent side lane share 77.32 m. Keep the
            # centre line and grade the approach up to this datum.
            s=np.array([0.,32.5,60.,112.,axis.length])
            h=np.array([77.32,77.32,67.04,53.28,49.41])
        if i in (1,5):
            # Both stubs continue the spur's level footprint (4-6 m).
            h=np.repeat(74.05 if i==1 else 77.32,len(h))
        if i in (19,31):
            # Two arms of the east Y fork diverge in grade. Keep the
            # broad shared pavement on one landing before separating them.
            if i==19:
                s=np.array([0.,11.,83.,96.,axis.length])
                h=np.array([63.1,63.1,76.1,76.7,76.2])
            else:
                s=np.array([0.,10.4,axis.length])
                h=np.array([63.1,63.1,49.1])
        if i==18:
            s=np.array([0.,22.,36.,65.,axis.length])
            h=np.array([67.04,67.1,67.55,72.4,72.4])
        if i==6:
            h=np.linspace(67.15,63.15,len(s))
            s=np.linspace(0.,axis.length,len(s))
        point=sh.points(pts[ids])
        radius=sh.distance(axis,point)
        chain=sh.line_locate_point(axis,point)
        rank=radius-.44*half
        if kind in ('path','track','trail'):
            rank+=np.where(pedestrian[ids],-5.,5.5)
        # Keep the primary valley roads continuous through narrow driveways.
        if row['名字'] in ('石板路口','温泉坡'):
            rank-=1.34
        if i in (14,15):
            rank-=.76
        # Restrict interpolation outside narrow pavement to the nearby
        # surface, not to an unrelated path on the far side of a hairpin.
        rank+=np.maximum(radius-half,0.)*3.3
        take=(rank<best[ids])&(radius<half+7.)
        idx=ids[take]
        best[idx]=rank[take]
        z[idx]=np.interp(chain[take],s,h)
    # The axis doubles back, but the mapped carriageway forms a much
    # wider turning head. Carry the shared level across the entire loop.
    x0,y0=pts.T
    wt=t._fade(np.maximum.reduce([7032-y0,y0-7044,23058-x0,x0-23080]),0.,5.)
    z=z+(77.32-z)*wt
    survey=list(axes(t))
    for i in (22,23):
        # At the stem of an offset dead-end use the same plane through
        # the full turning area, including the corners outside half width.
        start=np.array(survey[i][1].coords[0])
        end=np.array(survey[i][1].coords[-1])
        run=end-start
        depth=np.clip((pts-start)@run/np.dot(run,run),0.,1.)
        d=np.linalg.norm(pts-start-depth[:,None]*run,axis=1)
        h=(79.15 if i==22 else 77.14)-depth*2.2
        z+=(h-z)*t._fade(d,6.8,11.)
    hub=np.hypot(x0-23380.4,y0-6800.1)
    z+=(69.86-z)*t._fade(hub,8.,20.)
    target=t._road.copy()
    target[y,x]=z
    # A short filter rounds the ties near competing side-road axes. Keep
    # the unpaved hillside out of the interpolation at the outside edge.
    mask=(dist<=5.9).astype(float)
    area=blur(mask,1.06)
    z=blur(target*mask,1.06)/np.maximum(area,.001)
    z+=.32*(blur(z,.83)-z)
    t._road+=(z-t._road)*t._fade(dist,4.1,5.8)


def _slice(t,axis,margin):
    a,b,c,d=axis.bounds
    x,y,_,_=t.bounds
    sl=np.s_[max(0,int(b)-y-margin):int(d)-y+margin+2,
             max(0,int(a)-x-margin):int(c)-x+margin+2]
    j,i=np.mgrid[sl]
    return sl,sh.points(i+x,j+y)


def _bank(t,axis,lo,hi,start,end,n):
    """Each U-turn uses all three lanes of the same 3 m footpath. Wider
    shared landings let short flights climb in a very narrow right of way."""
    t.valley_steps.append((axis,lo,hi,start,end,n))
    sl,pts=_slice(t,axis,7)
    s=sh.line_locate_point(axis,pts)
    reach=sh.distance(pts,axis)
    stride=(hi-lo)/n
    k=np.clip(np.floor((s-lo)/stride),0,n-1)
    floor=start+(end-start)*np.where(end>start,k,k+1.)/n
    blend=t._fade(reach,2.65,5.5)*t._fade(np.maximum(lo-s,s-hi),.45,1.75)
    bed=t._bed[sl]
    bed-=np.maximum(0.,bed-floor+.17)*blend
    t._surface[sl]+=blend*(np.interp(s,[lo,hi],[start,end])-t._surface[sl])
    from shapely.ops import substring
    return substring(axis,lo,hi).buffer(1.65,cap_style='flat')


def prepare_walks(t):
    t.valley_steps=[]
    roads=list(axes(t))
    # Lift the herb staircase only after the crosswalk. A 40 m rise cannot
    # fit along the 59 m run with safe 30 cm treads, hence the return flights.
    _,a=roads[13]
    herb=_bank(t,a,10.7,a.length,37.12,77.38,7)
    _,b=roads[3]
    # The cable station approach drops over 30 m in 70 m. Retain its junction
    # with the lower walk on a shared landing.
    high=_bank(t,b,9.8,66.6,125.67,97.86,6)
    cut=high.union(herb)
    t.paves=[(p,g.difference(cut) if p['material']=='步道红砖' else g) for p,g in t.paves]
    # Flatten the first landing from the crosswalk lip to the first riser.
    sl,points=_slice(t,a,4)
    line=sh.line_locate_point(a,points)
    reach=sh.distance(a,points)
    wt=t._fade(reach,1.8,3.6)*t._fade(abs(line-9.3),2.4,3.9)
    t._bed[sl]+=(36.87-t._bed[sl])*wt
    t._surface[sl]+=(37.05-t._surface[sl])*wt
    floors={key:z for key,z,*_ in json.loads((t._dir/'房子高度.json').read_bytes())['房子']}
    pavement=sh.union_all([g for _,g in t.paves])
    for p,g in t._rows('房子'):
        if not p.get('door'):continue
        door=np.array(p['door'])
        direction=door-np.array(g.centroid.coords[0])
        direction/=np.linalg.norm(direction)
        sl,pts=_slice(t,sh.Point(door),6)
        pad=sh.LineString([door-.28*direction,door+1.22*direction])
        # Defer crowded entrances to the building pass. Do not bury
        # an existing sidewalk under fill for a reserved foundation.
        clearance=pad.distance(pavement)
        if clearance<2.1 and p['id'] not in (226,13161,13166):continue
        factor=t._fade(sh.distance(pts,pad),1.32,min(3.6,max(2.,clearance)))
        z=floors[p['id']]-.09
        t._bed[sl]+=(z-t._bed[sl])*factor
        t._surface[sl]+=(z-t._surface[sl])*factor


def _retaining(t,occupied,walk,counts):
    """Cut masonry flush against exposed outside edges. Avoid crossing ramps,
    property access, stairs and the bridge decks, which have their own rails."""
    stone=Frame(key='Stone')
    wood=Frame(key='Timber')
    side=sh.union_all([g for p,g in t.paves if p['material']=='人行道石板'])
    skip=[g.buffer(1.65) for p,g in t._rows('桥和隧道') if p['on']=='road']
    skip.extend(g.buffer(.46) for p,g in t.plots if p['kind'].startswith('dv') or
                p['kind'] in ('pkwalk','parking','platform','plaza','deck'))
    skip.extend(sh.Point(p['door']).buffer(1.35) for p,g in t._rows('房子') if p.get('door'))
    skip.extend(sh.Point(g.coords[0]).buffer(1.58) for p,g in t._rows('小物件')
                if p['kind'].startswith(('drop','zeb')))
    skip.extend(axis.buffer(1.8) for i,(_,axis) in enumerate(axes(t)) if i in (3,13,17,29))
    avoid=sh.union_all(skip)
    sh.prepare(avoid)
    sh.prepare(side)
    guards=[]
    paths=sh.orient_polygons(occupied)
    for ring in sh.get_rings(sh.get_parts(paths)):
        if ring.length<3:continue
        # Tangents use the actual polygon, including material-independent corners.
        stations=np.linspace(0,ring.length,ceil(ring.length/.84)+1)
        xy=sh.get_coordinates(sh.line_interpolate_point(ring,stations))
        tan=np.gradient(xy,axis=0)
        norm=tan[:,[1,0]]*[1,-1]/np.maximum(.001,np.linalg.norm(tan,axis=1)[:,None])
        inward=xy-.115*norm
        walk_here=sh.contains_xy(side,*inward.T)
        z=np.where(walk_here,walk(*inward.T),t.road(*inward.T))
        outward=xy+norm*2.65
        base=np.minimum(t.ground(*outward.T),t.ground(*(xy+norm*1.12).T))
        # Roads along the river need a rail even where the cut is slightly
        # set back from the edge and the surveyed drop is just beyond 2.65 m.
        river=sh.contains_xy(t.wet,*(xy+norm*5.05).T)
        below=z-np.where(river,np.minimum(base,t.water(*(xy+norm*5.05).T)),base)
        rise=np.abs(np.gradient(z,stations))
        good=((below>=.92)|(rise>.12)|river) & ~sh.contains_xy(avoid,*inward.T)
        good &= ~sh.contains_xy(occupied,*outward.T)
        active=np.flatnonzero(good[:-1]&good[1:])
        for patch in np.split(active,np.flatnonzero(np.diff(active)>1)+1):
            if len(patch)<2:continue
            last=patch[-1]+1
            pts=range(patch[0],last+1)
            guards.append(np.round(xy[patch[0]:last+1:1],2).tolist())
            for i in pts:
                x,y=inward[i]
                if i==last or (i-patch[0])%2==0:
                    wood.b(x,y,z[i]+.55,.116,.116,1.18,'66473c')
                    wood.b(x,y,z[i]+1.15,.15,.15,.054,'af8861')
                    wood.b(x,y,z[i]+.086,.19,.19,.21,'8d8577')
                if i==last:break
                for h,r,c in ((1.106,.057,'825c41'),(.523,.039,'9f7451')):
                    wood.rod((*inward[i],z[i]+h),(*inward[i+1],z[i+1]+h),r,c,n=6,solid=True)
                if max(below[i],below[i+1])<.91:continue
                def point(j,off,h):
                    return (*(xy[j]+norm[j]*off),h)
                for k in (0,.18):
                    stone.q(point(i,k,z[i]-.022),point(i+1,k,z[i+1]-.022),
                            point(i+1,k,base[i+1]-.46),point(i,k,base[i]-.46),
                            ('908a7e','89867f','8f8a82')[i%3])
                stone.q(point(i,0,z[i]-.022),point(i+1,0,z[i+1]-.022),
                        point(i+1,.18,z[i+1]-.022),point(i,.18,z[i]-.022),'bcb29f')
                counts['wall_metres']+=round(stations[i+1]-stations[i],3)
    counts['guard_runs']=guards
    counts['wall_metres']=round(counts['wall_metres'],2)


def _flights(t,axis,lo,hi,start,end,n,counts):
    """Three 96 cm lanes with paired landings at opposite ends of each run."""
    paving=Frame(key='Paving')
    stone=Frame(key='Stone')
    timber=Frame(key='Timber')
    total=round(abs(end-start)/.163)
    dz=(end-start)/total
    assert .15<=abs(dz)<=.17
    counts['treads']+=total
    counts['flights']+=3*n
    counts.setdefault('climbs',[]).append([*axis.interpolate(lo).coords[0],lo,hi,total,abs(dz)])
    axis_pts=sh.get_coordinates(axis)
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(axis_pts,axis=0),axis=1))]
    def pt(d,k,h):
        def xy(q):
            return np.array([np.interp(q,s,axis_pts[:,i]) for i in range(2)])
        tang=xy(d+.87)-xy(d-.87)
        cross=tang[::-1]*[-1,1]/np.linalg.norm(tang)
        return (*tuple(xy(d)+k*cross),h)
    def block(a,b,l,r,h,base,seq):
        sides=[pt(a,l,h),pt(a,r,h),pt(b,r,h),pt(b,l,h)]
        paving.q(*sides,('bdafa2','c0b8ab','c8bcae')[seq%3],True)
        base=h-.224
        timber.q(*[(*p[:2],base) for p in reversed(sides)],'624532')
        for j in range(4):
            v,w=sides[j-1],sides[j]
            stone.q(v,w,(*w[:2],base),(*v[:2],base),'847563')
        if b-a>.25 and b-a<.38:
            paving.q(pt(a,l,h+.004),pt(a,r,h+.004),pt(a+.035,r,h+.004),pt(a+.035,l,h+.004),'d9d3c1')
    if end>start:
        # Threshold from the stone pavement to the first resting platform.
        for j in range(5):
            a,b=np.linspace(7.94,lo,6)[j:j+2]
            z=37.065+j*.011
            block(a,b,-1.44,.06,z,z-.34,j)
        for i in (-1.53,.18):
            base=pt(lo-.38,i,start)
            stone.b(*base,.34,.34,.38,'817e74')
            wood=timber
            wood.rod(base,pt(lo-.38,i,start+1.43),.088,'74503b',n=8)
            wood.rod(pt(lo-.38,i,start+1.35),pt(lo-.38,i,start+1.5),.17,'483e3c',n=6)
            wood.rod(pt(lo-.38,i,start+1.5),pt(lo-.38,i,start+1.86),.13,'ffd79f',n=6)
            wood.rod(pt(lo-.38,i,start+1.86),pt(lo-.38,i,start+2.06),.28,'483c3d',r2=.06,n=6)
            wood.ball(*pt(lo-.38,i,start+2.09),.061,'c28c54')
    z=start
    for group,(a,b) in enumerate(zip(np.linspace(lo,hi,n+1),np.linspace(lo,hi,n+1)[1:])):
        sizes=np.diff(np.rint(np.linspace(0,total,3*n+1)).astype(int))[3*group:3*group+3]
        floor=min(z,z+sum(sizes)*dz)-.55
        for lane,size in enumerate(sizes):
            assert 3<=size<=12
            l=-1.44+.96*(2-lane if group%2 else lane)
            r=l+.96
            left=(b+a-size*.3)/2
            right=left+size*.3
            assert left-a>=1.2
            forward=lane!=1
            a0,b0=(left,right) if forward else (right,left)
            block(*( (a,left) if forward else (right,b) ),l,r,z,floor,0)
            seq=np.linspace(a0,b0,size+1)
            for j in range(size):
                z+=dz
                block(*sorted((seq[j],seq[j+1])),l,r,z,floor,j)
            block(*( (right,b) if forward else (a,left) ),l,r,z,floor,0)
            # Open the switchback on timber trestles instead of stacking
            # a 5.8 m masonry wall directly across the entrance.
            for side in (l+.065,r-.065):
                for u,h in ((a0,z-size*dz),(b0,z)):
                    timber.rod(pt(u,side,min(floor,t.ground(*pt(u,side,0)[:2])-.28)),pt(u,side,h-.2),.082,'694933',n=6)
                    timber.rod(pt(u,side,h-.38),pt(u,side,h-.2),.09,'997447',n=6)
                timber.rod(pt(a0,side,z-size*dz-.22),pt(b0,side,z-.22),.107,'76523a',n=6)
            for u,w,h in ((a,left,z-size*dz if forward else z),
                          (b,right,z if forward else z-size*dz)):
                outer=l+.065
                foot=min(floor,t.ground(*pt(u,outer,0)[:2])-.28)
                timber.rod(pt(u,outer,foot),pt(u,outer,h-.18),.082,'644832')
                timber.rod(pt(u,outer,h-.24),pt(w,outer,h-.24),.088,'7d5c3f')
                timber.rod(pt(u,outer,h-.28),pt(u,r,h-.28),.086,'6a4a38')
                entrance=(u==a and lane==0)
                exit_side=(u==b and lane==2)
                if not entrance and not exit_side:
                    for k in (l,r):
                        timber.rod(pt(u,k,h),pt(u,k,h+1.12),.048,'624537')
                    for k in (.5,1.11):
                        timber.rod(pt(u,l,h+k),pt(u,r,h+k),.044,'956640',n=6)
            for side in (l,r):
                def rail(i):
                    return pt(seq[i],side,z-dz*(size-i)+1.11)
                for j in range(0,size,4):
                    p1,p2=rail(j),rail(min(j+4,size))
                    timber.rod(p1,p2,.042,'8b6348',n=7,solid=True)
                    timber.rod((*p1[:2],p1[2]-1.14),p1,.045,'654637',n=6)
                p=rail(size)
                timber.rod((*p[:2],p[2]-1.14),p,.045,'654637',n=6)
            for side in (l,r):
                if abs(side)<1:continue
                for j,k in ((a,left),(right,b)):
                    h=z if (k==b)==forward else z-size*dz
                    timber.rod(pt(j,side,h+1.11),pt(k,side,h+1.11),.046,'886345',n=7)
                    timber.rod(pt(j,side,h),pt(j,side,h+1.11),.05,'70523c',n=6)
    assert abs(end-z)<1e-5


def _street_steps(t,walk,counts):
    # On Blue Stone Hill, keep the carriageway smooth. The stair sits
    # within the existing 2 m sidewalk, interrupted at the cross street.
    _,axis=list(axes(t))[14]
    stone=Frame(key='Stone')
    hand=Frame(key='Timber')
    paver=Frame(key='Paving')
    centre=4.25
    for lo,hi,side in ((39.6,58.9,-1),(60.,114.,-1),(37.6,51.8,1),(70.,107.,1)):
        def point(s):
            return np.array(axis.interpolate(s).coords[0])
        def xy(s,k=0.):
            d=point(s+.65)-point(s-.65)
            return point(s)+d[::-1]*[-1,1]*(side*centre+k)/np.linalg.norm(d)
        def deck(s):
            p=np.array([xy(s,k) for k in (-.65,0.,.65)])
            return max(walk(*p.T))+.043
        def vertex(q,k,z):
            return (*xy(q,k),z)
        start,end=deck(lo),deck(hi)
        steps=round((start-end)/.165)
        dz=(start-end)/steps
        assert .15<=dz<=.17
        flights=ceil(steps/12)
        sizes=np.diff(np.rint(np.linspace(0,steps,flights+1))).astype(int)
        batches=np.r_[lo,lo+np.cumsum(sizes)*(hi-lo)/steps]
        counts.setdefault('climbs',[]).append([*xy(lo),lo,hi,steps,dz])
        counts['treads']+=steps
        counts['flights']+=len(sizes)
        h=start+.129
        previous=None
        for a,b,n in zip(batches,batches[1:],sizes):
            landing=b-a-n*.30
            assert landing>=1.2 and 3<=n<=12
            # Rest first, then descend. The step noses remain above the
            # sloping pavement while the bottom is nearly flush.
            edges=np.r_[a,b-.30*np.arange(n,-1,-1)]
            for i,(j,k) in enumerate(zip(edges,edges[1:])):
                if i:h-=dz
                slab=[vertex(j,-.66,h),vertex(j,.66,h),vertex(k,.66,h),vertex(k,-.66,h)]
                paver.q(*slab,('beaa96','cdbaaa','d1c2a9')[i%3],True)
                for u,v in zip(slab,slab[1:]+slab[:1]):
                    stone.q(u,v,(*v[:2],h-1.4),(*u[:2],h-1.4),'8d8276')
                if i==0 or i%4==0 or i==n:
                    p=vertex(k,side*.604,h+1.12)
                    hand.rod((*p[:2],h-.047),p,.051,'714934',n=6)
                    if previous:
                        hand.rod(previous,p,.051,'855d42',n=6,solid=True)
                    previous=p
        assert abs(h-end-.129)<.002


def walkways(t,occupied,walk,counts):
    for args in t.valley_steps:
        _flights(t,*args,counts)
    _street_steps(t,walk,counts)
    _retaining(t,occupied,walk,counts)
