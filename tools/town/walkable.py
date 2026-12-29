"""Opt-in fit for a fresh regional bake. Heights in metres; map footprints are immutable."""
import json
import math

import numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter, maximum_filter
from scipy.spatial import cKDTree
import shapely as sh

from mesh import Frame

FOOT = {'steps', 'trail', 'track', 'path'}


def profiles(folder):
    return json.loads((folder/'地图/道路高度.json').read_bytes())['道路']


def _axis(p):
    a = np.asarray(p['线形'], dtype=float)
    length = np.linalg.norm(np.diff(a[:,:2],axis=0),axis=1)
    s = np.r_[0.,np.cumsum(length)]
    keep = np.r_[length>1e-5,True]
    return a[keep],s[keep]


def project(points, axes):
    """Locate the nearest centreline, then project onto *segments*, not sample points."""
    start, end, seeds, index = [], [], [], []
    count = 0
    for p in axes:
        a,s = _axis(p)
        if len(a)<2:
            continue
        stations = np.linspace(0.,s[-1],math.ceil(s[-1]*2)+1)
        seeds.append(np.column_stack([np.interp(stations,s,q) for q in a[:,:2].T]))
        index.append(count+np.clip(np.searchsorted(s,stations)-1,0,len(a)-2))
        count += len(a)-1
        start.append(a[:-1])
        end.append(a[1:])
    if not count or not len(points):
        return None
    pos = np.concatenate(start)
    delta = np.concatenate(end)-pos
    candidates = cKDTree(np.concatenate(seeds))
    keys = np.concatenate(index)
    result = []
    for i in range(0,len(points),65536):
        xy = points[i:i+65536]
        closest = keys[candidates.query(xy,k=min(3,len(keys)))[1]]
        best,z = np.full(len(xy),np.inf),np.empty(len(xy))
        for shift in (-1,0,1):
            ix = np.clip(closest+shift,0,count-1)
            u,v = pos[ix],delta[ix]
            w = xy[:,None,:]-u[:,:,:2]
            t = np.clip((w*v[:,:,:2]).sum(2)/(v[:,:,:2]**2).sum(2),0.,1.)
            d2 = ((w-v[:,:,:2]*t[:,:,None])**2).sum(2)
            j = np.arange(len(xy)), d2.argmin(1)
            take = d2[j]<best
            best[take] = d2[j][take]
            z[take] = (u[:,:,2]+t*v[:,:,2])[j][take]
        result.append(z)
    return np.concatenate(result), candidates.query(points)[0]


def _ease_joins(t, field, mask, paved, fixed):
    # Relax only steep changes of owner at junctions. A straight cross section
    # remains planar, and an unpaved hillside cannot tilt the pavement edge.
    weight = gaussian_filter(mask.astype('f'),.84)
    filtered = lambda a: gaussian_filter(a*mask,.84)/np.maximum(.001,weight)
    smooth = filtered(field)
    field[mask] = smooth[mask]
    free = mask & ~fixed
    for _ in range(6):
        peak = maximum_filter(field*mask - (~mask)*10000.,3)
        low = -maximum_filter(-field*mask - (~mask)*10000.,3)
        seam = free & ((peak-low)>.53)
        if not seam.any():
            break
        field[seam] = filtered(field)[seam]
    # Clamp metre-grid steps only around extreme discontinuities. This matters
    # when two different source lines share a junction but disagree by metres.
    links = [(a[:-1],a[1:],f[:-1] & f[1:]) for a,f in ((field,free),(field.T,free.T))]
    for _ in range(100):
        active = False
        for a, b, valid in links:
            diff = b-a
            k = np.nonzero(valid & (abs(diff)>.413))
            if not len(k[0]):
                continue
            active = True
            move = (diff[k]-np.clip(diff[k],-.395,.395))*.49
            a[k] += move
            b[k] -= move
        if not active:
            break
    dist = distance_transform_edt(~paved)
    shoulder = t._fade(dist,1.45,3.2)*mask
    t._road += shoulder*(field-t._road)
    # Preserve independently cut rail and water beds below the carriageway.
    roads = (dist<=1.45)&mask
    t._bed[roads] = np.minimum(t._bed[roads],t._road[roads]-.11)
    return roads


