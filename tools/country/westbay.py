"""Restore surveyed West Bay slopes, local houses and moving doors in world.tscn."""
from pathlib import Path
import csv
import json
import io
import sys
import struct
import subprocess
import zlib
from collections import defaultdict

import numpy as np
from scipy.ndimage import map_coordinates
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
import shapely as sh
from shapely.geometry import shape

BASE = '0d419827e39abb592511b8ff63e91bcd63cf4a62'
DESIGN = '83ed17294ebd083b7db5b931461e1648e207b4a4'
AREA = Path('game/town/westbay')
T = Path('game/terrain')
DOC = Path('docs/design/godot3d/homes/round19/terrain')
LAYERS = ['rooms/soil','rooms/thresholds','rooms/crossing56','outland/grade',
          'terraces/soil','rooms/sill_grade','places/station_grade','elder/soil']
PAGE = '4_13.bin'
ORIGIN = np.array([3075,9987])
ZIP = Path('game/terrain/places')


def prior(path,version=BASE):
    return subprocess.check_output(['git','-c','gc.auto=0','show',version+':'+Path(path).as_posix()])


def source(name):
    return json.loads(prior('docs/design/world/codex/西湾村/地图/'+name,DESIGN))


def emit(name,cols,rows):
    with (DOC/name).open('w',encoding='utf-8-sig',newline='') as f:
        out = csv.writer(f, lineterminator='\n')
        out.writerow(cols.split())
        out.writerows(rows)


def packed(a):
    return json.dumps(a,separators=(',',':')).encode()


def with_header(obj,body):
    raw = packed(obj)
    return struct.pack('<I',len(raw))+raw+body


def block(f):
    n,k = struct.unpack('<II',f.read(8))
    raw = zlib.decompress(f.read(k))
    assert n==len(raw)
    return raw


def chunk(data):
    b = zlib.compress(data,3)
    return struct.pack('<II',len(data),len(b))+b


def streams(layer):
    rows = json.loads((AREA/(layer+'.json')).read_bytes())['streams'][0]
    with (AREA/(layer+'00.bin')).open('rb') as f:
        for k,owner in rows:
            at = f.tell()
            v = np.frombuffer(block(f),'<f4').reshape(-1,3)
            for _ in range(3):
                block(f)
            yield at,k,str(owner),v


def u32(f):
    return struct.unpack('<I',f.read(4))[0]


def samples(layer):
    file = io.BytesIO(layer)
    while tag:=file.read(16):
        n = u32(file)
        if tag.rstrip(b'\0').decode()==PAGE:
            yield np.frombuffer(layer,'u4,f4',count=n,offset=file.tell())
        file.seek(n*8,1)


def smooth(v):
    t = np.clip(v,0,1)
    return t*t*(3-2*t)


def sample(image,points):
    return map_coordinates(image,points[:,::-1].T,order=1,mode='nearest')


def bridge():
    road = next(p for p in source('道路高度.json')['道路'] if p['名字']=='西湾公路')
    assert {'起':2059,'止':2568,'位置':'桥上'} in road['分段']
    p = np.array(road['线形'])
    station = np.r_[0,np.cumsum(np.linalg.norm(np.diff(p[:,:2],axis=0),axis=1))]
    t = np.arange(2040,2580,.25)
    line = np.stack([np.interp(t,station,a) for a in p.T],axis=1)
    axis = cKDTree(line[:,:2])
    def project(xy):
        gap,k = axis.query(xy)
        return gap,t[k],line[k,2]
    return line,t,project


