"""Mist valley. Preserve map centres, cut mineral shelves into the sloping banks."""
import json
import _onsen_walk
from math import pi, sin, cos
import numpy as np
import shapely as sh
from scipy.ndimage import distance_transform_edt as edt, gaussian_filter as blur
from scipy.spatial import cKDTree
from mesh import Frame, shade


def prepare(t):
    paved = t._mask((g,1) for p,g in t.paves)>0
    walk = t._mask((g,1) for p,g in t.paves if p['material']=='人行道石板')>0
    dist,near=edt(~paved,return_indices=True)
    # Ease the hillside where steep footpaths meet the valley streets.
    # Road data and the 1m height field are distinct at the bridges.
    level = t._road
    lanes=t._mask((g,1) for p,g in t.paves if p['material']!='步道红砖')>0
    for sigma in (2.1,1.6,1.2):
        weight=blur(lanes.astype(float),sigma)
        fit=blur(level*lanes,sigma)/np.maximum(weight,.001)
        level+=(fit-level)*np.minimum(weight*3,1.)*t._fade(dist,1.,4.)
    _onsen_walk.crown(t,dist)
    wet=t._mask([(t.wet,1)])>0
    bank,shore=edt(~wet,return_indices=True)
    # Interpolate the approaches from the surveyed deck axis. In particular,
    # neither end of a bridge should dip to river depth between two roads.
    for p in json.loads((t._dir/'道路高度.json').read_bytes())['道路']:
        if p['名字'] not in ('汤桥','红栏桥'):continue
        xyz=np.array(p['线形'])
        a,b=xyz[0,:2],xyz[-1,:2]
        u=(b-a)/np.linalg.norm(b-a)
        x,y=np.meshgrid(np.arange(t._size[1])+t.bounds[0]-a[0],np.arange(t._size[0])+t.bounds[1]-a[1])
        s=x*u[0]+y*u[1]
        side=abs(y*u[0]-x*u[1])
        length=np.linalg.norm(b-a)
        blend=t._fade(side,2.4,4.)*t._fade(abs(s-length*.5),length*.5-5,length*.5)
        profile=np.interp(s,(xyz[:,:2]-a)@u,xyz[:,2])
        level+=(profile-level)*blend
    bed=t._bed
    # Grade reserved sites without creating any house meshes. Smooth the
    # offset beyond the plot edge instead of extruding the perimeter.
    floors={i:z-.14 for i,z,*_ in json.loads((t._dir/'房子高度.json').read_bytes())['房子']}
    plots=[(g.buffer(0),floors[p['id']]) for p,g in t._rows('房子')]
    plots.extend((g,38.81) for p,g in t.plots if p['kind']=='plaza')
    pads=[]
    for p,g in t.plots:
        if not p['kind'].startswith('dv'):continue
        a,b,c,d=g.bounds
        sl=np.s_[max(0,int(b)-t.bounds[1]-2):int(d)-t.bounds[1]+4,
                 max(0,int(a)-t.bounds[0]-2):int(c)-t.bounds[0]+4]
        j,i=np.mgrid[sl]
        inside=sh.contains_xy(g,i+t.bounds[0],j+t.bounds[1])
        m=dist[sl][inside]
        if not m.size:continue
        if m.min()>8:continue
        iy,ix=near[:,sl[0],sl[1]][:,inside]
        pads.append((g.buffer(.42),np.median(level[iy,ix][m<m.min()+.8])+.06))
    plots.extend(pads)
    # Terrace the vehicle courts. Blend the cut and fill over the rear banks.
    for p,g in t.plots:
        if p['kind'] not in ('parking','platform'):continue
        m=t._mask([(g,1)])>0
        edge=m & (dist<=max(2.,np.min(dist[m])+.5))
        target=81.6 if p['kind']=='platform' else np.median(level[tuple(near)][edge])
        if np.min(dist[m])>6:target=np.median(bed[m])
        plots.append((g,target))
    ids=t._mask((g,i+1) for i,(g,_) in enumerate(plots))
    gap,closest=edt(ids==0,return_indices=True)
    grade=np.array([0]+[z for _,z in plots])[ids[tuple(closest)]]
    anchor=np.where(dist<=gap,level[tuple(near)]-.098,grade)
    # Paved drives and the central apron have priority over the steeper
    # reserve behind them. Keep the whole apron outside the carriageway.
    forecourt=t._mask((g,1) for p,g in t.plots if p['kind']=='plaza')>0
    fore_gap=edt(~forecourt)
    anchor[forecourt & ~paved]=38.81
    edge=np.minimum(dist,gap)
    bed+=(blur(anchor,3.6)-bed)*t._fade(edge,3.,15.)
    bed+=(anchor-bed)*t._fade(edge,.18,5.)
    # Diffuse the boundaries of neighbouring lots. The footprint data is
    # reserved for a later architecture pass; do not build exposed plinths.
    soft=t._fade(edge,6.,18.)*np.clip(dist/4,0,1)
    for sigma in (6.,5.,4.,3.,2.,1.):
        bed+=(blur(bed,sigma)-bed)*soft
    bed+=(38.81-bed)*t._fade(fore_gap,1.,13.)
    # Stitch the otherwise ungraded hillside to the foot of the stone stairs.
    for p in json.loads((t._dir/'道路高度.json').read_bytes())['道路']:
        if p['种类']!='steps':continue
        xyz=np.array(p['线形'])
        axis=sh.LineString(xyz[:,:2])
        a,b,c,d=axis.bounds
        sl=np.s_[int(b)-t.bounds[1]-6:int(d)-t.bounds[1]+8,int(a)-t.bounds[0]-6:int(c)-t.bounds[0]+8]
        j,i=np.mgrid[sl]
        pts=sh.points(i+t.bounds[0],j+t.bounds[1])
        length=np.r_[0,np.cumsum(np.linalg.norm(np.diff(xyz[:,:2],axis=0),axis=1))]
        # The first 8m of surveyed stairs overlap a flat crosswalk. Start
        # at the actual edge of the walk, then rejoin the uphill survey.
        s=sh.line_locate_point(axis,pts)
        steps=stair_height(s)-.13
        bed[sl]+=(steps-bed[sl])*t._fade(sh.distance(axis,pts),1.85,6.)
    # Interpolate between the surveyed lip and pavement. No straight retaining
    # walls on the approach, and no backfilling the river below the two spans.
    street=level[tuple(near)]-.105
    water=t._water[tuple(shore)]
    fit=blur(street,1.35)
    ref=fit+(street-fit)*t._fade(dist,0.,3.)
    bed+=(ref-bed)*t._fade(dist,.6,5.)*t._fade(dist-gap,0.,2.)
    for _ in range(4):
        bed+=(blur(bed,1.32)-bed)*np.clip(edge/3.,0.,1.)
    bed+=(38.81-bed)*t._fade(fore_gap,.3,7.)*np.clip((dist-1.)/2,0,1)
    # Each parked car has one contact plane, including spots beyond the
    # driveway polygons. Preserve the lane and crossfall outside the tyres.
    for p,g in t._rows('小物件'):
        if p['kind'] not in ('car','car2','car_r','car_y','car_v','car_g','car_w','cart'):continue
        x,y=g.coords[0]
        a=p['angle']
        i,j=round(x-t.bounds[0]),round(y-t.bounds[1])
        sl=np.s_[j-8:j+9,i-8:i+9]
        v,u=np.mgrid[sl]
        dx,dy=u+t.bounds[0]-x,v+t.bounds[1]-y
        r=np.maximum(abs(dx*cos(a)+dy*sin(a))-2.2,abs(dy*cos(a)-dx*sin(a))-1.18)
        bed[sl]+=(float(t.ground(x,y))-bed[sl])*t._fade(r,.16,3.6)*np.minimum(1.,dist[sl])
    grade=np.clip((bank-.7)/np.maximum(bank+dist-1.4,.75),0.,1.)
    apron=water+.08+grade*np.maximum(ref-water-.08,.06)
    bed+=(apron-bed)*t._fade(bank,3.,8.)*t._fade(dist,3.,10.)
    bed+=(water+np.clip(.48*bank-.65,-.65,.12)-bed)*t._fade(bank,.6,1.8)
    bed+=(blur(bed,.96)-bed)*t._fade(bank,2.,4.)*np.minimum(1.,dist)
    bed-=np.maximum(0,bed-level+.11)*t._fade(dist,1.42,3.)
    # Hold the road grade beneath the mountain. Cap meshes are emitted
    # separately, since one DEM cannot represent a tunnel and its roof.
    t.bores=[]
    for p in json.loads((t._dir/'道路高度.json').read_bytes())['道路']:
        for segment in p['分段']:
            if segment['位置']!='隧道里':continue
            xyz=np.array(p['线形'])
            axis=sh.LineString(xyz[:,:2])
            lo,hi=segment['起'],min(segment['止'],axis.length)
            t.bores.append((axis,lo,hi))
            # Keep the shoulders under the liner, especially on the
            # asymmetric southern section with the extra pavement.
            samples=np.arange(lo,hi,.4)
            path=sh.line_interpolate_point(axis,samples)
            coords=sh.get_coordinates(path)
            grade=np.interp(samples,np.r_[0,np.cumsum(np.linalg.norm(np.diff(xyz[:,:2],axis=0),axis=1))],xyz[:,2])
            width=8.84 if axis.coords[0][0]<23000 else 6.43
            along=t._profiles([(np.column_stack([coords,grade]),width)])
            if along is None:continue
            h,margin=along
            # Keep the road longitudinally continuous past the portals.
            # A round end cap would project the last grade another 9m.
            along_weight=np.ones_like(margin)
            for a,b in ((coords[0],coords[1]),(coords[-1],coords[-2])):
                u=(b-a)/np.linalg.norm(b-a)
                y,x=np.ogrid[:t._size[0],:t._size[1]]
                depth=u[0]*(x+t.bounds[0]-a[0])+u[1]*(y+t.bounds[1]-a[1])
                along_weight*=np.clip((depth+1.5)/5.,0.,1.)
            level+=(h-level)*t._fade(margin,-.25,1.)*along_weight
            bed-=np.maximum(0,bed-h+.26)*t._fade(margin,1.64,5.)*along_weight
    # Finish the surface after road and rail cuts.
    t._surface=np.where(paved,level+.12*walk,bed)
    carbonate=t._mask((g,1) for p,g in t.plots if p['kind'] in ('travert','hotspring'))
    t.calcite=blur(carbonate.astype(float),1.6)


