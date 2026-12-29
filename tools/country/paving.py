"""PR 740 rural roads. Run: python tools/country/paving.py path/to/map"""
import csv
from collections import defaultdict, Counter
import math
from pathlib import Path
import struct
import sys
import zlib
import numpy as np
import shapely as sh
from scipy.spatial import cKDTree
import pavegrade as pg

ROOT=Path(__file__).resolve().parents[2]
sys.path.extend(str(ROOT/'tools'/s) for s in ('town','shell'))
from streets import _triangles, _fit_grade
OUT=ROOT/'game/terrain/paving'
DOC=ROOT/'docs/design/godot3d/homes/paving'
SIZE=2004
CELL=501
MATERIALS=['平石收边','巷子','石砖','柏油（公路）','柏油','柏油（大街）','人行道石板','步道红砖','山径']
SIDE=6
SOIL,PAINT,IRON,YELLOW,BRASS,STEP,DARK=9,10,11,12,13,14,15


def unit(v):
    return v/np.maximum(1e-8,np.linalg.norm(v,axis=-1,keepdims=True))


def left(v):
    return np.column_stack((-v[:,1],v[:,0]))


def mosaic(tiles):
    return sh.union_all(tiles) if tiles else sh.Polygon()


class Decks:
    """Match the road bridge baker's offset vectors and end crossfalls."""
    def __init__(self,bridges):
        ends=[]
        spans=[]
        for row in bridges:
            a,b=row['两头']
            pts=np.array([a]+[[x,y,z] for x,y,_,z,*_ in row['墩']]+[b])
            normal=left(unit(np.gradient(pts[:,:2],axis=0)))
            half=row['宽']*.5+row['人行道宽']
            for k in [0,-1]:
                ends.append([*pts[k],*normal[k],half])
            right=normal*half
            spans.append(sh.Polygon(np.vstack([pts[:,:2]+right,(pts[:,:2]-right)[::-1]])).buffer(0))
        self.holes=mosaic(spans)
        self.ends=np.array(ends)
        self.index=cKDTree(self.ends[:,:2])

    def blend(self,xy,z,raise_by):
        distance,k=self.index.query(xy,distance_upper_bound=16.)
        iy=np.flatnonzero(distance<16.)
        if len(iy):
            x,y,h,c,s,w=self.ends[k[iy]].T
            dx,dy=xy[iy,0]-x,xy[iy,1]-y
            along=np.abs(dx*s-dy*c)
            across=np.abs(dx*c+dy*s)
            f=pg.smooth((w+.84-across)/.83)*pg.smooth((2.2-along)/2.16)
            z[iy]+=(h-z[iy])*f
            if raise_by is not None:raise_by[iy]*=1.-f
        if raise_by is not None:z+=raise_by
        return z


class Mesh:
    """Build in (x,y,height), pack indexed ground and detail in Godot xyz."""
    def __init__(self):
        self.blocks=[]

    def triangles(self,verts,mat):
        if len(verts):
            a=verts.reshape(-1,3,3)
            colors=np.full((*a.shape[:2],1),mat)
            self.blocks.append(np.concatenate([a,colors],axis=2).astype('<f4'))

    def quad(self,p,q,r,s,mat):
        quads=np.stack(np.broadcast_arrays(p,q,r,s),axis=-2).reshape(-1,4,3)
        self.triangles(quads[:,[0,1,2,0,2,3]],mat)

    def save(self,path):
        if not self.blocks:return [],0
        tri=np.concatenate(self.blocks)
        assert np.isfinite(tri).all()
        section=np.floor(tri.mean(1)[:,:2]/CELL).astype(int)
        raw=[]
        total=0
        for a,b in np.unique(section,axis=0):
            k=(section==[a,b]).all(axis=1)
            rows=tri[k].reshape(-1,4)
            # Split vertices along material boundaries. No per-face resources.
            pts,idx=np.unique(rows.view('V16').reshape(-1),return_inverse=True)
            points=pts.view('<f4').reshape(-1,4)
            positions=points[:,[0,2,1]]
            uv=np.column_stack((points[:,3],np.zeros(len(points),'f4')))
            uncompressed=positions.tobytes()+uv.tobytes()+idx.astype('<i4').tobytes()
            payload=zlib.compress(uncompressed,2)
            x,y=points[:,:2].min(axis=0)
            X,Y=points[:,:2].max(axis=0)
            raw.append(([x,y,X,Y,total,len(payload),len(uncompressed),len(points)],payload))
            total+=len(payload)
        assert total<45_000_000
        with path.open('wb') as output:
            for entry,packed in raw:output.write(packed)
        return [row for row,_ in raw],len(tri)


