"""Rebase the connected world on #740 1798528540-ff74. Writes only to a staging folder."""
import argparse
import csv
from collections import defaultdict
from hashlib import sha256
import io
import json
from pathlib import Path
import struct
import subprocess
import tarfile
import zlib

import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates
from scipy.spatial import cKDTree

BEFORE = 'a26903570eac78e4344a853eb62ee45d88adc7c9'
DESIGN = '0f106335ae3e0f0a1d6ce018573d2dc2add4149c'
TERRAIN = Path('game/terrain')
REPORT = Path('docs/design/godot3d/homes/round17/terrain')
ATLAS = TERRAIN/'atlas'
PRIOR = ('rooms/soil','rooms/thresholds','rooms/crossing56','outland/grade',
         'terraces/soil','rooms/sill_grade','places/station_grade','elder/soil')


def git(*args):
    return subprocess.check_output(['git','-c','gc.auto=0',*args])


def data(name):
    return git('show',DESIGN+':docs/design/world/codex/城外/全图/'+name)


def pack(arr):
    raw = arr.tobytes()
    enc = zlib.compress(raw,3)
    return struct.pack('<II',len(raw),len(enc))+enc


def block(file):
    n,k = struct.unpack('<II',file.read(8))
    raw = zlib.decompress(file.read(k))
    assert len(raw)==n
    return np.frombuffer(raw,'<f4').copy()


def records(layer):
    f = io.BytesIO(layer)
    while key:=f.read(16):
        n, = struct.unpack('<I',f.read(4))
        a = np.frombuffer(layer,'<u4,<f4',count=n,offset=f.tell())
        f.seek(n*8,1)
        yield key.rstrip(b'\0').decode(),a


def sample(grid, xy):
    return map_coordinates(grid.astype(float,copy=False), ((xy[:,1]-3)/6,(xy[:,0]-3)/6),
                           order=1,mode='nearest')


def line(points):
    xyz = np.asarray(points)
    s = np.r_[0.,np.cumsum(np.linalg.norm(np.diff(xyz[:,:2],axis=0),axis=1))]
    t = np.linspace(0,s[-1],int(np.ceil(s[-1]))+1)
    return np.column_stack([np.interp(t,s,v) for v in xyz.T]),t


def references():
    points = defaultdict(list)
    for road in json.loads(data('道路高度.json'))['道路']:
        pts,d = line(road['线形'])
        points['roads'].append(pts)
    for rail in json.loads(data('铁路高度.json'))['铁路分段']:
        pts,d = line(rail['线形'])
        points['rails'].append(pts)
    road = json.loads(data('高速.json'))
    pts,d = line(road['中线'])
    h = road['每100米的路面高度']
    points['highway'].append(np.column_stack([pts,np.interp(d,np.arange(len(h))*100,h)]))
    lakes = json.loads(data('河湖水面高度.json'))
    for river in lakes['河']:
        points['rivers'].append(line(river['线形'])[0])
    points['lakes'].append(np.array([[p['x'],p['y'],p['水面']] for p in lakes['湖']]))
    for source,indices in [('rooms/coordinates',(4,5,6)),('villages/sites',(4,5,6)),
                           ('outland/rooms',(2,3,4)),('doorway/entrances',(5,7,6)),
                           ('outland/entries',(3,5,4)),('tree_soil16/clearance',(1,2,3))]:
        text = git('show',BEFORE+':docs/design/godot3d/homes/'+source+'.csv').decode('utf-8-sig')
        rows = list(csv.reader(io.StringIO(text)))[1:]
        points[source].append(np.array([[float(row[i]) for i in indices] for row in rows]))
    return {k:np.vstack(v) for k,v in points.items()}