def stair_height(s):
    return np.interp(s,[0.,9.6,19.2,29.,39.,49.,58.],[36.95,37.10,44.7,53.0,61.5,67.,73.2])


def finish(t):
    # Keep both axles on the same local plane even where terrain trimming
    # below a narrow curved pavement changed the interpolation neighbours.
    for p,g in t._rows('小物件'):
        if p['kind'] not in ('car','car2','car_r','car_y','car_v','car_g','car_w'):continue
        x,y=g.coords[0]
        i,j=round(x-t.bounds[0]),round(y-t.bounds[1])
        sl=np.s_[j-3:j+4,i-3:i+4]
        v,u=np.mgrid[sl]
        r=np.hypot(u+t.bounds[0]-x,v+t.bounds[1]-y)
        bed=t._bed[sl]
        surface=t._surface[sl]
        ground=surface==bed
        z=t.ground(x,y)
        curb=(r<2.3)&~ground
        if curb.any():
            curb_z=surface[curb]
            z=np.median(curb_z)-.018
        bed+=(z-bed)*t._fade(r,3.18,3.95)*ground
        surface[ground]=bed[ground]
    _onsen_walk.prepare_walks(t)


def bridge(steps,w,red,t):
    f=Frame(key='Timber')
    rail='b44633' if red else '5f7772'
    foot='684338'
    for i,u in enumerate(steps):
        for side in (-1,1):
            y=side*(w-.068)
            fresh=red and (i,side) in ((3,1),(4,1))
            c='c69262' if fresh else rail
            q=u.sub(0,y,key='Timber')
            q.b(0,0,.405,.155,.155,1.23,c,True)
            q.b(0,0,.125,.195,.195,.18,foot)
            q.b(0,0,1.046,.208,.208,.077,'573b38')
            q.b(0,0,1.101,.164,.164,.039,'dcaa62')
            if i in (0,len(steps)-1):
                q.rod((0,0,1.12),(0,0,1.22),.077,'876040',.05,n=10)
                q.ball(0,0,1.225,.076,'c5935d')
            if i%4==1 and 1<i<len(steps)-2:
                depth=u.h-t.ground(*q.at(0,0)[:2])
                q.rod((0,0,-depth-.4),(0,0,-.15),.159,foot,n=9)
                q.b(0,0,-.27,.38,.375,.16,'49373a')
                for d in (-1,1):
                    q.rod((0,0,-min(depth,.96)),(1.12*d,0,-.13),.083,foot,n=5)
        if i+1==len(steps):continue
        v=steps[i+1]
        def at(k,y,z):
            return tuple(a*(1-k)+b*k for a,b in zip(u.at(0,y,z),v.at(0,y,z)))
        for j in range(6):
            a,b=j/6,(j+1)/6
            col=('98614e','a57257','966550','9f6a51','b07e61')[(j+2*i)%5]
            for m,n,h,c in ((a,b-.005,.064,col),(b-.005,b,.055,foot)):
                f.q(at(m,-w,h),at(n,-w,h),at(n,w,h),at(m,w,h),c,True)
        for side in (-1,1):
            y=side*(w-.068)
            for z,r,c in [(.32,.044,rail),(.68,.04,rail),(.965,.077,rail),(-.096,.15,foot)]:
                f.rod(at(0,y,z),at(1,y,z),r,c,n=8)
            for k in (.25,.5,.75):
                f.rod(at(k,y,.315),at(k,y,.68),.026,rail,n=5)
    # Soffit is visible from the lower pools.
    for u,v in zip(steps,steps[1:]):
        f.q(u.at(0,-w,-.14),u.at(0,w,-.14),v.at(0,w,-.14),v.at(0,-w,-.14),foot)


