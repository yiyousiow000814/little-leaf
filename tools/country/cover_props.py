"""Bake PR 740 open-ground prop rows. python tools/country/cover_props.py PATH_TO_CODEX
Set GODOT to the engine executable. Use the town/crossings Python environment. Re-run after terrain or entry patches.
"""
from collections import Counter, defaultdict
import hashlib, os, tempfile
import csv, io, json, math, struct, subprocess, sys, zipfile, zlib
from pathlib import Path

import numpy as np
from scipy.spatial import ConvexHull
from scipy.ndimage import map_coordinates
import shapely as sh
import crossings as cr
import doorway_walk as walk

VERSION = 'e3ac664e'
CSV_DIR = 'docs/design/world/codex/共用/空地/要放的东西'
WORLD = walk.GAME/'terrain'
OUT = WORLD/'cover'


def read_rows():
    raw = subprocess.check_output(['git','archive','--format=zip',VERSION,CSV_DIR],cwd=cr.ROOT)
    with zipfile.ZipFile(io.BytesIO(raw)) as files:
        for file in sorted(files.namelist()):
            if file.endswith('.csv'):
                rows = csv.reader(files.read(file).decode('utf-8-sig').splitlines())
                next(rows)
                for x,z,k,s,a,_ in rows:
                    yield Path(file).stem,float(x),float(z),k,float(s),math.radians(float(a))


def grade(points):
    # Apply exact runtime page corrections, including later sill and landing grades.
    with (WORLD/'atlas/full.bin').open('rb') as f:
        dem = np.frombuffer(walk.packet(f),'<f4').reshape(2934,4668)
    base = map_coordinates(dem,points.T[::-1]/6-.5,order=1,mode='nearest')
    updates = defaultdict(list)
    for p in ['rooms/soil','rooms/thresholds','rooms/crossing56','outland/grade',
              'terraces/soil','rooms/sill_grade','places/station_grade']:
        with (WORLD/(p+'.bin')).open('rb') as f:
            while page := f.read(16):
                n = struct.unpack('<I',f.read(4))[0]
                updates[page.rstrip(b'\0').decode()].append(np.frombuffer(f.read(n*8),'u4,f4'))
    tile = np.floor((points-3)/768).astype(int)
    keys = tile[:,0] + tile[:,1]*100
    for key in np.unique(keys):
        ix = np.nonzero(keys == key)[0]
        x,z = tile[ix[0]]
        name = f'{x}_{z}.bin'
        path = WORLD/'atlas'/name
        if not path.exists():continue
        with path.open('rb') as f:
            delta = np.frombuffer(walk.packet(f),'<f4').copy()
        for patch in updates[name]:
            delta[patch['f0']]=patch['f1']
        local = points[ix]-[x*768+3,z*768+3]
        base[ix] += map_coordinates(delta.reshape(769,769),local.T[::-1],order=1)
    return base