def _door_pads(d,t,protected):
    """Seat the 1.2 m apron below a surveyed door. Never move the building or road."""
    table = d/'房子'/(d.name+'.json')
    if not table.exists():
        return 0
    count=0
    levels={k:z for k,z,*_ in json.loads((d/'地图/房子高度.json').read_bytes())['房子']}
    for row in json.loads(table.read_bytes()):
        if not isinstance(row,dict) or not isinstance(row.get('位置'),dict) or '编号' not in row:
            continue
        face=row['位置']
        if not {'门面正中','往屋里','一楼地板海拔'}<=face.keys():continue
        x,y=face['门面正中']
        nx,ny=-np.asarray(face['往屋里'])
        x0,y0,x1,y1=t.bounds
        i,j=round(x-x0),round(y-y0)
        if not (0<=i<=x1-x0 and 0<=j<=y1-y0):
            continue
        sl=np.s_[max(0,j-4):min(y1-y0+1,j+5),max(0,i-4):min(x1-x0+1,i+5)]
        v,u=np.mgrid[sl]
        dx,dy=u+x0-x,v+y0-y
        weight = t._fade(abs(dx*nx+dy*ny-.55),1.04,2.55)*t._fade(abs(dx*ny-dy*nx),1.12,2.61)
        weight *= ~protected[sl]
        plateau=levels.get(row['编号'],face['一楼地板海拔'])-.117
        delta = (plateau-t._bed[sl])*weight
        t._bed[sl] += delta
        t._surface[sl] += delta
        count += int(weight.max()>.9)
    return count


def fit(d,t):
    rows = profiles(d)
    motor = t._mask((g,1) for p,g in t.paves if p['material']!='步道红砖')>0
    raised = t._mask((g,1) for p,g in t.paves if p['material']=='人行道石板')>0
    foot = [(g,1) for p,g in t.paves if p['material']=='步道红砖']
    for row in rows:
        if row['种类'] in ('trail','track','steps') and len(row['线形'])>1:
            foot.append((sh.LineString(row['线形']).buffer(row['宽']*.5),1))
    path = t._mask(foot)>0
    paved = path|motor
    dist, near = distance_transform_edt(~paved,return_indices=True)
    halo = dist<=3.2
    field = t._road.copy()
    path_owner = (path&~motor)[tuple(near)]
    fixed = np.zeros_like(halo)
    for footway in (True,False):
        choose = (path_owner==footway)&halo
        y,x=np.where(choose)
        if not len(y):
            continue
        source = [p for p in rows if (p['种类'] in FOOT)==footway and len(p['线形'])>=2]
        values = project(np.column_stack([x,y])+t.bounds[:2],source)
        if values is not None:
            height,gap = values
            field[y,x] += t._fade(gap,15.,28.)*(height-field[y,x])
    # Preserve at-grade rail crossings; do not attempt to match elevated rail.
    for crossing in t._rail.get('铁路和道路交叉',[]):
        if '平交' not in crossing['方式']:
            continue
        v,u = np.ogrid[:halo.shape[0],:halo.shape[1]]
        distance = np.hypot(u+t.bounds[0]-crossing['x'],v+t.bounds[1]-crossing['y'])
        field += t._fade(distance,3.,12.)*(crossing['路面高']-field)
        fixed |= distance<3.
    road = _ease_joins(t,field,halo,paved,fixed)
    t._surface[road]=t._road[road]+raised[road]*.12
    preserve = [(t.wet,1),(t.sea,1)]
    preserve += [(g.buffer(2.8),1) for _,g in t._rows('铁路')]
    preserve += [(g,1) for p,g in t.plots if p['kind'] in ('water','pier','deck','platform')]
    # Seat the shoulder against the new pavement, never fill in a bridge or pier.
    land = road & (t._mask(preserve)==0) & (t._bed>t._road-1.1)
    t._bed[land] = t._road[land]-.11
    protected = road|(t._mask(preserve)>0)
    t.walk_aprons = _door_pads(d,t,protected)
    if d.name in HILLS:
        _terraces(d,t,motor,raised,(t._mask(preserve)==0)&road)
    if d.name in '潮见村 染井村 杉下村 麦笛村 竹里村 风渡村 东角村 枫脚村 东望港 极光湾 松林牧场 北角渔港 雪口驿 雾松哨'.split():
        _balance(t,rows,fixed|(t._mask(preserve)>0))
    return t.walk_aprons