def well(f):
    f.b(0,0,.05,2.4,1.54,.34,'867f74',True)
    for y in (-.56,.56):
        f.b(0,y,.27,2.12,.18,.19,'dad0b8')
    for z,r,c in [(.23,.4,'344c50'),(.42,.33,'758f7e'),(.67,.38,'bd7754'),(1.03,.29,'739d8d'),(1.19,.32,'a46943')]:
        f.rod((0,0,z-.28),(0,0,z),r,c,n=14)
    f.rod((0,0,.86),(.85,0,.86),.12,'a66745',n=10)
    f.rod((.85,0,.86),(.85,0,.25),.13,'729984',n=10)
    f.rod((0,0,1.15),(0,0,1.47),.053,'4c4040')
    for i in range(12):
        def spoke(a):return (.34*cos(a*pi/6),.34*sin(a*pi/6),1.47)
        f.rod(spoke(i),spoke(i+1),.032,'ac4436')
        if i%3==0:f.rod((0,0,1.47),spoke(i),.025,'975442')

def crossing(obj,objects,marks):
    # The end stripe must stop before the grate, never paint over its slots.
    k,x,y,a,s=obj
    f=Frame(x,y,0,a)
    width=int(k[3:])*s
    n=max(3,round(width/.96))
    reach=width/2
    for kind,u,v,b,_ in objects:
        if kind!='grate':continue
        dx,dy=u-x,v-y
        if abs(-dx*sin(a)+dy*cos(a))>2.:continue
        r=abs(dx*cos(a)+dy*sin(a))
        if width*.35<r<reach+.46:
            reach=min(reach,r-.347*abs(cos(a-b))-.173*abs(sin(a-b))-.09)
    for i in range(n):
        marks.rect(f,(2*reach-.52)*(i/(n-1)-.5),0,.52,3.2)


