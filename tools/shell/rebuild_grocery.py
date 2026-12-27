"""Rebuild only the grocery. Retain the two approved neighbouring meshes verbatim."""
from io import BytesIO
import json, struct, zlib, random
from math import atan2
from pathlib import Path
import numpy as np
from grocery import grocery
from shop_parts import dest, Frame, meta, write_geometry
from mesh import emit

def read(file):
    size, n = struct.unpack('<II', file.read(8))
    blob = zlib.decompress(file.read(n))
    assert len(blob) == size
    return blob

def rebuild():
    name = 'Shop12108'
    plan = json.loads(Path(__file__).with_name('plans').joinpath('grocery.json').read_bytes())['地图位置']
    random.seed(12108)
    g = Frame(*plan['门面正中'],plan['一楼地面海拔'],atan2(*plan['往右一米'][::-1]),name+'_body')
    grocery(g)
    part = BytesIO()
    write_geometry(part,meta)
    part.seek(0)
    old = json.loads((dest/'shops.json').read_bytes())
    x,z,_ = old['sites'][name][0]
    def local(u,v):
        return (u-x)**2+(v-z)**2 < 16**2
    assert all(not local(*site[0][:2]) for key,site in old['sites'].items() if key!=name)
    old['sites'][name] = [g.at(0,0),g.a]
    old['parts'].update(meta['parts'])
    old['lights'] = meta['lights']+[r for r in old['lights'] if not local(*r[0][:2])]
    out = BytesIO()
    with (dest/'shops.bin').open('rb') as f:
        triangles = np.frombuffer(read(f),'<f4').reshape(-1,3,3)
        inside = local(triangles[:,:,0],triangles[:,:,2])
        assert not (inside.any(1) ^ inside.all(1)).any()
        emit(out,read(part)+triangles[~inside.any(1)].tobytes())
        out.write(part.read())
        for key,count in old['groups']:
            start = f.tell()
            for _ in range(3):
                size,n = struct.unpack('<II',f.read(8))
                f.seek(n,1)
            if not key.startswith(name+'_'):
                length = f.tell()-start
                f.seek(start)
                out.write(f.read(length))
        assert not f.read()
    old['groups'] = meta['groups']+[r for r in old['groups'] if not r[0].startswith(name+'_')]
    (dest/'shops.bin').write_bytes(out.getvalue())
    (dest/'shops.json').write_bytes(json.dumps(old,indent=1).encode())

if __name__=='__main__':
    rebuild()