HILLS = {'东望港','极光湾','竹里村','雪口驿'}


def _terraces(d,t,motor,raised,permit):
    # Near steep cliffs the cartway must keep its grade even where a path in
    # the survey ends *above* that cartway (East Harbour). Handle the
    # difference with stairs along the footpath, never by lifting the road.
    if d.name=='东望港':
        _harbour(t,motor,raised,permit)
    if d.name=='雪口驿':
        for p in profiles(d):
            if p['种类']!='steps':continue
            axis=sh.LineString(p['线形'])
            path=t._mask([(axis.buffer(p['宽']*.61),1)])>0
            yy,xx=np.where(path & ~motor)
            if len(yy):
                val=np.interp(yy+t.bounds[1],[1294,1316,1317],[35.3,42.24,42.44])
                t._bed[yy,xx]=val-.115
                t._road[yy,xx]=val
                t._surface[yy,xx]=val
    _parking(d,t,motor)


def _harbour(t,motor,raised,permit):
    d=t._dir.parent
    yy,xx=np.ogrid[:motor.shape[0],:motor.shape[1]]
    extent = t._fade(np.hypot(xx+t.bounds[0]-16384,yy+t.bounds[1]-5524),9.,20.)
    distance,nearest = distance_transform_edt(~motor,return_indices=True)
    r,c = np.where(motor)
    height,_ = project(np.c_[c,r]+t.bounds[:2],
                       [p for p in profiles(d) if p['种类'] not in FOOT])
    reference = t._road.copy()
    reference[r,c] = height
    target = reference[tuple(nearest)]
    x,y=xx+t.bounds[0],yy+t.bounds[1]
    # The landing connects a high court to the back of an unchanged kerb.
    route=t._fade(abs(x-(16384+.118*(y-5520))),1.86,5.1)*t._fade(abs(y-5510),10,14)
    land=np.interp(y,[5496,5502,5519,5520],[30.65,29.31,23.91,23.9])
    error = target-t._road
    weight = extent*t._fade(distance,.4,9.75)
    influence = (distance<=16.) & permit
    t._road[influence] += (error*weight)[influence]
    t._road += (land-t._road)*route*(~motor)
    # Restore shared pavement datum on all three height samplers.
    near = ((distance<=16.)&permit&(extent>0))|((route>.001)&(~motor))
    t._surface[near]=t._road[near]+raised[near]*.12
    t._bed[near]=t._road[near]-.11


def _parking(d,t,motor):
    # Grade individual court and service bays locally. The doorway and
    # neighbouring road remain protected even on a very steep side slope.
    permit=(t._mask([(t.wet,1),(t.sea,1)])==0)
    x0,y0,x1,y1=t.bounds
    vehicles={'car_r','car_g','car_w','car_b','car_v','car_y','van'}
    for p,g in t._rows('小物件'):
        if p['kind'] not in vehicles or g.geom_type!='Point':continue
        x,y=g.coords[0]
        angle=p.get('angle',0)
        sn,cs=math.sin(angle),math.cos(angle)
        if not (x0<x<x1 and y0<y<y1):continue
        sl=np.s_[max(0,int(y-y0)-6):int(y-y0)+7,max(0,int(x-x0)-6):int(x-x0)+7]
        j,i=np.mgrid[sl]
        dx,dy=i+x0-x,j+y0-y
        a,b=abs(dx*cs+dy*sn),abs(dx*sn-dy*cs)
        apron=t._fade(a,2.5,4.1)*t._fade(b,1.56,2.82)
        allowed=permit[sl]&(~motor[sl])
        goal=t.z(x,y)
        if d.name=='雪口驿' and math.hypot(x-6775.93,y-1316.96)<.2:
            goal=t.z(6780.41,1315.90)+.078
        # The working van sits on an inclined loading bay included in
        # the vehicle surface, unlike vehicles inside private gardens.
        loading=d.name=='极光湾' and math.hypot(x-9957.6,y-759)<.2
        steep=d.name=='雪口驿' and min(math.hypot(x-a0,y-b0) for a0,b0 in
                                     ((6775.93,1316.96),(6801.31,1310.38)))<.2
        if loading:
            allowed=permit[sl]
            apron=t._fade(a,3.37,6.15)*t._fade(b,2.42,4.94)
        elif steep:
            apron=t._fade(a,2.71,4.26)*t._fade(b,2.03,3.53)
        delta=(goal-t._surface[sl])*apron*allowed
        if not (loading or steep) and np.max(abs(delta))<.165:continue
        if loading:t._road[sl]+=delta
        t._surface[sl]+=delta
        t._bed[sl]+=delta


