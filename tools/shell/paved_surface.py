"""Measure finished mesh, including trim, across a 2.20m envelope from pad to road."""
from pathlib import Path
import json,struct,zlib
import numpy as np
import shapely as sh

root=Path(__file__).resolve().parents[2]/'game/shell'
meta=json.loads((root/'island.json').read_bytes())

def chunk():
    size,n=struct.unpack('<II',f.read(8))
    return zlib.decompress(f.read(n))
with (root/'island.bin').open('rb') as f:
    for _ in range(3):chunk()
    blocks=[]
    for name,size in meta['groups']:
        pos=chunk()
        if name.startswith(('Lane_','Walk_','Drive','Trim_','Setts','Sill_')):
            blocks.append(np.frombuffer(pos,'<f4').reshape(-1,3,3))
        chunk();chunk()
ts=np.concatenate(blocks).astype(float)
normal=np.cross(ts[:,1]-ts[:,0],ts[:,2]-ts[:,0])
ok=abs(normal[:,1])>1e-8
ts=ts[ok];normal=normal[ok]
ids=sh.STRtree(sh.polygons(ts[:,:,[0,2]]))
def heights(xy):
    sample=xy.reshape(-1,2)
    k,idx=ids.query(sh.points(sample),predicate='intersects')
    p=ts[idx,0];n=normal[idx]
    v=p[:,1]-((sample[k,0]-p[:,0])*n[:,0]+(sample[k,1]-p[:,2])*n[:,2])/n[:,1]
    z=np.full(len(sample),-np.inf)
    np.maximum.at(z,k,v)
    return z.reshape(xy.shape[:-1])
