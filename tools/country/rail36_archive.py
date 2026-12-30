"""Recheck a bridge bake before streaming it. Recover packed level crossings on CPU."""
import hashlib
import json
import struct
import sys
import zlib
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation
from rail36_envelope import GAME


def emit(f, name, verts, frame=np.eye(4)):
    label=name.encode()
    f.write(struct.pack('<I',len(label)))
    f.write(label)
    f.write(struct.pack('<III',len(verts),0,0))
    f.write(np.asarray(frame[:3,:4],'<f4').tobytes())
    f.write(np.asarray(verts, '<f4').tobytes())


def bridges(f, source):
    manifest = json.loads((source/'index.json').read_bytes())
    for j,row in enumerate(manifest['pages']):
        for layer in range(2):
            if row[3+layer] is None:
                continue
            bank, offset, size, packed, n = row[3+layer]
            with open(source/f'train{bank}.bin','rb') as stream:
                stream.seek(offset)
                data=zlib.decompress(stream.read(packed))
            assert len(data)==size==n*84
            verts=np.frombuffer(data,'<f4',n*9).reshape(-1,3)
            if layer and n==1536 and np.linalg.norm(np.array(row[1])[::2]-[23269.3,14297.3])<10:
                patch=(source/'crossing56.bin').read_bytes()
                if hashlib.sha256(data).digest()==patch[:32]:
                    _,count=struct.unpack_from('<II',patch,32)
                    ext=np.frombuffer(zlib.decompress(patch[40:]),'<f4',count*9).reshape(-1,3)
                    verts=np.vstack((verts[:48*3],ext,verts[192*3:]))
            emit(f,f'trainbridges/{row[0]}/{j*2+layer}',verts)


def crossings(f):
    source=GAME/'crossings'
    manifest=json.loads((source/'index.json').read_bytes())
    with open(source/'library.bin','rb') as lib, open(source/'pages.bin','rb') as pages:
        for cell,(pos,n,*_) in manifest['pages'].items():
            pages.seek(pos)
            data=json.loads(pages.read(n))
            for kind, items in data.items():
                if not kind.startswith('cross_'):
                    continue
                offset, count, size = manifest['meshes'][kind]
                lib.seek(offset)
                raw=zlib.decompress(lib.read(count))
                assert len(raw)==size
                verts=np.frombuffer(raw,'<f4',size//39*9).reshape(-1,3)
                for p in items:
                    frame=np.eye(4)
                    a=Rotation.from_rotvec([0.,-p[3],0.])
                    if len(p)>5:
                        v=np.array([-p[5],1.,-p[6]])
                        v/=np.linalg.norm(v)
                        a=Rotation.from_quat(np.r_[np.cross([0.,1.,0.],v),1.+v[1]])*a
                    frame[:3,:3]=a.as_matrix()*p[4]
                    frame[:3,3]=p[:3]
                    emit(f,f'crossings/{cell}/{kind}',verts,frame)


if __name__=='__main__':
    folder=Path(sys.argv[1])
    with (folder/'objects.bin').open('wb') as stream:
        bridges(stream,Path(sys.argv[2]) if len(sys.argv)>2 else GAME/'trainbridges')
        crossings(stream)
