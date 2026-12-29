"""Bake the 17449 weaver's 40 stacks. Run python tools/country/decor_cloth.py."""
import json
from pathlib import Path
import struct
import zlib

import numpy as np
from decor_bolts import folded_rows
from decor_station import xyz, normals, paint, triangles

# The six fabrics are kept in the room plan's order. Open the gaps between
# stacks instead of leaving neighbouring colours on the same plane.
SHELF = (
    (.110, 0., (-.590, -.300, .246, .533), "f1e9d8 498978 e3b752 d37669"),
    (.526, 0., (-.590, -.302, -.014, .274, .562), "468578 e9e5d6 c75a51 eac364 e2ad43"),
    (.942, 0., (-.590, -.301, -.012, .277, .566), "e6b64c ebe2cd ebc45f efe7da e8decb"),
    (1.358,0., (-.590, -.300, -.010, .280, .570), "f4ecda 458778 e3b752 cb6659 728cc2"),
    (1.774,0., (-.590, -.304, -.018, .268, .554), "e4b954 c45854 eac468 458375 cd6158"),
)
TABLE = (
    (.800, .176, (-.590, -.301, -.012, .277, .566), "458375 ece4d4 eac268 dfab49 f2e8d6"),
    (.800,-.176, (-.550, -.264, .022, .308, .594), "c55951 cd6a5f d78273 ce6859 eee5d7"),
    (.310, .000, (-.520, -.234, .052, .338), "ebe2d3 4f8677 448a78 d57967"),
)


def build():
    manifest, payload = {}, bytearray()
    for key,rows in [('loomShelf',SHELF), ('loomTable',TABLE)]:
        xyz.clear()
        normals.clear()
        paint.clear()
        triangles.clear()
        folded_rows(rows)
        assert np.isfinite(xyz).all() and np.isfinite(normals).all()
        assert len(xyz)==len(normals)==len(paint) and np.max(triangles)<len(xyz)
        assert np.abs(np.asarray(xyz)[:,0]).max()<.76
        raw=(np.asarray(xyz,'<f').tobytes()+np.asarray(normals,'<f').tobytes()+
             (np.asarray(paint,'<f')/255).tobytes()+np.asarray(triangles,'<i').tobytes())
        packed=zlib.compress(raw,6)
        manifest[key]=[len(payload),len(packed),len(raw),len(xyz)]
        payload.extend(packed)
    head=json.dumps(manifest).encode()
    target=Path(__file__).resolve().parents[2]/'game/terrain/rooms/decor/cloth.bin'
    tmp=target.with_suffix('.bin.tmp')
    tmp.write_bytes(struct.pack('<I',len(head))+head+payload)
    tmp.replace(target)
    print(manifest)


if __name__=='__main__':
    build()
