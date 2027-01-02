"""Append missing 南角 GLB assets without reindexing any other region.

Run python tools/country/cape_furnish.py DESIGN before baking cape placements.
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


def refs(obj):
    if isinstance(obj, dict):
        if '型号' in obj:
            yield obj['型号']
        for child in obj.values():
            yield from refs(child)
    if isinstance(obj, list):
        for child in obj:
            yield from refs(child)


class Materials:
    def __init__(self, data):
        self.entries = [row[0] for row in struct.iter_unpack('<48s', data)]
        self.ids = {value: i for i, value in enumerate(self.entries)}

    def __len__(self):
        return len(self.entries)

    def setdefault(self, entry, index):
        key = struct.pack('<12f', *entry)
        if key not in self.ids:
            self.entries.append(key)
            self.ids[key] = index
        return self.ids[key]


def build(root, source=None):
    source = source or root/'共用/家具'
    cape = root/'城外/房子/南角'
    needed = set()
    for relative in ['房子/南角.json', '大房子/大房子.json']:
        needed.update(refs(json.loads((cape/relative).read_bytes())))
    catalog = json.loads((TARGET/'catalog.json').read_bytes())
    missing = sorted(needed - catalog.keys())
    if not missing:
        print(f"All {len(needed)} 南角 model references resolved.")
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
        print(name, len(packed), top, drop)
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