def foundation(stage):
    line,station,project = bridge()
    heights = {str(p[0]):p[1] for p in source('房子高度.json')['房子']}
    shapes = {str(p['properties']['id']):shape(p['geometry']) for p in source('房子.geojson')['features']}
    homes = json.loads((AREA/'houses.json').read_bytes())['anchors']
    shifts = {k:round(heights[k]-row[1],4) for k,row in homes.items() if abs(heights[k]-row[1])>1}
    # 11496 has a separately solved ten-tread route to the dock lane.
    del shifts["11496"]
    assert len(shifts)==24 and shifts['11462']==-9.189
    # Only the west side of this single tile intersects the surveyed town.
    with (T/'atlas/full.bin').open('rb') as f:
        dem = np.frombuffer(block(f),'<f4').reshape(2934,4668)
    page = T/'atlas'/PAGE
    f = io.BytesIO(prior(page))
    ground = np.frombuffer(block(f),'<f4').copy()
    effective = ground.copy()
    overlays = {T/(key+'.bin'):bytearray(prior(T/(key+'.bin'))) for key in LAYERS}
    for raw in overlays.values():
        for rows in samples(raw):
            effective[rows['f0']] = rows['f1']
    z,x = np.mgrid[10260:10561,3320:3701]
    xy = np.column_stack([x.ravel(),z.ravel()])
    u,v = (xy-ORIGIN).T
    ids = v*769+u
    raw = sample(dem,(xy-3.)/6.)
    old = raw+effective[ids]
    distance,s,h = project(xy)
    # Remove the false embankment only where the local town grade has actually
    # filled the air below the viaduct. The original abutments remain fixed.
    weight = smooth((42-distance)/24)*smooth((s-2060)/27)*smooth((2568-s)/30)
    change = (raw-old)*weight*(old>raw)
    target = old+change
    # At the two surface-road junctions, keep the existing carriageway support.
    # The elevated shoulder and the garden beneath it must have separate grades.
    nearest = np.full(len(xy),999.)
    influence = np.zeros(len(xy))
    level = old.copy()
    for key in sorted(shifts):
        geom = shapes[key]
        a,b,c,d = geom.bounds
        hit = np.flatnonzero((xy[:,0]>a-13)&(xy[:,0]<c+13)&(xy[:,1]>b-13)&(xy[:,1]<d+13))
        dist = sh.distance(geom,sh.points(xy[hit]))
        take = (dist<nearest[hit])&(dist<12)
        use = hit[take]
        nearest[use] = dist[take]
        level[use] = heights[key]-.065
        influence[use] = smooth((12-dist[take])/10)
    # Return to the six-metre survey beyond the wall bedding. The first ring
    # under each facade is at least 65 mm below finished floor.
    seat = smooth((4-nearest)/2.55)
    design = raw+seat*(np.minimum(level,raw+.35)-raw)
    design = np.where((nearest<1.43)&(level-design>.4),level-.4,design)
    target = target + influence*(design-target)
    # Restore the garden samples specified separately in the design review.
    points = list(csv.DictReader((DOC.parents[1]/'round17/grade/points.csv').open(encoding='utf-8-sig')))
    checkpoints = [r for r in points if r['地区']=='西湾村']
    assert len(checkpoints)==17
    for row in checkpoints:
        anchor = np.array([int(row['X']),int(row['Y'])])
        weight = smooth((5-np.linalg.norm(xy-anchor,axis=1))/4)
        target += weight*(np.minimum(raw,np.where(nearest<=1.43,level,raw))-target)
    # Keep stoop landing levels tied to their own dwelling, never the high road.
    stoops = ZIP/'stoops.json'
    data = json.loads(prior(stoops))
    foot = {}
    for step in data['westbay']:
        k = step[0]
        if k not in shifts:continue
        for i in (7,8):
            step[i] = round(step[i]+shifts[k],5)
        foot[k] = step[7]
    with (ZIP/'entries/westbay.bin').open('rb') as fh:
        gates = json.loads(fh.read(u32(fh)))[0]
    for gate in gates:
        key = str(gate[0])
        if key not in shifts:continue
        p = np.array([gate[1],gate[3]])
        pad = foot.get(key,gate[2]+shifts[key]-.105)
        weight = smooth((2.7-np.linalg.norm(xy-p,axis=1))/1.15)
        target += weight*(pad-target)
    # Fixed neighbouring buildings stay on their existing foundations.
    for k in sorted(homes.keys()-shifts.keys()):
        geom = shapes[k]
        a,b,c,d = geom.bounds
        hit = np.flatnonzero((xy[:,0]>a-4)&(xy[:,0]<c+4)&(xy[:,1]>b-4)&(xy[:,1]<d+4))
        dist = sh.distance(geom,sh.points(xy[hit]))
        target[hit] += smooth((3.6-dist)/2.15)*(old[hit]-target[hit])
    delta = np.zeros_like(effective)
    delta[ids] = target-old
    delta[abs(delta)<.001] = 0.
    assert np.count_nonzero(delta.reshape(769,769)[[0,-1]])==0
    assert np.count_nonzero(delta.reshape(769,769)[:,[0,-1]])==0
    stage[page] = chunk((ground+delta).tobytes())+f.read()
    after = np.frombuffer(block(io.BytesIO(stage[page])),'<f4').copy()
    for path,rawbytes in overlays.items():
        for rows in samples(rawbytes):
            rows['f1'] += delta[rows['f0']]
            after[rows['f0']] = rows['f1']
        if rawbytes!=prior(path):stage[path] = rawbytes
    assert np.max(abs(after-effective-delta))<.0001
    stage[stoops] = packed(data)+b'\n'
    def survey(q):
        ref = sample(dem,(q-3.)/6.)
        return ref+sample(effective.reshape(769,769),q-ORIGIN),ref+sample(after.reshape(769,769),q-ORIGIN)
    audit = []
    for r in checkpoints:
        e,n = int(r['X']),int(r['Y'])
        before,now = survey(np.array([[e,n]]))
        audit.append([r['编号'],r['旧参照'],e,n,float(r['新底图']),round(float(before[0]),4),
                      round(float(now[0]),4),round(float(now[0])-float(r['新底图']),4)])
    emit('points.csv','check target x y map_m old_m ground_m offset_m',audit)
    assert max(abs(r[-1]) for r in audit)<.16
    cut = ((station>=2059)&(station<=2568))[::4]
    l = line[::4][cut]
    z0,z1 = survey(l[:,:2])
    emit('deck.csv','s x y deck_m old_m ground_m clearance_before_m clearance_after_m',
         np.round(np.column_stack([station[::4][cut],l,z0,z1,l[:,2]-z0,l[:,2]-z1]),4))
    print('removed',np.count_nonzero(delta),delta.min(),delta.max(),'deck',
          sum(l[:,2]-z0>2),sum(l[:,2]-z1>2),np.max(l[:,2]-z1))
    return shifts,delta.reshape(769,769),survey,project,homes,heights