def springs(t,lines):
    import streets
    data=np.array(json.loads((t._dir/'白石池.json').read_bytes())['池'])
    points=np.array([(g.x,g.y,p['scale']) for p,g in t._rows('小物件') if p['kind']=='springpool'])
    extra=points[cKDTree(data[:,:2]).query(points[:,:2])[0]>.1]
    points=np.vstack((data,extra))
    xy=points[:,:2]
    cells=sh.voronoi_polygons(sh.MultiPoint(xy),ordered=True)
    discs=sh.buffer(sh.points(xy),points[:,2],quad_segs=4)
    sites=sh.intersection(sh.get_parts(cells),discs)
    # Inset the corners within each convex catchment. Even the closest pair
    # retains two separate water tables, without interpenetrating rims.
    sites=sh.orient_polygons(sites)
    verts,idx=sh.get_coordinates(sites,return_index=True)
    last=idx!=np.roll(idx,-1)
    verts,idx=verts[~last],idx[~last]
    def next_index(i):
        k=np.arange(len(i))+1
        k[i!=np.roll(i,-1)]=np.flatnonzero(i!=np.roll(i,1))
        return k
    nxt=next_index(idx)
    chamfer=np.clip(.058/np.maximum(np.linalg.norm(verts-verts[nxt],axis=1),.001),.08,.31)[:,None]
    # Ease wide corners. Short edges already approximate circular arcs.
    bend=chamfer>.165
    start=verts+(verts[nxt]-verts)*chamfer
    end=verts[nxt]+(verts-verts[nxt])*chamfer
    keep=np.column_stack((np.ones(len(idx),bool),~bend[:,0])).ravel()
    verts=np.stack((start,end),axis=1).reshape(-1,2)[keep]
    idx=np.repeat(idx,2)[keep]
    nxt=next_index(idx)
    center=sh.get_coordinates(sh.centroid(sites))
    # Keep exposed lips away from the street and copper gutters.
    pavement=sh.union_all([g for _,g in t.paves]+[g.buffer(.34) for g in lines])
    sh.prepare(pavement)
    for k in range(6):
        hits=sh.contains_xy(pavement,*verts.T)
        if not np.any(hits):break
        near=np.unique(idx[hits])
        mask=np.isin(idx,near)
        verts[mask]+=(center[idx[mask]]-verts[mask])*.17
    # Conform a shelf to its contour. On the uphill side the stone meets
    # the bank sooner; avoid extruding the entire cell to the highest corner.
    base=t.ground(*center.T)
    reach=np.ones(len(verts))
    direction=verts-center[idx]
    for _ in range(10):
        edge_height=t.ground(*(center[idx]+direction*reach[:,None]).T)
        # The updated valley road is up to 8 m higher in places. Taper
        # the downhill side too so a small spring cannot form a tower.
        reach[(edge_height>base[idx]+.29)|(edge_height<base[idx]-.5)]*=.73
    verts=center[idx]+direction*reach[:,None]
    ground=t.ground(*verts.T)
    stage=t.water(*xy.T)
    submerged=sh.contains_xy(t.wet,*xy.T)
    crest=t.ground(*center.T)
    np.maximum.at(crest,idx,ground)
    for ratio in (.45,.823):
        edge=center[idx]*(1-ratio)+verts*ratio
        np.maximum.at(crest,idx,t.ground(*edge.T))
    z=np.ceil((crest+.06)*14.)/14.
    z=np.where(submerged,np.maximum(z,stage+.106),z)
    rng=np.random.default_rng(9384)
    tint=rng.uniform(.965,1.02,len(xy))[idx,None]
    wave=rng.uniform(-.014,.014,len(idx))
    def row(f,h):
        return np.column_stack((center[idx]*(1-f)+verts*f,h))
    def band(a,b,col):
        color=tint*np.frombuffer(bytes.fromhex(col),'u1')
        streets._geometry('Calcite',np.stack((a,a[nxt],b),1),color)
        streets._geometry('Calcite',np.stack((b,a[nxt],b[nxt]),1),color)
    h=z[idx]
    outer=row(.997,h+.029+wave)
    shoulder=row(.957,h+.081+wave)
    lip=row(.861,h+.079+wave)
    surface=row(.823,h)
    # Let the lower skirt flare into the shared bank, with the bright
    # chalk lip overhanging a weathered, recessed band.
    bottom=row(.99,np.minimum(ground-.39,h-.23))
    apron=bottom.copy()
    apron[:,:2]+=direction*reach[:,None]*.14
    apron[:,2]=np.minimum(t.ground(*apron[:,:2].T)-.03,h-.19)
    band(bottom,apron,'d6c3ad')
    band(apron,row(.947,h-.108),'e5d7ca')
    band(row(.947,h-.108),outer,'eedcc0')
    band(outer,shoulder,'fff6e5')
    band(shoulder,lip,'fbf7ee')
    band(lip,surface,'dbecde')
    streets._geometry('HotPool',np.stack((row(0,h),surface,surface[nxt]),1),'a5e6de')
    return dict(basins=len(z),supplement=len(extra),water_faces=len(idx))