def risers(d,t,occupied,counts):
    """Replace steep path overlays with level treads clipped before the kerb."""
    import reg_risers
    import streets as st
    bounds=sh.box(*t.bounds)
    polygons=[]
    for entry in st._read(d,'道路'):
        p = entry['properties']
        if p['kind'] not in ('trail','track'):continue
        g=sh.geometry.shape(entry['geometry'])
        polygons.append(g.buffer(p['width']/2,quad_segs=4).intersection(bounds))
        counts[p['kind']]+=1
    if polygons:
        dirt=sh.union_all(polygons).difference(occupied)
        st._geometry('Kerb',st._surfaced(dirt,1.29,t.road,t),'c7ac83',True)
        counts['dirt_m2']=round(dirt.area,2)
    exclude=sh.union_all([g for p,g in t.paves if p['material']!='步道红砖'])
    sh.prepare(exclude)
    def inside(xy):
        return sh.contains_xy(bounds,*xy.T) & ~sh.contains_xy(exclude,*xy.T)
    from path_stairs import apply
    revised=apply(d,t,counts)
    for j,p in enumerate(profiles(d)):
        if j in revised:continue
        if d.name=='竹里村' and j in getattr(t,'special_steps',{}):continue
        if p['种类'] not in FOOT or len(p['线形'])<2:continue
        a,s=_axis(p)
        if len(s)<2:continue
        pos=np.linspace(0,s[-1],math.ceil(s[-1]/.24)+1)
        xy=np.column_stack([np.interp(pos,s,q) for q in a[:,:2].T])
        z=t.road(*xy.T)
        grade=np.abs(np.diff(z)/np.diff(pos))
        mask=grade>(.45 if p['种类'] in ('trail','track') else .20)
        for lo,hi in p['台阶']:
            mask|=(pos[:-1]>=lo)&(pos[1:]<=hi)
        mask&=inside(.5*(xy[1:]+xy[:-1]))
        for i,j in np.flatnonzero(np.diff(np.r_[False,mask,False])).reshape(-1,2):
            if pos[j]-pos[i]<.86:continue
            line=sh.LineString(np.column_stack([xy[i:j+1],z[i:j+1]]))
            n=reg_risers._stair(line,0,line.length,t,inside,p['宽']*.86,0,'',counts,base=t.road)
            counts['treads']+=n
            counts['stair_runs']+=int(n>0)