def interiors(stage, shifts, heights):
    # These rows are the sole transforms for furniture, staircases, interior
    # doors and indoor lights. Their compressed payloads remain intact.
    bank = Path('game/town/interior_data/westbay.bin')
    f = io.BytesIO(prior(bank))
    plans = json.loads(f.read(u32(f)))
    moved = set()
    for plan in plans:
        k = plan[0]
        if k in shifts:
            assert abs(plan[2]+shifts[k]-heights[k])<.001
            plan[2] = heights[k]
            moved.add(k)
    assert moved == set(shifts)-{'17209'}
    stage[bank] = with_header(plans,f.read())
    path = T/'rooms/areas.bin'
    # Other regions can have their own height fixes in this shared index.
    f = io.BytesIO(path.read_bytes())
    key = 'westbay'
    meta = json.loads(f.read(u32(f)))
    body = f.read()
    spec = meta[1][key]
    pos,n = spec[6:8]
    cells = json.loads(zlib.decompress(body[pos:pos+n]))
    for cell in cells:
        cell[2] = min(plans[i][2]-3 for i in cell[4])
        cell[3] = max(plans[i][2]+5+4*plans[i][11] for i in cell[4])
    raw = packed(cells)
    span = zlib.compress(raw,6)
    spec[1] = min(cell[2] for cell in cells)
    spec[4] = max(cell[3] for cell in cells)
    spec[7:9] = [len(span),len(raw)]
    for item in meta[1].values():
        if item[6]>pos:item[6]+=len(span)-n
    stage[path] = with_header(meta,body[:pos]+span+body[pos+n:])
    for item in meta[1].values():
        file = io.BytesIO(stage[path])
        file.seek(4+u32(file)+item[6])
        assert len(zlib.decompress(file.read(item[7])))==item[8]


def rigid(v, shift, join=0.0, max_width=12):
    # A bench, a shrub or a planter moves with its footprint, never a different
    # distance at each corner. In the prop stream the legs and top of a bench
    # can use separate vertices, so group near neighbours as well.
    xyz,inv = np.unique(v,axis=0,return_inverse=True)
    a = inv.ravel()
    b = np.roll(a.reshape(-1,3),1,axis=1).ravel()
    if join:
        u,k = cKDTree(xyz).query_pairs(join,output_type='ndarray').T
        a,b = np.r_[a,u],np.r_[b,k]
    graph = coo_matrix((np.ones(len(a)),(a,b)),shape=(len(xyz),len(xyz)))
    _,idx = connected_components(graph,directed=False)
    keys = idx[inv.ravel()]
    grouped = np.argsort(keys)
    groups = np.split(grouped,np.flatnonzero(np.diff(keys[grouped]))+1)
    for rows in groups:
        if not np.any(shift[rows]):continue
        points = v[rows]
        if np.ptp(points[:,[0,2]],axis=0).max()<=max_width:
            feet = points[:,1] < points[:,1].min()+.18
            shift[rows] = np.median(shift[rows[feet]])