def table(folder, name, header, rows):
    with (folder/(name+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow(header.split())
        w.writerows(rows)



def check_regions(out, new, water):
    # Region PNGs in #740 are crops, not subsequent additive corrections.
    import re
    base = 'docs/design/world/codex/'
    found = git('-c','core.quotepath=false','ls-tree','-r','--name-only',DESIGN,base).decode().splitlines()
    paths = [p for p in found if p.startswith(base) and p.endswith(('/地图/高度图_贝壳岛_16位.png','/地图/高度图_16位.png','/地图/水面高度图_16位.png','/地图/先看这里.md'))]
    chunks = git('archive','--format=tar',DESIGN,*paths)
    with tarfile.open(fileobj=io.BytesIO(chunks)) as tree:
        regions = {p.name.replace('高度图_贝壳岛','高度图'):tree.extractfile(p).read() for p in tree if p.isfile()}
    rows = []
    for name in sorted(p[:-len('高度图_16位.png')] for p in regions if p.endswith('/地图/高度图_16位.png')):
        info = regions[name+'先看这里.md'].decode()
        m = re.search(r'左上角是 x = (\d+)，y = (\d+)',info)
        assert m, name
        x,y = map(int,m.groups())
        assert x%6==0 and y%6==0
        px,py = x//6,y//6
        terrain = np.asarray(Image.open(io.BytesIO(regions[name+'高度图_16位.png'])))
        h,w = terrain.shape
        wet = regions.get(name+'水面高度图_16位.png')
        local_water = np.asarray(Image.open(io.BytesIO(wet))) if wet else np.zeros_like(terrain)
        a = np.count_nonzero(terrain!=np.rint((new[py:py+h,px:px+w]+200)*50))
        b = np.count_nonzero(local_water!=np.rint((water[py:py+h,px:px+w]+200)*50))
        if wet is None:b = None
        rows.append([name[len(base):].split('/')[0],x,y,w,h,w*h,a,b,int(wet is not None)])
    table(out,'crops','region west north columns rows cells height_mismatch water_mismatch water_png',rows)
    print('crops',len(rows),sum(r[5] for r in rows),sum(r[5] for r in rows if r[8]))
    assert len(rows)==57 and not any(r[6] or r[7] for r in rows)


def run(dest):
    assert Path('game/terrain/world.gd').is_file()
    assert not dest.resolve().is_relative_to(Path.cwd())
    if dest.exists() and any(dest.iterdir()):
        raise ValueError('Use a fresh staging directory')
    out = dest/REPORT
    out.mkdir(parents=True,exist_ok=True)
    layers = [TERRAIN/(x+'.bin') for x in PRIOR]
    snapshot = git('archive','--format=tar',BEFORE,ATLAS.as_posix(),*[p.as_posix() for p in layers])
    with tarfile.open(fileobj=io.BytesIO(snapshot)) as archive:
        blobs = {Path(m.name):archive.extractfile(m).read() for m in archive if m.isfile()}
    del snapshot
    def save(name,raw):
        if raw!=blobs.get(name):
            (dest/name).parent.mkdir(parents=True,exist_ok=True)
            (dest/name).write_bytes(raw)
    prev = json.loads(blobs[ATLAS/'manifest.json'])
    src = {nm:data(nm) for nm in prev['inputs']}
    digests = {nm:sha256(raw).hexdigest() for nm,raw in src.items()}
    assert {nm for nm,h in digests.items() if prev['inputs'][nm]!=h}=={'高度图_16位.png','地面颜色图.jpg'}
    new = np.asarray(Image.open(io.BytesIO(src['高度图_16位.png'])),np.float32)/50-200
    tint = np.asarray(Image.open(io.BytesIO(src['地面颜色图.jpg'])))
    assert tint.shape == (*new.shape,3) and new.shape == (2934,4668)
    f = io.BytesIO(blobs[ATLAS/'full.bin'])
    old = block(f).reshape(new.shape)
    oldraw = git('show',prev['version']+':docs/design/world/codex/城外/全图/高度图_16位.png')
    assert np.array_equal(old,np.asarray(Image.open(io.BytesIO(oldraw)),np.float32)/50-200)
    water = block(f).reshape(new.shape)
    assert np.array_equal(water,np.asarray(Image.open(io.BytesIO(src['水面高度图_16位.png'])),np.float32)/50-200)
    check_regions(out,new,water)
    packets = []
    f.seek(0)
    for n in range(7):
        start = f.tell()
        size,length = struct.unpack('<II',f.read(8))
        f.seek(length,1)
        packets.append(f.getvalue()[start:f.tell()])
    assert f.read()==b''
    packets[0] = pack(new)
    packets[5] = pack(tint)
    save(ATLAS/'full.bin',b''.join(packets))
    print('source',digests,flush=True)
    # 6 m bilinear basis has compact support up to 5 m each side on the 1 m mesh.
    z,x = np.where(old!=new)
    centres = np.column_stack([x,z])*6+3
    code = centres[:,1]*30000+centres[:,0]
    pad = np.arange(-5,6)
    active = np.unique(code[:,None]+(pad[:,None]*30000+pad).ravel())
    xy = np.column_stack([active%30000,active//30000])
    p0,p1 = sample(old,xy),sample(new,xy)
    delta = p1-p0
    refs = references()
    print('samples',len(xy),{k:len(v) for k,v in refs.items()},flush=True)
    names = set(prev['pages'])
    patch = defaultdict(list)
    layers = {p:bytearray(blobs[p]) for p in layers}
    for path,buf in layers.items():
        for name,rows in records(buf):
            patch[name].append(rows)
    # Duplicated page edges use the same indices in the global compact support.
    lookup = {}
    prior = np.zeros(len(xy),dtype=float)
    fixed = np.zeros(len(xy),bool)
    page_keys = np.unique(((xy-3)//768)@[1,100])
    for key in page_keys:
        i,j = key%100,key//100
        for u,v in [(i,j),(i-1,j),(i,j-1),(i-1,j-1)]:
            name = f'{u}_{v}.bin'
            if name in lookup:continue
            x0,y0 = 3+u*768,3+v*768
            lo,hi = active.searchsorted([y0*30000,(y0+769)*30000])
            ids = np.flatnonzero((xy[lo:hi,0]>=x0)&(xy[lo:hi,0]<=x0+768))+lo
            if not len(ids):continue
            local = (xy[ids,1]-y0)*769+xy[ids,0]-x0
            lookup[name] = (ids,local)
            if name in names:
                lift = block(io.BytesIO(blobs[ATLAS/name]))
                for rows in patch[name]:
                    lift[rows['f0']] = rows['f1']
                    fixed[ids[np.isin(local,rows['f0'])]] = True
                prior[ids] = lift[local]
    # Protect absolute hand-graded roads, survey cuts, retaining walls, thresholds
    # and floors. Use new terrain freely beyond the graded shoulders.
    keep = fixed | (prior!=0)
    for kind,pts in refs.items():
        r = {'roads':4.5,'highway':14.,'rails':3.6,'rivers':2.,'lakes':2.}.get(kind,9.)
        keep |= cKDTree(pts[:,:2]).query(xy,distance_upper_bound=r)[0]<r
    keep |= sample((water>0).astype(float),xy)>0
    nearest = cKDTree(xy[keep]).query(xy)[0]
    d = np.maximum(nearest-1.5,0.)
    alpha = np.clip(d/10,0.,1.)
    # Bound vertical shifts monotonically even when a bridge crosses a deep valley.
    move = np.sign(delta)*np.minimum(abs(delta),.16*d)*alpha*alpha*(3-2*alpha)
    # Limit the magnitude change to 16 cm/m on each side of zero.
    near = active[:,None]+np.array([1,-1,30000,-30000])
    ids = active.searchsorted(near).clip(0,len(active)-1)
    ids[(active[ids]!=near)|(move[ids]*move[:,None]<=0)] = len(active)
    limit = np.r_[abs(move),0.]
    for _ in range(int(limit.max()/.16)+2):
        reduced = np.minimum(limit[:-1],.16+limit[ids].min(axis=1))
        if np.array_equal(limit[:-1],reduced):break
        limit[:-1] = reduced
    move = np.sign(move)*limit[:-1]
    correction = (move-delta)
    print('effective',sum(keep),sum(fixed),sum(abs(move)>.001),max(abs(move)),flush=True)
    page_stats = []
    for name,(ids,local) in lookup.items():
        if name in names:
            f = io.BytesIO(blobs[ATLAS/name])
            lift = block(f)
            tail = f.read()
        else:
            lift = np.zeros(769**2,'<f4')
            tail = pack(np.zeros(769**2*4,np.uint8))+pack(np.zeros(769**2,np.uint8))
        y = correction[ids]
        if np.any(y):
            lift[local] = lift[local].astype(float)+y
            save(ATLAS/name,pack(lift)+tail)
            names.add(name)
            for rows in patch[name]:
                pos = local.searchsorted(rows['f0'])
                hit = local[np.minimum(pos,len(local)-1)]==rows['f0']
                rows['f1'][hit] += y[pos[hit]]
        page_stats.append([name,len(ids),sum(keep[ids]),sum(fixed[ids]),sum(abs(move[ids])>.001),
                           round(max(abs(delta[ids])),5),round(max(abs(move[ids])),5)])
    for path,buf in layers.items():
        save(path,buf)
    updated = dict(version=DESIGN,inputs=digests,pages=prev['pages']+sorted(names-set(prev['pages'])))
    save(ATLAS/'manifest.json',(json.dumps(updated,ensure_ascii=False,indent=1)+'\n').encode())
    table(out,'pages','tile affected_1m fixed_1m overlay_1m moved_gt_1mm max_base_delta_m max_actual_delta_m',sorted(page_stats))

    # Verify from emitted bytes, including both copies of all shared vertices.
    def read(path):
        p = dest/path
        return p.read_bytes() if p.exists() else blobs[path]
    f = io.BytesIO(read(ATLAS/'full.bin'))
    assert np.array_equal(new,block(f).reshape(new.shape))
    assert np.array_equal(water,block(f).reshape(new.shape))
    mods = defaultdict(list)
    for path in layers:
        for name,rows in records(read(path)):
            mods[name].append(rows)
    cuts = {}
    edges = {}
    for j in range(23):
        for i in range(37):
            name = f'{i}_{j}.bin'
            if name in names:
                lift = block(io.BytesIO(read(ATLAS/name)))
                for rows in mods[name]:
                    lift[rows['f0']] = rows['f1']
                if name in lookup:
                    ids,local = lookup[name]
                    cuts[name] = lift[local]-prior[ids]
                    assert np.max(abs(cuts[name]-correction[ids]))<.0001
                lift = lift.reshape(769,769)
            else:
                assert name not in mods
                lift = np.zeros((769,769),dtype=np.float32)
            edges[i,j] = [v.copy() for v in (lift[0],lift[-1],lift[:,0],lift[:,-1])]
    seams = []
    for (i,j),e in edges.items():
        for k,neighbor in [(1,(i,j+1)),(3,(i+1,j))]:
            if neighbor in edges:
                diff = abs(e[k]-edges[neighbor][k-1])
                seams.append([f'{i}_{j}',f'{neighbor[0]}_{neighbor[1]}',len(diff),
                              round(float(diff.max()),7),int(np.argmax(diff))])
    table(out,'seams','page neighbor samples max_gap_m edge_index',seams)
    print('seams',len(seams),max(seams,key=lambda r:r[3]),flush=True)
    actual = delta.copy()
    for n,ca in cuts.items():
        ids = lookup[n][0]
        actual[ids] = delta[ids]+ca
    assert np.max(abs(actual-move))<.0001
    def change(points):
        a,b = points[:,:2].T
        u,v = np.floor(a),np.floor(b)
        change = np.zeros(len(points))
        for ex,wx in ((0,1-a+u),(1,a-u)):
            for ey,wy in ((0,1-b+v),(1,b-v)):
                code = ((v+ey)*30000+u+ex).astype(int)
                pos = active.searchsorted(code).clip(0,len(active)-1)
                change += np.where(active[pos]==code,actual[pos]*wx*wy,0.)
        return change
    checks = []
    for kind,pts in refs.items():
        step = abs(change(pts))
        base_diff = abs(sample(new,pts)-sample(old,pts))
        k = int(np.argmax(step))
        checks.append([kind,len(pts),int(sum(base_diff>.001)),round(float(base_diff.max()),6),
                       round(float(step.max()),7),int(sum(step>.001)),*np.round(pts[k],3)])
    table(out,'clearance','profile samples affected_gt_1mm max_base_drift_m max_gap_change_m changed_gt_1mm x y ref_m',checks)
    print('checks',checks,flush=True)
    # Examine both sides of each authored town boundary and centreline-affected cells.
    borders = []
    for path in [*sorted(Path('game/town').glob('*/earth.json')),*sorted(Path('game/wheat').rglob('village.json')),Path('game/shell/island.json')]:
        m = json.loads(path.read_bytes())
        a,b = map(int,m['origin'])
        w,h = map(int,m['size'])
        for side,ox,oy,dx,dy,n in [('north',a,b,1,0,w),('south',a,b+h,1,0,w),
                                    ('west',a,b,0,1,h),('east',a+w,b,0,1,h)]:
            pts = np.column_stack([ox+dx*np.arange(n+1),oy+dy*np.arange(n+1)])
            shifts = np.array([change(pts+t*np.array([dy,dx])) for t in (-1,0,1)])
            rate = abs(np.diff(shifts,axis=0)).max(axis=0)
            borders.append([path.parent.name,side,len(pts),int(sum(abs(shifts[1])>.001)),
                            round(float(rate.max()),6),*pts[rate.argmax()]])
    table(out,'borders','place edge samples moved_gt_1mm max_change_of_slope x y',borders)
    print('borders',len(borders),max(borders,key=lambda r:r[4]),flush=True)
    diff = []
    loc = active.searchsorted(code)
    for k,idx in enumerate(loc):
        diff.append([*centres[k],round(float(p0[idx]),3),round(float(p1[idx]),3),
                     round(float(p0[idx]+prior[idx]),4),round(float(p0[idx]+prior[idx]+actual[idx]),4),
                     'overlay' if fixed[idx] else 'graded' if keep[idx] else 'blend' if abs(correction[idx])>1e-6 else 'new'])
    table(out,'changes','x y old_base_m new_base_m old_near_m new_near_m source',diff)
    print('changed centers',len(diff),sum(abs(r[4]-r[5])>.001 for r in diff))
    rise = max(float(abs(change(xy+np.array(d))-actual).max())
               for d in ((0,1),(1,0),(0,-1),(-1,0)))
    print('max slope impact',rise)
    assert rise <= .32001 and max(abs(actual[fixed]))<.0001
    assert len(borders)==228 and len(seams)==1642 and len(page_stats)==193
    print('max active drift',max(abs(actual[fixed])))
    assert max(r[3] for r in seams)<.02001 and max(r[4] for r in checks)<.001

if __name__=='__main__':
    p = argparse.ArgumentParser()
    p.add_argument('stage',type=Path)
    run(p.parse_args().stage)