def foresteps(d):
    """The three forest approaches specify individual treads and landings."""
    forest=d/'精灵森林'
    routes=pg.read(forest/'地图'/'道路高度.json')['道路']
    for entry in pg.read(forest/'房子设计'/'小路台阶.json'):
        axis=sh.LineString(np.asarray(routes[entry['路']]['线形'])[:,:2])
        def point(s):return np.array(axis.interpolate(s).coords[0])
        for group in entry['全宽']:
            for i,run in enumerate(group['台阶']):
                u,v=run['从'],run['到']
                n=run['级数']
                base=run['下面平台海拔']
                for j in range(n):
                    yield point(u+(v-u)*j/n),point(u+(v-u)*(j+1)/n),base+.17*(j+1),entry['宽'],False
                end=group['台阶'][i+1]['从'] if i+1<len(group['台阶']) else group['到']
                if abs(end-v)>.001:
                    yield point(v),point(end),base+.17*n,entry['宽'],True
        for group in entry['之字石阶']:
            for run in group:
                p,q=np.array(run['下']),np.array(run['上'])
                n=run['级数']
                t=np.linspace(p[:2],q[:2],n+1)
                for j in range(n):
                    yield t[j],t[j+1],p[2]+.17*(j+1),1.7,False
                if math.dist(q[:2],run['平台到'])>.001:
                    yield q[:2],np.array(run['平台到']),q[2],1.7,True


def forest_mesh(mesh,steps):
    if not steps:return sh.Polygon()
    a,b,z,w,p=map(np.array,zip(*steps))
    axis=unit(b-a)
    side=left(axis)*w[:,None]*.5
    start=a-axis*.023
    end=b+axis*.018
    frame=np.stack((start-side,start+side,end+side,end-side),axis=1)
    top=np.concatenate((frame,np.broadcast_to(z[:,None,None],(*frame.shape[:2],1))),axis=2)
    mesh.quad(*top.transpose(1,0,2),STEP)
    for j in range(4):
        a=top[:,j]
        b=top[:,(j+1)%4]
        mesh.quad(a,b,b-[0,0,.48],a-[0,0,.48],SOIL)
    return sh.union_all(sh.polygons(frame))


def crossings(d):
    specs=[]
    for file in sorted((d/'格子').glob('*/小物件.geojson')):
        for f in pg.read(file)['features']:
            p=f['properties']
            k=p['kind']
            if k in ('arrow','yield','grate','tactile','dropw','dropk','refuge','stopline') or k.startswith('zeb'):
                specs.append((k,*f['geometry']['coordinates'],p['angle'],p['scale']))
    return specs


class Levels:
    def __init__(self,decks,objects):
        self.decks=decks
        entries=[]
        for k,x,y,a,s in objects:
            if k in ('tactile','dropk','dropw'):
                if k!='tactile':a+=math.pi/2
                entries.append([x,y,math.cos(a),math.sin(a),(1.03 if k=='dropw' else 1.89)*s])
        self.drop=np.asarray(entries)
        self.kerb=cKDTree(self.drop[:,:2])

    def elevation(self,p,walk=False):
        z=pg.layout(p)[0]
        rise=None
        if walk:
            _,ix=self.kerb.query(p)
            x,y,u,v,w=self.drop[ix].T
            dx,dy=p[:,0]-x,p[:,1]-y
            ramp=np.maximum((np.abs(dx*u+dy*v)-w)/.72,(np.abs(dx*v-dy*u)-1.12)/.83)
            rise=.012+.108*pg.smooth(ramp)
        return self.decks.blend(p,z,rise)

    def fit(self,t,walk=False):
        a=t.reshape(-1,2).astype('<f4')
        vertices,idx=np.unique(a.view('V8').reshape(-1),return_inverse=True)
        xy=vertices.view('<f4').reshape(-1,2)
        z=self.elevation(xy.astype(float),walk)
        return np.column_stack([xy,z])[idx].reshape(*t.shape[:-1],3)


