"""Bake #740 Cape exteriors in world metres, without loading district scenes."""
import argparse
from contextlib import contextmanager
import itertools
import json
import math
from pathlib import Path
import struct
import sys
import zlib

import numpy as np
from scipy.ndimage import map_coordinates

ROOT = Path(__file__).resolve().parents[2]
for name in ('shell','wheat','town'):
    sys.path.insert(0, str(ROOT/'tools'/name))
import mesh

BASE = ROOT/'game/terrain'
TARGET = BASE/'cape'


def read(path):
    return json.loads(path.read_bytes())


def unpack(fp):
    length,n = struct.unpack('<II',fp.read(8))
    data = zlib.decompress(fp.read(n))
    assert len(data) == length
    return np.frombuffer(data,'<f4')


def write(fp,array):
    data = array.astype('<f4',copy=False).tobytes()
    packet = zlib.compress(data,4)
    fp.write(struct.pack('<II',len(data),len(packet)))
    fp.write(packet)


class Topo:
    def __init__(self,D):
        self.doors = []
        self.D = Path(D)
        self.cape = self.D/'城外/房子/南角'
        levels = read(self.D/'城外/格子/C6/房子高度.json')['房子']
        self.levels = {int(row[0]):row[1] for row in levels}
        for key,_,old,new in read(self.cape/'大房子/一楼_抬高.json')['房子']:
            # A later map can already contain the agreed ground floor.
            assert self.levels[key] in (old,new), key
            self.levels[key] = new
        # The connected terrain mesh draws a 1 m grid over the 6 m DEM.
        self.x, self.y = 5*768+3, 14*768+3
        with (BASE/'atlas/full.bin').open('rb') as fp:
            dem = unpack(fp).reshape(2934,4668)
        pages = []
        for row in (14,15):
            with (BASE/f'atlas/5_{row}.bin').open('rb') as fp:
                pages.append(unpack(fp).reshape(769,769))
        change = np.vstack([pages[0][:-1],pages[1]])
        v,u = np.mgrid[self.y:self.y+1537,self.x:self.x+769]
        self.heights = map_coordinates(dem,[(v-3)/6,(u-3)/6],order=1)+change

    def floor(self,key):
        return self.levels[int(key)]

    def ground(self,x,y):
        u,v = np.asarray(x)-self.x,np.asarray(y)-self.y
        i,j = np.floor(u).astype(int),np.floor(v).astype(int)
        assert np.all((i>=0)&(i<768)&(j>=0)&(j<1536)), (x,y)
        a,b,c,d = (self.heights[j+dy,i+dx] for dx,dy in ((0,0),(1,0),(0,1),(1,1)))
        out = a+(b-a)*(u-i)+(c-a)*(v-j)+(a+d-b-c)*np.maximum(u-i+v-j-1.,0.)
        return float(out) if out.ndim==0 else out

    z = ground

    def entrance(self, frame, width, height, kind):
        result = Entrance(frame, width, height, kind)
        self.doors.append(result)
        return result


class Entrance:
    """Record each moving surface in hinge space, separate from the static wall."""

    def __init__(self, f, width, height, kind):
        self.pose = [f.x, f.h, f.y, f.a, width, height, kind]
        self.parts = []

    @contextmanager
    def part(self, pivot, depth, swing):
        from collections import defaultdict
        from facades5 import Local
        saved = mesh.groups
        mesh.groups = defaultdict(list)
        try:
            yield Local(0,0,0,0,'Timber')
            self.parts.append((pivot,depth,swing,mesh.groups))
        finally:
            mesh.groups = saved

    def encode(self, fp):
        leaves = []
        for pivot,depth,swing,geometry in self.parts:
            materials,_ = emit(fp,geometry)
            leaves.append([pivot,depth,swing,materials])
        assert leaves
        return [*self.pose,leaves]


def rows(topo):
    """All 14 sheds have their own surveyed location, including each prototype."""
    for kind,rel in [('home','房子/南角.json'),('large','大房子/大房子.json')]:
        for entry in read(topo.cape/rel):
            for pose in entry.get('同样的还有',[entry['位置']]):
                item = dict(entry)
                key = pose.get('编号',entry['编号'])
                item['编号'] = key
                item['位置'] = dict(pose)
                if pose['一楼地板海拔'] != topo.floor(key):
                    raise ValueError((key, pose['一楼地板海拔'],topo.floor(key)))
                yield kind,item


def anchor(kind,row):
    pose = row['位置']
    x,z = pose['门面正中']
    c,s = pose['往右']
    return [x,pose['一楼地板海拔'],z,0,0,math.atan2(s,c),kind,[x,z]]