def gutters(t,lines):
    f=Frame(key='Copper')
    for line in lines:
        s=np.linspace(0,line.length,int(np.ceil(line.length/1.1))+1)
        x,y=sh.get_coordinates(sh.line_interpolate_point(line,s)).T
        a=np.arctan2(y[-1]-y[0],x[-1]-x[0])
        z=t.z(x,y)+.61
        frames=[Frame(*p,a,'Copper') for p in zip(x,y,z)]
        for i,u in enumerate(frames[:-1]):
            v=frames[i+1]
            if i%2==0:
                for j in (-.21,.21):
                    foot=t.ground(*u.at(0,j)[:2])-u.h
                    u.sub(0,0,key='Timber').b(0,j,foot/2-.11,.113,.112,-foot+.12,'64483b')
                u.b(0,0,-.22,.134,.71,.075,'774832')
            for side in (-1,1):
                e=side*.29
                f.q(u.at(0,e,-.19),v.at(0,e,-.19),v.at(0,e,.06),u.at(0,e,.06),'7fa99a')
                f.rod(u.at(0,e,.064),v.at(0,e,.064),.031,'c67d4c',n=6)
                u.rod((0,e,-.18),(0,e,.07),.022,'97563f')
            for h,c in ((-.18,'68443b'),(-.014,'8ecec6')):
                f.q(u.at(0,-.29,h),v.at(0,-.29,h),v.at(0,.29,h),u.at(0,.29,h),c)