def _balance(t,rows,fixed):
    """Ease the full path width after grading the aprons, preserving the map in plan.

    A section is sampled across its full width, using the actual two triangles of
    each terrain cell. Project the steepest differences back onto all four corners.
    Crossing constraints share a vertex correction. Retain local height limits so
    bridges, sills and car pads cannot drift even when profiles conflict.
    """
    from scipy.sparse import csr_matrix
    origin=np.asarray(t.bounds[:2])
    height,width=t._road.shape
    sections=[]
    for row in rows:
        a,s=_axis(row)
        if len(s)<2:continue
        stations=np.linspace(0,s[-1],max(2,math.ceil(s[-1]/.5)+1))
        xy=np.column_stack([np.interp(stations,s,q) for q in a[:,:2].T])-origin
        tan=np.gradient(xy,axis=0)
        unit=tan[:,::-1]*[1,-1]/np.maximum(.001,np.linalg.norm(tan,axis=1))[:,None]
        half=max(.47,row['宽']*.44)
        lane=xy[:,None,:]+unit[:,None,:]*np.linspace(-half,half,5)[None,:,None]
        slope=.36 if row['种类'] in ('trail','track') else .121
        for j in range(5):
            sections.append((lane[:-1,j],lane[1:,j],slope))
            if j:sections.append((lane[:,j-1],lane[:,j],.015))
    if not sections:return
    pairs=np.concatenate([np.stack((a,b),1) for a,b,_ in sections])
    limits=np.concatenate([np.full(len(a),limit) for a,b,limit in sections])
    ok=((pairs>=1)&(pairs<[width-2,height-2])).all(axis=(1,2))
    pairs=pairs[ok]
    if not len(pairs):return
    limits=limits[ok]*np.linalg.norm(pairs[:,1]-pairs[:,0],axis=1)
    ij=np.floor(pairs).astype(int)
    u,v=(pairs-ij).transpose(2,0,1)
    q=np.maximum(0.,u+v-1.)
    weights=np.stack((1-u-v+q,u-q,v-q,q),axis=2)
    weights[:,0]*=-1
    ids=(ij[:,:,1]*width+ij[:,:,0])[:,:,None]+[0,1,width,width+1]
    verts,indices=np.unique(ids.ravel(),return_inverse=True)
    mat=csr_matrix((weights.ravel(),indices,np.arange(0,ids.size+1,8)),shape=(len(pairs),len(verts)))
    mat.sum_duplicates()
    z=t._road.ravel()[verts].copy()
    cap=np.where(fixed.ravel()[verts],0.,.22)
    divisor=np.asarray(abs(mat).sum(axis=0)).ravel()+.05
    delta=np.zeros_like(z)
    for _ in range(80):
        slope=mat@(z+delta)
        over=slope-np.clip(slope,-limits,limits)
        delta=np.clip(delta-.88*(mat.T@over)/divisor,-cap,cap)
    shift=np.zeros_like(t._road)
    shift.ravel()[verts]=delta
    # Feather the correction onto neighbouring shoulder vertices.
    for _ in range(3):
        shift=gaussian_filter(shift,.78)
        shift.ravel()[verts]=delta
    shift[fixed]=0.
    t._road+=shift
    t._surface+=shift
    t._bed+=shift


def _openings(t):
    reserve=[]
    for p,g in t._rows('房子'):
        reserve.append(g.buffer(.35))
        if p.get('door'):
            reserve.append(sh.Point(p['door']).buffer(2.55))
    for p,g in t._rows('小物件'):
        if p['kind'] in ('dropk','dropw','tactile','drive','entry') or p['kind'].startswith('zeb'):
            reserve.append(g.buffer(2.3))
    for p,g in t.plots:
        if p['kind'].startswith('dv') or p['kind'] in ('parking','plaza','pkwalk','walk'):
            reserve.append(g.buffer(.49))
    return sh.STRtree(reserve)