def paving(g,mat,mesh,levels):
    if g.is_empty:return
    walk=mat==SIDE
    spacing=1.12 if walk else 2.45
    t=_triangles(g,spacing)
    if not len(t):return
    def level(x,y):return levels.elevation(np.column_stack([x,y]),walk)
    mesh.triangles(_fit_grade(levels.fit(t,walk),level,.023,.56),mat)
    # Side faces follow the ring vertices including holes, excluding internal tile cuts.
    edges=[]
    for ring in sh.get_rings(sh.get_parts(g.segmentize(spacing))):
        line=sh.get_coordinates(ring)
        edges.append(np.stack((line[:-1],line[1:]),axis=1))
    if not edges:return
    edges=np.concatenate(edges)
    a,b=levels.fit(edges,walk).transpose(1,0,2)
    depth=np.array([0,0,.27 if walk else .185])
    mesh.quad(a,b,b-depth,a-depth,SOIL if not walk else 0)

def detail(mesh,levels,objects,road,walk):
    faces=defaultdict(list)
    for k,x,y,a,s in objects:
        u=np.array((math.cos(a),math.sin(a)))
        v=np.array((-u[1],u[0]))
        def marking(poly,h=.021,mat=PAINT):
            xy=np.asarray(poly)@np.stack([u,v])+[x,y]
            pts=np.column_stack((xy,np.full(len(xy),h)))
            for i in range(1,len(xy)-1):
                faces[mat].append(pts[[0,i,i+1]])
        def box(l,t,w,d,h=.021,mat=PAINT):
            marking([(l-w/2,t-d/2),(l+w/2,t-d/2),(l+w/2,t+d/2),(l-w/2,t+d/2)],h,mat)
        if k.startswith('zeb'):
            width=int(k[3:])*s
            n=max(3,round(width/.96))
            for j in range(n):
                dx=width*((j+.5)/n-.5)
                for dy in (-1.2,-.4,.4,1.2):box(dx,dy,.52,.80)
        elif k=='stopline':
            box(0,0,3.92*s,.297)
        elif k=='arrow':
            box(-.25*s,0,1.6*s,.21*s)
            marking([(.55*s,-.49*s),(1.37*s,0),(.55*s,.49*s)])
        elif k=='yield':
            for j in range(-3,4):
                dx=j*.52*s
                for dy in (.061,.354):box(dx,dy,.311*s,.117)
                marking([(dx-.155*s,-.139),(dx,-.468),(dx+.155*s,-.139)])
        elif k=='grate':
            box(0,0,.684,.338,.013,IRON)
            for j in range(8):box((j-3.5)*.078,0,.043,.251,.017,DARK)
        elif k=='tactile':
            for j in range(10):
                dx=(j-4.5)*.35*s
                box(dx,0,.341*s,.441,.018,YELLOW)
                for t in (-1,1):box(dx+.079*t,0,.043,.307,.023,BRASS)
        elif k=='refuge':
            for sign in (-1,1):
                center=np.array([x,y])+sign*u*2.31*s
                angle=np.arange(12)*math.pi/6.
                xy=center+np.column_stack((np.cos(angle)*.6,np.sin(angle)*.47))@np.stack([u,v])
                z=levels.elevation(xy)
                top=np.column_stack([xy,z+.124])
                low=top-[0,0,.17]
                mesh.quad(top,np.roll(top,1,axis=0),np.roll(low,1,axis=0),low,0)
                mesh.triangles(np.stack([top,np.roll(top,1,axis=0),np.tile(top.mean(axis=0),(12,1))],axis=1),0)
    for mat,batch in faces.items():
        t=np.array(batch)
        p=t[:,:,:2].reshape(-1,2)
        t[:,:,2]+=levels.elevation(p,mat in (YELLOW,BRASS)).reshape(-1,3)
        mesh.triangles(t,mat)


def stripes(mesh,levels,dashes,road):
    if not len(dashes) or road.is_empty:return 0
    # Four short chords per dash; cut the entire dash if any corner leaves the roadway.
    sh.prepare(road)
    dashes=np.array(dashes)
    keep=sh.contains_xy(road,dashes[:,:,0],dashes[:,:,1]).all(axis=1)
    xy=dashes[keep]
    if not len(xy):return 0
    normal=left(unit(np.gradient(xy,axis=1)).reshape(-1,2)).reshape(xy.shape)
    points=levels.fit(np.stack((xy+normal*.061,xy-normal*.061),axis=2))
    points[:,:,:,2]+=.023
    a,b=points.transpose(2,0,1,3)
    mesh.quad(a[:,:-1],b[:,:-1],b[:,1:],a[:,1:],PAINT)
    return len(xy)