def exterior(stage,shifts,delta,survey,project,homes,heights):
    # Tag stream offsets by owner. Far meshes are groups of the original
    # support vertices, matched exactly rather than by distance to a house.
    owner = {}
    shell = {}
    xyz = defaultdict(set)
    plate = sh.union_all([shape(g['geometry']) for g in source('路面.geojson')['features']
                          if g['properties']['material'] in ('柏油（公路）','人行道石板')])
    sh.prepare(plate)
    risks = set()
    for pos,kind,key,v in streams('houses'):
        owner[pos] = key
        if key in shifts:
            shell[pos] = shifts[key]
            xyz[key].update(map(bytes,v))
            hit = sh.contains_xy(plate,v[:,0],v[:,2])
            if hit.any():
                _,_,deck = project(v[hit][:,[0,2]])
                if np.any(v[hit,1]+shifts[key]>deck-.60):risks.add(key)
    with (ZIP/'index.bin').open('rb') as f:
        paths,regions = json.loads(block(f))
    far = {}
    trees = {}
    with (ZIP/'atlas.bin').open('rb') as f:
        for area in regions['westbay'][4]:
            at = area[7]
            f.seek(at)
            if area[6]==3:
                groups = json.loads(block(f))
                for kind,rows in groups.items():
                    xy = np.array(rows)[:,[0,2]]
                    values = sample(delta,xy-ORIGIN)
                    if np.any(values):
                        trees.setdefault(at,{})[kind] = np.round(values.astype(float),5).tolist()
            if area[6]!=0 or area[8]==0:continue
            v = np.frombuffer(block(f),'<f4').reshape(-1,3)
            f.seek(at+area[8])
            records = np.frombuffer(f.read(area[9]*16),'<i4').reshape(-1,4)
            keys = {owner[row[1]] for row in records}
            values = {}
            for key in keys.intersection(shifts):
                for point in xyz[key]:
                    values[point] = shifts[key]
            offsets = np.array([values.get(bytes(row),0.) for row in v])
            if offsets.any():
                assert np.all(np.ptp(offsets.reshape(-1,3),axis=1)==0)
                breaks = np.flatnonzero(np.diff(np.r_[0.,offsets,0.])!=0)
                far[at] = [[int(start),int(end),float(offsets[start])] for start,end in zip(breaks,breaks[1:]) if offsets[start]]
    # Ground-bound scenery only. Leave the road, structural piers, upper
    # sidewalks, railings, elevated traffic, kerbs and street lamps intact.
    parts = {}
    blob = bytearray()
    for layer in ('earth','yards','fixtures','leaves','streets'):
        for pos,kind,_,v in streams(layer):
            if layer=='earth' and kind not in ('Paving','Timber','Stone'):continue
            if layer=='fixtures' and (kind=='Stone' or v[:,0].min()>3518):continue
            if layer=='streets' and kind not in ('Path','Stone','SandRoad','Timber','Paving'):continue
            verts = v[:,[0,2]]
            shift = sample(delta,verts-ORIGIN)
            if not np.any(shift):continue
            b,s,h = project(verts)
            if layer=='earth' and kind=='Paving' and np.all((b<9)&(abs(v[:,1]-h)<.4)):
                # The eastern deck edging has its own record and is not garden paving.
                continue
            if layer=='fixtures':
                # Omit bridge structure, including the handrails above abutments.
                shift[(b<=9.5)&(s>2059)&(s<2568)] = 0.
            if not np.any(shift):continue
            if kind=='Props':
                rigid(v,shift,.50)
            elif kind=='Shrubs':
                rigid(v,shift,.0,2.)
            elif layer=='yards':
                rigid(v,shift,.0,1.7)
            # Shared edge vertices use a single displacement.
            tag = layer+'00.bin'
            parts.setdefault(tag,{})[pos] = len(blob)
            blob.extend(chunk(shift.astype('<f4').tobytes()))
    meta = dict(shifts=shifts,shell=shell,far=far,trees=trees,parts=parts)
    assert 69741 not in parts.get('earth00.bin',{})
    stage[ZIP/'westbay.bin'] = with_header(meta,blob)
    rows = []
    for key in sorted(shifts,key=int):
        x,z,y = homes[key][:3]
        rows.append([key,x,y,z,heights[key],shifts[key],int(key in risks)])
    emit('houses.csv','id x y old_floor_m floor_m shift_m check_deck_overlap',rows)
    print('Moved shells',len(shell),'far',len(far),'trees',len(trees),'risks',risks,'parts',sum(map(len,parts.values())))


def main():
    DOC.mkdir(parents=True,exist_ok=True)
    stage = {}
    shifts,delta,survey,project,homes,heights = foundation(stage)
    shared = T/'rooms/areas.bin'
    original = shared.read_bytes()
    interiors(stage,shifts,heights)
    exterior(stage,shifts,delta,survey,project,homes,heights)
    if '--props-only' in sys.argv:
        stage = {ZIP/'westbay.bin':stage[ZIP/'westbay.bin']}
    for path,raw in stage.items():
        if path==shared:
            assert path.read_bytes()==original
        elif path.name!='westbay.bin' or path.parent!=ZIP:
            assert path.read_bytes() in (prior(path),raw), path
    for path,raw in stage.items():
        if not path.exists() or path.read_bytes()!=raw:
            if '--verify' in sys.argv:raise ValueError('out of date: '+str(path))
            path.write_bytes(raw)
    print('staged',list(stage))


if __name__=='__main__':
    main()