def models(rows, design):
    lib = cr.read(WORLD/'crossings/index.json')['meshes']
    dims = cr.read(design/'共用/小物件名称和大小.json')['物件']
    cr.library,cr.stream = {},io.BytesIO()
    bounds = {}
    with (WORLD/'crossings/library.bin').open('rb') as source:
        for k in sorted(set(row[3] for row in rows)):
            if k not in lib:
                cr.template(k,dims,0)
                cr.record(k)
            for key in [k,k+'_1',k+'_2']:
                if key not in lib and key not in cr.library:continue
                blob = source if key in lib else cr.stream
                pos,n,m = (lib if key in lib else cr.library)[key]
                blob.seek(pos)
                verts=np.frombuffer(zlib.decompress(blob.read(n)),dtype='<f4',count=m//39*9).reshape(-1,3)
                bounds[key]=np.unique(verts.astype(float),axis=0)
    # Crossings overrides the old library shrub with a procedural mesh.
    with tempfile.TemporaryDirectory() as tmp:
        script=Path(__file__).resolve().with_name('cover_prop_shapes.gd')
        subprocess.run([os.environ.get('GODOT','godot'),'--headless','--path',str(walk.GAME),
                        '--script',str(script),'--quit-after','5','--',tmp],check=True)
        for key in ('bush','bush_1','bush_2'):
            verts=np.fromfile(Path(tmp)/(key+'.bin'),dtype='<f4').reshape(-1,3).astype(float)
            bounds[key]=verts[ConvexHull(verts).vertices]
    return bounds


def obstruction(footprints, low, high, omitted):
    # Review the actual streamed mesh, not just the design polygons. Use a summed
    # area table to reject most faces before any projected triangle intersections.
    with (walk.PLACES/'index.bin').open('rb') as f:
        paths,regions=json.loads(walk.packet(f))
    bounds=sh.bounds(footprints)
    tree=sh.STRtree(footprints)
    for p in ['outland/ground','outland/index']:
        for _,_,(x,y,z,X,Y,Z) in cr.read(WORLD/(p+'.json'))['streams'].values():
            for i in tree.query(sh.box(x,z,X,Z),predicate='intersects'):
                if y<high[i] and Y>low[i]: omitted.setdefault(i,'outland')
    with (walk.PLACES/'atlas.bin').open('rb') as atlas:
        for slug,region in regions.items():
            (x,z),(w,d) = region[:2]
            ids=tree.query(sh.box(x-16,z-16,x+w+16,z+d+16))
            if not len(ids):continue
            if slug=='shell':
                homes=cr.read(walk.GAME/'shell/homes.json')['doors']
                doors=[[k,x,y,z,0.,0.,1.8] for k,door in homes.items() for x,z,y in [door['center']]]
                patches=None
            else:
                doors,patches=walk.entrances(slug)
            for _,dx,dy,dz,ux,uz,width,*_ in doors:
                for i in tree.query(sh.Point(dx,dz),predicate='dwithin',distance=width*.5+1.1):
                    if low[i]-2<dy<high[i]:omitted.setdefault(i,'entrance')
            origin=np.floor(bounds[ids,:2].min(axis=0)).astype(int)-1
            size=np.ceil(bounds[ids,2:].max(axis=0)).astype(int)-origin+2
            gate=np.zeros(size[::-1],np.int32)
            for i in ids:
                a,b,c,d=(np.floor(bounds[i]).astype(int)-np.tile(origin,2))
                gate[b:d+1,a:c+1]=1
            counts=gate.cumsum(0,dtype=np.int32).cumsum(1,dtype=np.int32)
            for label,block in walk.sources(slug,paths,atlas,regions,patches):
                v=np.frombuffer(block,'<f4').reshape(-1,3,3)
                def limits(j,start,n):
                    a,b,c=v[:,0,j],v[:,1,j],v[:,2,j]
                    lo=np.floor(np.minimum(np.minimum(a,b),c)).astype(np.int32)-start-1
                    hi=np.floor(np.maximum(np.maximum(a,b),c)).astype(np.int32)-start
                    return np.clip(lo,0,n-1),np.clip(hi,0,n-1)
                a,c=limits(0,origin[0],size[0])
                b,d=limits(2,origin[1],size[1])
                near=v[(counts[d,c]-counts[b,c]-counts[d,a]+counts[b,a])>0]
                if not len(near):continue
                # Convex hull handles perfectly vertical walls, posts and fences as lines.
                faces=sh.convex_hull(sh.multipoints(near[:,:,[0,2]]))
                f,i=tree.query(faces,predicate='intersects')
                hit=(near[f,:,1].max(axis=1)>low[i]) & (near[f,:,1].min(axis=1)<high[i])
                for idx in np.unique(i[hit]):omitted.setdefault(idx,label)
            if patches:patches[0].close()
            print(slug,len(omitted),flush=True)


def support_samples(poly):
    """All vertices where a 1 m terrain triangle meets the projected hull."""
    edge=sh.get_coordinates(poly)
    a=edge[:-1]
    b=edge[1:]
    pieces=[a]
    for axis in [(1.,0.),(0.,1.),(1.,1.)]:
        u,v=a@axis,b@axis
        levels=np.arange(math.ceil(u.min()),math.ceil(u.max()))
        i,j=np.where((u[:,None]>levels)!=(v[:,None]>levels))
        t=(levels[j]-u[i])/(v[i]-u[i])
        pieces.append(a[i]+(b[i]-a[i])*t[:,None])
    x,z,X,Z=map(math.floor,poly.bounds)
    grid=np.mgrid[x:X+1,z:Z+1].reshape(2,-1).T
    pieces.append(grid[sh.intersects_xy(poly,*grid.T)])
    return np.vstack(pieces)


def mesh_grade(points):
    # Match world.gd's 1 m close terrain triangles, including the anti-diagonal.
    cells=np.floor(points).astype(int)
    x,z=(points-cells).T
    corners=cells[:,None,:]+np.array([[0,0],[1,0],[0,1],[1,1]])
    unique,index=np.unique(corners.reshape(-1,2),axis=0,return_inverse=True)
    h=grade(unique.astype(float))[index].reshape(-1,4)
    return np.where(x+z<=1.,h[:,0]*(1-x-z)+h[:,1]*x+h[:,2]*z,
                    h[:,3]*(x+z-1)+h[:,1]*(1-z)+h[:,2]*(1-x))


def bake(design):
    rows=list(read_rows())
    assert len(rows)==5592
    shapes=models(rows,design)
    used=Counter()
    samples,footprints,names,heights=[],[],[],[]
    horizontal=[]
    for district,x,z,k,s,a in rows:
        variant=k+'_'+str(used[k]%3)
        name=variant if variant in shapes else k
        used[k]+=1
        names.append(name)
        vertices=shapes[name]*s
        c,t=math.cos(a),math.sin(a)
        projected=vertices[:,[0,2]] @ np.array([[c,t],[-t,c]])
        horizontal.append((projected,vertices[:,1]))
        hull=sh.convex_hull(sh.multipoints(projected+[x,z]))
        samples.append(support_samples(hull))
    levels=mesh_grade(np.vstack(samples))
    fitted=[]
    feet=[]
    # Fit a tangent at the actual object, not the empty corners of a rectangle.
    chunks=np.split(levels,np.cumsum([len(s) for s in samples])[:-1])
    for i,(_,x,z,k,_,_) in enumerate(rows):
        basis=np.column_stack((samples[i]-[x,z],np.ones(len(samples[i]))))
        dx,dz,h=np.linalg.lstsq(basis,chunks[i],rcond=None)[0]
        slope=np.round([dx,dz],5)
        fitted.append((slope[0],slope[1],h))
        # Account for the final Godot tilt. Use the union of both silhouettes,
        # including all overhanging foliage, instead of testing a smaller base.
        flat,y=horizontal[i]
        n=np.sqrt(1+slope@slope)
        offset=(y+(flat@slope)/(1+n))/n
        tilted=flat-offset[:,None]*slope
        vertical=(y+flat@slope)/n
        heights.append(float(vertical.max()))
        # Rock and shrub models include their own sunken roots. Use the
        # pivot as their soil datum. For furniture, test actual low vertices.
        if k in ('bush','rocks','stump3','cloth'):
            feet.append((np.array([[x,z]]),np.array([0.])))
        else:
            contact=y<=max(y.min()+.025,.015)
            feet.append((tilted[contact]+[x,z],vertical[contact]))
        hull=sh.convex_hull(sh.multipoints(np.vstack([flat,tilted])+[x,z]))
        footprints.append(hull)
        samples[i]=support_samples(hull)
    levels=mesh_grade(np.vstack(samples))
    chunks=np.split(levels,np.cumsum([len(s) for s in samples])[:-1])
    lo=np.array([s.min() for s in chunks])
    hi=np.array([s.max() for s in chunks])
    excluded={i:'grade' for i in np.nonzero(hi-lo>.25)[0]}
    ground=mesh_grade(np.vstack([p for p,_ in feet]))
    start=0
    for i,(points,y) in enumerate(feet):
        dx,dz,h=fitted[i]
        # Prevent floating on a convex ridge or excessive sinking in a hollow.
        # Preserve intentional below-ground stem and post lengths.
        gap=h+y-ground[start:start+len(points)]
        start+=len(points)
        adjustment=max(0.,gap.min()+.002)
        if rows[i][3] in ('bush','rocks','stump3','cloth'):
            adjustment=gap[0]
        elif gap.min()<-.055:
            adjustment=gap.min()+.055
        fitted[i]=(dx,dz,h-adjustment)
    print('Before geometry checks',len(excluded),flush=True)
    obstruction(footprints,lo+.044,hi+heights,excluded)
    # Adjacent district tables can overlap. Preserve the intentional clusters
    # of bushes but drop duplicate centres and avoid shared footprints for props.
    neighbours=sh.STRtree(footprints)
    for i,shape in enumerate(footprints):
        if i in excluded:continue
        for j in neighbours.query(shape,predicate='intersects'):
            if j>=i or j in excluded:continue
            if rows[i][1:3]==rows[j][1:3]:
                excluded[i]='duplicate'
                break
            if rows[i][3]!='bush' or rows[j][3]!='bush':
                excluded[i]='other_prop'
                break
    pages=defaultdict(lambda:defaultdict(list))
    report=[]
    counts=Counter()
    for i,(district,x,z,k,s,a) in enumerate(rows):
        if i in excluded:
            report.append([district,x,z,k,excluded[i],round(float(hi[i]-lo[i]),4)])
            continue
        dx,dz,h=fitted[i]
        key=(int(x//128),int(z//128))
        pages[key][names[i]].append([x,round(h,4),z,round(a,7),s,round(dx,5),round(dz,5)])
        counts[k]+=1
    OUT.mkdir(exist_ok=True)
    index={'revision':VERSION,'requested':len(rows),'placed':counts,'skipped':report,
           'meshes':cr.library,'pages':[]}
    with io.BytesIO() as f:
        f.write(cr.stream.getvalue())
        for (x,z),page in sorted(pages.items()):
            data=json.dumps(page,separators=(',',':')).encode()
            blob=zlib.compress(data)
            index['pages'].append([x,z,f.tell(),len(blob),len(data)])
            f.write(blob)
        payload=f.getvalue()
    assert sum(counts.values())+len(report)==len(rows)
    publish(OUT,payload,index)
    print(sum(counts.values()),counts,Counter(excluded.values()))


def publish(folder,payload,index):
    # Preserve open file handles on running clients. A Windows sharing
    # violation must leave the old game files intact, never truncate in place.
    index['payload_sha256']=hashlib.sha256(payload).hexdigest()
    with tempfile.TemporaryDirectory(dir=folder) as temp:
        data=Path(temp)/'props.bin'
        meta=Path(temp)/'props.json'
        data.write_bytes(payload)
        meta.write_bytes((json.dumps(index,separators=(',',':'),ensure_ascii=False)+'\n').encode())
        data.replace(folder/data.name)
        meta.replace(folder/meta.name)


if __name__=='__main__':
    bake(Path(sys.argv[1]))
