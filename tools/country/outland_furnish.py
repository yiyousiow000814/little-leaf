"""Append missing 散屋 GLB assets without reindexing any other region.

Run python tools/country/outland_furnish.py DESIGN before baking outland placements.
"""
import hashlib
import io
import json
from pathlib import Path
import struct
import sys
import zlib

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"town"))
from furnish_glb import TARGET, glb, save
from cape_furnish import Materials,refs


def build(root, source=None):
    source = source or root/'共用/家具'
    outland = root/'城外/房子'
    needed = set()
    for relative in ['散屋/大房子.json', '三间小车坊/大房子.json']:
        needed.update(refs(json.loads((outland/relative).read_bytes())))
    catalog = json.loads((TARGET/'catalog.json').read_bytes())
    missing = sorted(needed - catalog.keys())
    if not missing:
        print(f"All {len(needed)} 散屋 model references resolved.")
        return
    with (TARGET/'palette.bin').open('rb') as file:
        n, m = struct.unpack('<II',file.read(8))
        materials = Materials(file.read(n*48))
        textures = {}
        for i in range(m):
            size = struct.unpack('<I',file.read(4))[0]
            textures[file.read(size)] = i
        assert len(textures)==m and not file.read()
    bank = max((v[7] if len(v)>7 else 0) for v in catalog.values())+1
    mesh_path = TARGET/f'meshes{bank}.bin'
    archive = io.BytesIO()
    for name in missing:
        path = source/(name+'.glb')
        data, top, sha, drop, faces = glb(path,textures,materials)
        assert sha == hashlib.sha256(path.read_bytes()).hexdigest()
        packed = zlib.compress(data,4)
        assert zlib.decompress(packed) == data
        catalog[name] = [archive.tell(),len(packed),len(data),top,sha,drop,faces,bank]
        archive.write(packed)

    assert archive.tell()<45*1024**2
    palette = io.BytesIO()
    palette.write(struct.pack('<II',len(materials),len(textures)))
    palette.write(b''.join(materials.entries))
    for i, image in enumerate(textures):
        if i>=m:
            with Image.open(io.BytesIO(image)) as tex:
                assert tex.size==(128,128)
                tex.verify()
        palette.write(struct.pack('<I',len(image)))
        palette.write(image)
    assert not mesh_path.exists() or mesh_path.read_bytes()==archive.getvalue()
    mesh_path.write_bytes(archive.getvalue())
    (TARGET/'palette.bin').write_bytes(palette.getvalue())
    save('catalog.json', catalog)
    print('assets / materials / textures added',len(missing),len(materials)-n,len(textures)-m)


if __name__ == '__main__':
    build(Path(sys.argv[1]))