def emit(fp,geometry):
    parts = {}
    for name,faces in geometry.items():
        kind = 3 if name=='PorchLight' else 2 if name=='FloatGlass' else 1 if name in ('Glass','Pane5','ArcadeGlass') else 0
        parts.setdefault(kind,[]).append((name,faces))
    streams = []
    low,high = np.full(3,np.inf),np.full(3,-np.inf)
    for kind,groups in sorted(parts.items()):
        chunk = np.asarray(list(itertools.chain.from_iterable(g for _,g in groups)),dtype='<f4')
        if not len(chunk):
            continue
        assert np.isfinite(chunk).all()
        v = chunk[:,:3,[0,2,1]]
        norm = np.cross(v[:,2]-v[:,0],v[:,1]-v[:,0])
        lengths = np.linalg.norm(norm,axis=1)
        keep = lengths>1.e-6
        if not keep.any():
            continue
        n = norm[keep]/lengths[keep,None]
        color = np.ones((len(n),4),'<f4')
        color[:,:3] = chunk[keep,3,:]/255.
        vertices = v[keep]
        low = np.minimum(low,vertices.min(axis=(0,1)))
        high = np.maximum(high,vertices.max(axis=(0,1)))
        streams.append([kind,len(n)])
        write(fp,vertices)
        normals = np.repeat(n,3,axis=0)
        # Keep curved plaster smooth without welding it to caps, frames or reveals.
        start = 0
        for name,faces in groups:
            end = start + len(faces)
            if isinstance(name,tuple) and name[0]=='drum':
                _,cx,cz,slope = name
                first = 3*np.count_nonzero(keep[:start])
                xyz = v[start:end][keep[start:end]].reshape(-1,3)
                radial = xyz[:,[0,2]].astype(float) - [cx,cz]
                radial /= np.linalg.norm(radial,axis=1)[:,None]
                normals[first:first+len(xyz)] = np.column_stack((
                    radial[:,0],np.full(len(xyz),slope),radial[:,1])) / math.hypot(1.,slope)
            start = end
        write(fp,normals)
        write(fp,np.repeat(color,3,axis=0))
    assert streams
    return streams, np.r_[low,high].round(3).tolist()


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('map',type=Path)
    cli.add_argument('--out',type=Path,default=TARGET)
    cli.add_argument('--only',choices=['home','large'])
    cli.add_argument('--survey',action='store_true')
    opt = cli.parse_args()
    topo = Topo(opt.map)
    data = list(rows(topo))
    anchors = {r['编号']:anchor(k,r) for k,r in data}
    assert len(data)==len(anchors)==92
    assert sum(k=='home' for k,r in data)==71
    if opt.survey:
        for key,(x,h,z,*_) in anchors.items():
            print(key,x,z,h,round(h-topo.ground(x,z),3))
        return
    builders = {}
    if opt.only!='large':
        import nanjiao
        builders['home'] = nanjiao.build
    if opt.only!='home':
        import south_large
        builders['large'] = south_large.build
        data = [(k,r) for k,r in data if k=='home']+[('large',r) for r in south_large.rows(topo.cape)]
    folder = opt.out
    folder.mkdir(exist_ok=True,parents=True)
    streams = {}
    doors = {}
    total = 0
    with (folder/'shells.bin.tmp').open('wb') as fp:
        for kind,row in data:
            if kind not in builders:
                continue
            key = row['编号']
            assert anchor(kind,row)==anchors[key] and key not in streams, key
            topo.doors.clear()
            mesh.groups.clear()
            mesh.collision.clear()
            builders[kind](row,topo)
            offset = fp.tell()
            groups,bounds = emit(fp,mesh.groups)
            gates = [entry.encode(fp) for entry in topo.doors]
            if kind == 'home':
                expected = len(row['外观']['门']) + bool(row['外观'].get('玻璃门廊'))
            else:
                expected = sum(bool(d.get('大门')) for level in row['里面'] for d in level['门'])
            assert len(gates)==expected and expected, (key,len(gates),expected)
            doors[key] = gates
            streams[key] = [offset,groups,bounds]
            count = sum(n for _,n in groups) + sum(n for d in gates for leaf in d[7] for _,n in leaf[3])
            total += count
            print(key,kind,count,bounds,flush=True)
    if not opt.only:
        assert set(streams)==set(anchors)
    meta = dict(anchors=anchors,streams=streams,doors=doors,faces=total)
    (folder/'index.json.tmp').write_text(json.dumps(meta,separators=(',',':')),encoding='utf8')
    for name in ['shells.bin','index.json']:
        (folder/(name+'.tmp')).replace(folder/name)
    print('Cape',len(streams),'buildings',total,'faces')


if __name__=='__main__':
    main()