def zone(p):
    return chr(65+int(p[0]//SIZE))+str(1+int(p[1]//SIZE))


def lane_lines(objects):
    axes=[r for r in pg.source if r['种类'] in ('hw','rural','lane','main','street','ramp')]
    blocked=[pt[:2] for r in axes for pt in (r['线形'][0],r['线形'][-1])]
    blocked.extend([(x,y) for k,x,y,*_ in objects if k in ('stopline','refuge','yield') or k.startswith('zeb')])
    blocked.extend(pg.crossings[:,:2])
    nodes=cKDTree(blocked)
    # Hold the dashed centre line outside the signal arms at acute crossings.
    lines=defaultdict(list)
    for row in axes:
        if row['宽']<6.2 or row['种类'] in ('lane','ramp'):continue
        p,s=pg.profile(row)
        t=np.arange(4.2,s[-1]-2.,6.45)
        if not len(t):continue
        xy=pg.sample(p,s,t)[:,:2]
        mask=(nodes.query(xy)[0]>6.65)&(~sh.intersects_xy(pg.towns,*xy.T))
        mask&=pg.signal.query(xy)[0]>15.
        from scipy.interpolate import CubicHermiteSpline
        unique=np.r_[True,np.diff(s)>.0001]
        axis=p[unique,:2]
        tangents=unit(np.gradient(axis,axis=0))
        spline=CubicHermiteSpline(s[unique],axis,tangents)
        road=spline((t[mask,None]+np.linspace(-1.32,1.32,5)).ravel())
        for segment in road.reshape(-1,5,2):
            lines[zone(segment[2])].append(segment)
    return lines


def trails():
    result=[]
    for row in pg.source:
        if row['种类'] not in ('track','trail','steps'):continue
        axis=sh.LineString(np.asarray(row['线形'])[:,:2])
        if pg.towns.covers(axis):continue
        result.append(axis.buffer(row['宽']*.5,quad_segs=4,cap_style='flat').difference(pg.towns))
    return sh.STRtree(result)


def tunnels():
    walks=[]
    for r in pg.source:
        for segment in r['分段']:
            if segment['位置']!='隧道里' or not r['人行道宽']:continue
            line,arc=pg.profile(r)
            u,v=segment['起'],segment['止']
            t=np.r_[u-2.,arc[(arc>u)&(arc<v)],v+2.]
            route=sh.LineString(pg.sample(line,arc,t)[:,:2])
            walks.append(route.buffer(r['宽']*.5+r['人行道宽'],cap_style='flat').difference(pg.towns))
    return sh.STRtree(walks)


def clean_markers(objects):
    # Some service stations have decals but no paved polygon or height survey.
    # Preserve their source coordinates for map review, never stamp bare hills.
    found=[]
    ignored=[]
    polys=[sh.geometry.shape(f['geometry']) for file in sorted((outside/'格子').glob('*/路面.geojson'))
           for f in pg.read(file)['features']]
    grid=sh.STRtree(polys)
    for record in objects:
        k,x,y,a,s=record
        pt=sh.Point(x,y)
        gap=pt.distance(polys[grid.nearest(pt)])
        reason=''
        if k=='stopline' and pg.signal.query([x,y])[0]<10.:reason='平交：由铁道层放停车线'
        elif gap>.55:reason='最近路面距离超过0.55米'
        if reason: ignored.append([k,x,y,round(gap,2),reason])
        else: found.append(record)
    if len(sys.argv)==2:
        with (DOC/'hold.csv').open('w',encoding='utf-8-sig',newline='') as fp:
            writer=csv.writer(fp,lineterminator='\n')
            writer.writerow(['标记','x','y','离路面最近距离m','原因'])
            writer.writerows(ignored)
    return found


def shoulder(mesh,surfaces,road,limits,rect,levels):
    if road.is_empty:return
    # Gravel feather at exposed tarmac edges, no added kerb at rural junctions.
    rings=sh.get_rings(sh.get_parts(sh.orient_polygons(road.segmentize(1.85))))
    if not len(rings):return
    lines=[sh.get_coordinates(r) for r in rings]
    p=np.vstack([q[:-1] for q in lines])
    q=np.vstack([q[1:] for q in lines])
    n=-left(unit(q-p))
    sample=(p+q)*.5+n*.29
    barrier=mosaic([*surfaces[SIDE:],limits])
    sh.prepare(barrier)
    keep=sh.contains_xy(rect,*sample.T)&~sh.intersects_xy(barrier,*sample.T)&~sh.intersects_xy(pg.towns,*sample.T)
    if not keep.any():return
    p,q,n=p[keep],q[keep],n[keep]
    frame=np.stack((p,q,q+n*.31,p+n*.31),axis=1)
    pts=levels.fit(frame)
    pts[:,:2,2]-=.006
    pts[:,2:,2]-=.142
    mesh.quad(*pts.transpose(1,0,2),16)


def bake(key,cell):
    a,b,c,d=cell['范围']
    path=outside/'格子'/key/'路面.geojson'
    records=pg.read(path)['features'] if path.exists() else []
    shapes=defaultdict(list)
    for f in records:
        mat=MATERIALS.index(f['properties']['material'])
        shapes[mat].append(sh.geometry.shape(f['geometry']))
    rect=sh.box(a,b,c,d)
    for i in paths.query(rect,predicate='intersects'):
        shapes[8].append(paths.geometries[i].intersection(rect))
    for i in footways.query(rect,predicate='intersects'):
        shapes[SIDE].append(footways.geometries[i].intersection(rect))
    sections=Mesh()
    stair=forest_mesh(sections,treads[key])
    blocked=levels.decks.holes.intersection(rect).union(stair)
    # Apply priority at junctions without a second, coincident asphalt layer.
    surfaces=[]
    for mat in range(9):
        g=mosaic(shapes[mat])
        g=g.difference(blocked) if not g.is_empty else g
        if not g.is_empty:
            blocked=blocked.union(g)
            paving(g,mat,sections,levels)
        surfaces.append(g)
    road=mosaic(surfaces[:SIDE])
    shoulder(sections,surfaces,road,stair.union(levels.decks.holes.intersection(rect)),rect,levels)
    n=stripes(sections,levels,lines[key],road)
    detail(sections,levels,markers[key],road,surfaces[SIDE])
    result,count=sections.save(OUT/(key+'.bin'))
    totals=[key,len(records),*(round(g.area,2) for g in surfaces),len(markers[key]),n,len(treads[key]),count,len(result)]
    return key,result,totals


def run(d):
    global outside,paths,footways,treads,lines,markers,levels
    outside=d/'城外'
    tiles=pg.read(outside/'格子.json')['格子']
    pg.setup(d)
    decks=Decks(pg.read(outside/'全图'/'城外公路桥.json')['桥'])
    DOC.mkdir(exist_ok=True,parents=True)
    objects=clean_markers(crossings(outside))
    markers=defaultdict(list)
    for obj in objects:markers[zone(obj[1:3])].append(obj)
    paths=trails()
    footways=tunnels()
    levels=Levels(decks,objects)
    lines=lane_lines(objects)
    treads=defaultdict(list)
    for t in foresteps(d):treads[zone(t[0])].append(t)
    OUT.mkdir(exist_ok=True,parents=True)
    DOC.mkdir(exist_ok=True,parents=True)
    import concurrent.futures
    tiles=sorted(tiles.items(),key=lambda p:p[1]['次序'])
    if len(sys.argv)>2:tiles=[p for p in tiles if p[0] in sys.argv[2:]]
    index={}
    counts=[]
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        jobs=[pool.submit(bake,*item) for item in tiles]
        for job in jobs:
            key,result,totals=job.result()
            if result:index[key]=result
            counts.append(totals)
            print(key,totals[-3:],flush=True)
    if len(tiles)!=97:return
    with (OUT/'index.bin').open('wb') as fp:
        for name,parts in index.items():
            for row in parts:
                fp.write(struct.pack('<4s4f4I',name.encode(),*row))
    with (DOC/'cells.csv').open('w',encoding='utf-8-sig',newline='') as fp:
        writer=csv.writer(fp,lineterminator='\n')
        writer.writerow(['格子','原始面数',*[m+'㎡' for m in MATERIALS],'街面小件','虚线段数','台阶及平台','三角面','分块'])
        writer.writerows(counts)
    print('totals',np.sum([row[1:]for row in counts],axis=0))


if __name__=='__main__':
    run(Path(sys.argv[1]))