def extras(t):
    lines=[g for p,g in t._rows('线状物') if p['kind']=='coppergut']
    gutters(t,lines)
    result=springs(t,lines)
    vapor=[]
    for p,g in t._rows('小物件'):
        if p['kind']!='steam':continue
        x,y=g.coords[0]
        hot=23140<x<23185 and 6900<y<6920
        vapor.append([x,t.z(x,y)+(.22 if hot else 1.15),y,1 if hot else 0])
    # Thin ribbons at dawn and dusk. Only the source has dense steam.
    for g in sh.get_parts(t.wet):
        if g.area<3200:continue
        for x in np.arange(g.bounds[0]+5,g.bounds[2],13.5):
            cut=sh.intersection(g,sh.LineString([(x,6498),(x,7266)]))
            if cut.length<5:continue
            q=cut.centroid
            vapor.append([x,t.water(x,q.y)+.07,q.y,2])
    lanterns=[[g.x,t.z(g.x,g.y)+(1.99 if p['kind']=='lantern' else 1.11)*p.get('scale',1.),g.y]
              for p,g in t._rows('小物件') if p['kind'] in ('lantern','toro')]
    return dict(**result,channels=len(lines),vapor=vapor,lanterns=lanterns,tunnels=mountains(t))

def mountains(t):
    """Separate through bores from the hillside. Never seal the short bridge."""
    from oasis_transit import arch
    survey=t._expand(t._image('高度图_16位.png'))
    runs=[]
    shell=Frame(key='Stone')
    cover=Frame(key='UpperSlope')
    for axis,start,end in t.bores:
        s=np.linspace(start,end,int(np.ceil(end-start))+1)
        xy=sh.get_coordinates(sh.line_interpolate_point(axis,s))
        inside=sh.contains_xy(sh.box(*t.bounds).buffer(19),*xy.T)
        xy=xy[inside]
        s=s[inside]
        d=np.gradient(xy,axis=0)
        tangent=np.arctan2(d[:,1],d[:,0])
        # The south tunnel also carries the surveyed walk on the east side.
        walkway=axis.coords[0][0]<23000
        w=8.84 if walkway else 6.43
        road=t.road(*xy.T)
        frames=[Frame(x,y,h,a-pi/2,'Stone') for (x,y),h,a in zip(xy,road,tangent)]
        runs.append([list(xy[0]),list(xy[-1])])
        samples=np.linspace(-19,19,39)
        sections=[]
        for j,u in enumerate(frames):
            pts=np.asarray([u.at(x,0) for x in samples])
            original=t._sample(survey,*pts[:,:2].T)
            now=t.ground(*pts[:,:2].T)
            min_h=u.h+5.49+1.73*np.sqrt(np.clip(1-(samples/w)**2,0,1))
            fill=np.maximum(original,min_h)
            shoulder=t._fade(abs(samples),w+.6+1.7*sin(.057*u.x),18.8)
            depth=min(s[j]-start,end-s[j])
            top=now-.16+(fill-now+.16)*shoulder
            top=np.maximum(top,u.h+6.97-np.maximum(0.,abs(samples)-w)*2.6)
            # Ease the hillside back just outside the stone arch.
            mouth=u.h+5.08+1.81*np.sqrt(np.clip(1-(samples/w)**2,0,1))
            top+=(mouth-top)*t._fade(depth,0.,6.)*t._fade(abs(samples),w+.2,w+2.9)
            pts[:,2]=top
            sections.append(pts)
        def vault(u,j):
            a=j*pi/18
            return u.at(w*cos(a),0,3.81+2.42*sin(a))
        for i,(u,v) in enumerate(zip(frames,frames[1:])):
            for j in range(18):
                shell.q(vault(u,j),vault(v,j),vault(v,j+1),vault(u,j+1),'68666a')
            for side in (-w,w):
                shell.q(u.at(side,0,-.48),v.at(side,0,-.48),v.at(side,0,3.81),u.at(side,0,3.81),'7e7b76')
            a,b=sections[i:i+2]
            for j in range(len(a)-1):
                cover.q(a[j],a[j+1],b[j+1],b[j],'94af73')
                # Exposed road shoulders continue under the vaulted
                # lining. The positive side of the southern arm has a walk.
                outer=side
                inner=(8.35 if walkway and side>0 else 5.88)*np.sign(side)
                shell.q(u.at(inner,0,-.06),u.at(outer,0,.018),
                        v.at(outer,0,.018),v.at(inner,0,-.06),'938c81')
        for idx in (0,-1):
            if idx==0 and s[0]>start+.01:continue
            u=frames[idx]
            arch(u,-.69,2*w,3.81,2.42,'baac96',.61,1.38,18)
            for j in range(18):
                a,b=vault(u,j),vault(u,j+1)
                def lip(k):
                    x=w*cos(k*pi/18)
                    return u.at(x,0,np.interp(x,samples,sections[idx][:,2])-u.h)
                shell.q(a,b,lip(j+1),lip(j),'978c7e')
            for side in (-1,1):
                q=u.sub(side*(w+.35),0)
                q.b(0,0,2.02,.93,1.5,4.56,'988b76')
                q.b(0,0,3.81,1.14,1.67,.32,'d3c5ab')
                for j in range(10):
                    x0=side*(w+j*(19-w)/10)
                    x1=side*(w+(j+1)*(19-w)/10)
                    def edge(x):
                        return u.at(x,0,np.interp(x,samples,sections[idx][:,2])-u.h)
                    shell.q(edge(x0),edge(x1),u.at(x1,0,-1.),u.at(x0,0,-1.),'9f927f')
    return runs