def _guard(t,street,raised,gates):
    """Chain panels along exposed outside boundaries. Leave entries and curb ramps open."""
    hills=t._dir.parent.name in HILLS
    stone = Frame(key='Stone')
    timber = Frame(key='Timber')
    board = sh.orient_polygons(street)
    sh.prepare(board)
    sh.prepare(raised)
    distance,panels = 0.,0
    for part in sh.get_parts(board):
        if part.geom_type!='Polygon' or part.area<2.:
            continue
        for loop in (part.exterior,*part.interiors):
            curve = np.asarray(loop.simplify(.04).segmentize(1.36).coords)[:,:2]
            if len(curve)<4:continue
            tang = np.diff(curve,axis=0)
            length = np.linalg.norm(tang,axis=1)
            norm = tang[:,::-1]*[1,-1]/np.maximum(.001,length[:,None])
            mid = .5*(curve[1:]+curve[:-1])
            outer = mid+norm*2.8
            inner = mid-norm*.21
            width = np.where(sh.contains_xy(raised,*inner.T),.12,0.)
            top = t.road(*mid.T)+width
            grade = t.ground(*outer.T)
            drop = top-grade
            slope = abs(np.diff(t.road(*curve.T)))/np.maximum(.01,length)
            keep = ((drop>=1.)|(slope>.12)) & (length>.03) & ~sh.contains_xy(board,*outer.T)
            keep &= ~sh.contains_xy(board,*(mid+norm*.36).T)
            hit = gates.query(sh.points(mid),predicate='dwithin',distance=.49)
            keep[hit[0]]=False
            if hills:
                dclip=((np.hypot(mid[:,0]-9945,mid[:,1]-744)<17)
                       |(np.hypot(mid[:,0]-16384,mid[:,1]-5524)<17))
                toe = t.ground(*mid.T)
                keep |= ((top-toe>1.)|(drop>1.4)&(dclip)) & (length>.03) & ~sh.contains_xy(board,*(mid+norm*.36).T)
                grade = np.minimum(grade,toe)
                drop = top-grade
            if hasattr(t,'stair_rails'):
                # These runs have continuous stair-mounted handrails.
                keep[t.stair_rails.query(sh.points(mid),predicate='intersects')[0]]=False
            z=t.road(*curve.T)
            for i in np.flatnonzero(keep):
                p,q=curve[i],curve[i+1]
                h,k = z[i]+width[i],z[i+1]+width[i]
                a,b=(*p,h),(*q,k)
                if drop[i]>=1:
                    low=grade[i]-.21
                    c,d=p+norm[i]*.236,q+norm[i]*.236
                    outside=(*c,h),(*d,k)
                    stone.q(a,b,outside[1],outside[0],'d4c7b1')
                    stone.q(outside[0],outside[1],(*d,low),(*c,low),'af9d87')
                    for l,r in ((a,outside[0]),(b,outside[1])):
                        stone.q(l,r,(*r[:2],low),(*l[:2],low),'c8b79e')
                for pt in (a,b):
                    if pt is b and keep[(i+1)%len(keep)]:continue
                    timber.rod((*pt[:2],pt[2]-.087),(*pt[:2],pt[2]+1.14),.067,'926340',n=7)
                for up in (.34,.72,1.11):
                    timber.rod((*p,h+up),(*q,k+up),.05 if up>1 else .035,'b68459',n=7)
                panels+=1
                distance+=length[i]
    return panels,round(float(distance),2)


def edges(d,t):
    road=sh.union_all([g for _,g in t.paves])
    raised=sh.union_all([g for p,g in t.paves if p['material']=='人行道石板'])
    gates=_openings(t)
    count,length=_guard(t,road,raised,gates)
    return {'aprons':t.walk_aprons,'guards':count,'guard_metres':length}


def sample(t,d):
    """Check centreline cuts with a 58 cm wide pair of virtual footsteps."""
    report=[]
    for p in profiles(d):
        a,s=_axis(p)
        if len(s)<2: continue
        stations=np.linspace(0,s[-1],1+math.ceil(s[-1]/.35))
        xy=np.column_stack([np.interp(stations,s,q) for q in a[:,:2].T])
        tangent=np.gradient(xy,axis=0)
        norm=tangent[:,::-1]*[1,-1]/np.maximum(.001,np.linalg.norm(tangent,axis=1))[:,None]
        left,right=xy-norm*.29,xy+norm*.29
        z=np.stack([t.road(*left.T),t.road(*right.T)])
        cross=np.abs(z[0]-z[1])/.58
        jump=np.max(abs(np.diff(z,axis=1)),axis=0)
        along=jump/np.diff(stations)
        loc=xy[1:]
        valid=(loc[:,0]>t.bounds[0]+1)&(loc[:,0]<t.bounds[2]-1)&(loc[:,1]>t.bounds[1]+1)&(loc[:,1]<t.bounds[3]-1)
        is_path=p['种类'] in FOOT
        for issue,values,limit in [('cross',cross[1:],.025 if is_path else .06),('riser',jump,.24),('grade',along,.45 if p['种类'] in ('trail','track') else .2)]:
            selected=np.where(valid&(values>limit))[0]
            runs=np.split(selected,np.flatnonzero(np.diff(selected)>1)+1)
            for run in runs:
                if not len(run):continue
                index=run[np.argmax(values[run])]
                x,y=loc[index]
                report.append((d.name,p['名字'] or p['种类'],issue,round(x,2),round(y,2),round(values[index],4),len(run)))
    return report
