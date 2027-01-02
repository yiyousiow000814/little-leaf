"""Repack #740's indoor glTF assets without changing their meter scale or PBR colors."""
from pathlib import Path
import hashlib
import json
import struct
import sys
import zlib

import numpy as np

TARGET = Path(__file__).resolve().parents[2] / 'game' / 'town' / 'furnish'
PLACES = dict(zip('旧城区 海边小镇 枫林城 长桥镇 云端城市'.split(),
                  'oldcity coast maple viaduct cloud'.split()))


def save(file, data):
    (TARGET / file).write_text(json.dumps(data, separators=(',', ':'), ensure_ascii=False), encoding='utf8')


def glb(file, textures, materials):
    raw = file.read_bytes()
    magic, version, size, length, typ = struct.unpack_from('<4sIII4s', raw)
    assert magic == b'glTF' and version == 2 and size == len(raw) and typ == b'JSON'
    obj = json.loads(raw[20:20 + length])
    buff = memoryview(raw)[28 + length:]

    def view(index):
        b = obj['bufferViews'][index]
        start = b.get('byteOffset', 0)
        return buff[start:start + b['byteLength']]

    def attr(index, n):
        a = obj['accessors'][index]
        dtype = {5126: '<f4', 5123: '<u2'}[a['componentType']]
        b = obj['bufferViews'][a['bufferView']]
        assert b.get('byteStride', np.dtype(dtype).itemsize*n) == np.dtype(dtype).itemsize*n
        return np.frombuffer(view(a['bufferView']), dtype, a['count']*n, a.get('byteOffset', 0)).reshape(-1, n)

    layers = []
    for im in obj.get('images', []):
        if 'uri' in im:
            path = (file.parent / im['uri']).resolve()
            assert path.parent == file.parent.resolve() / 'tex'
            img = path.read_bytes()
            assert img.startswith((b'\xff\xd8', b'\x89PNG'))
        else:
            img = bytes(view(im['bufferView']))
            assert im['mimeType'] == 'image/png' and min(struct.unpack_from('>2I', img, 16)) > 0 # isolated proof only; production groups separately
        layers.append(textures.setdefault(img, len(textures)))
    pbr = []
    for m in obj['materials']:
        p = m['pbrMetallicRoughness']
        q = p.get('baseColorTexture', {})
        scale = q.get('extensions', {}).get('KHR_texture_transform', {}).get('scale', (1, 1))
        layer = layers[obj['textures'][q['index']]['source']] if q else -1
        c = p.get('baseColorFactor', [1, 1, 1, 1])
        glow = m.get('extensions', {}).get('KHR_materials_emissive_strength', {}).get('emissiveStrength', 1)
        ef = m.get('emissiveFactor', (0, 0, 0))
        # Narrow proof: exact four wall/floor keys and their author far models only.
        b65_key = file.stem.removesuffix('_远')
        b65_wall = b65_key in ('墙·铁壁灯@雪','墙·铁皮油灯@笠','墙·纸罩壁灯@雾','灯台@雪')
        flagged = b65_wall and m.get('name') == '灯罩_发光'
        if flagged:
            assert q and m.get('emissiveTexture') == q and tuple(ef)==(.8,.8,.8)
        entry = (*c, layer, p.get('metallicFactor', 1), p.get('roughnessFactor', 1), int(flagged), *ef, glow)
        key = materials.setdefault(entry, len(materials))
        pbr.append((m.get('alphaMode') == 'BLEND', key, scale))

    # Two surfaces per object at most. GLB nodes have local column-major transforms.
    groups = [[], []]
    counts = [0, 0]

    def walk(i, matrix):
        node = obj['nodes'][i]
        assert not {'scale', 'rotation', 'translation'}.intersection(node)
        if 'matrix' in node:
            matrix = matrix @ np.array(node['matrix']).reshape(4, 4).T
        if 'mesh' in node:
            rot = matrix[:3, :3]
            for prim in obj['meshes'][node['mesh']]['primitives']:
                assert prim.get('mode', 4) == 4
                attrs = prim['attributes']
                blend, key, scale = pbr[prim['material']]
                pos = attr(attrs['POSITION'], 3) @ rot.T + matrix[:3, 3]
                normal = attr(attrs['NORMAL'], 3) @ np.linalg.inv(rot)
                normal /= np.maximum(np.linalg.norm(normal, axis=1, keepdims=True), 1e-8)
                uv = (attr(attrs['TEXCOORD_0'], 2) * scale if 'TEXCOORD_0' in attrs
                      else np.zeros((len(pos), 2)))
                src = attr(prim['indices'], 1) if 'indices' in prim else np.arange(len(pos))
                if len(src) % 3:
                    # Seven empty ten-point groups in 铁路模型和挂钟的桌子.
                    assert len(src) == 10 and not np.ptp(pos, axis=0).any()
                    continue
                indices = src.reshape(-1, 3).astype('<i4')
                if np.linalg.det(rot) > 0:
                    indices = indices[:, ::-1]  # Godot front face is clockwise.
                groups[blend].append((pos, normal, uv, np.full(len(pos), key), indices + counts[blend]))
                counts[blend] += len(pos)
        for child in node.get('children', []):
            walk(child, matrix)

    for idx in obj['scenes'][obj.get('scene', 0)]['nodes']:
        walk(idx, np.identity(4))
    # Certain floor-standing source meshes have a gap beneath the sole.
    # Calibrate just the local pivot. Wall panels and hanging fixtures keep their height.
    sole = min(float(part[0][:, 1].min()) for group in groups for part in group)
    drop = sole if .01 < sole <= .10 and not file.stem.startswith(('工具墙', '黑板', '停着的缆车')) else 0.
    # Do not rebase the named author wall fixtures; their source local bulb
    # offsets and the authored wall placement use the model's real origin.
    if file.stem.removesuffix('_远') in ('墙·铁壁灯@雪','墙·铁皮油灯@笠','墙·纸罩壁灯@雾') and any(m.get('name')=='灯罩_发光' for m in obj['materials']):
        drop = 0.
    chunks = []
    ymax = -1.
    faces = set()
    for layer, group in enumerate(groups):
        if not group:
            continue
        pos, normal, uv, mat, tri = [np.concatenate(x) for x in zip(*group)]
        assert tri.max() < len(pos) and tri.min() >= 0 and np.isfinite(pos).all()
        faces.update(np.unique(mat).tolist())
        pos[:, 1] -= drop
        ymax = max(ymax, float(np.max(pos[:, 1])))
        chunks.extend([struct.pack('<3I', layer, len(pos), tri.size),
                       pos.astype('<f4').tobytes(), normal.astype('<f4').tobytes(),
                       uv.astype('<f4').tobytes(), np.column_stack((mat, mat * 0)).astype('<f4').tobytes(),
                       tri.astype('<i4').tobytes()])
    data = b''.join(chunks)
    return data, round(ymax, 4), hashlib.sha256(raw).hexdigest(), round(drop, 5), sorted(faces)


def split_library(target, models):
    # Split only between complete compressed models for direct random access.
    path = target / 'meshes.bin'
    bank = 0
    start = 0
    with path.open('r+b') as source:
        for model in models.values():
            offset, size = model[:2]
            if offset + size - start > 80 * 1024**2:
                bank += 1
                start = offset
                if bank == 1:
                    first = start
                (target / f'meshes{bank}.bin').write_bytes(b'')
            if bank:
                source.seek(offset)
                with (target / f'meshes{bank}.bin').open('ab') as dest:
                    dest.write(source.read(size))
                model[0] -= start
                model.append(bank)
        if bank:
            source.truncate(first)


def build(root):
    TARGET.mkdir(exist_ok=True)
    textures, materials, models = {}, {}, {}
    with (TARGET / 'meshes.bin').open('wb') as out:
        for file in sorted((root / '共用/家具').glob('*.glb')):
            data, top, sha, drop, faces = glb(file, textures, materials)
            packed = zlib.compress(data, 4)
            models[file.stem] = [out.tell(), len(packed), len(data), top, sha, drop, faces]
            out.write(packed)
    with (TARGET / 'palette.bin').open('wb') as out:
        out.write(struct.pack('<II', len(materials), len(textures)))
        out.write(np.array(list(materials), dtype='<f4').tobytes())
        for png in textures:
            out.write(struct.pack('<I', len(png)))
            out.write(png)
    split_library(TARGET, models)
    save('catalog.json', models)
    print('models / materials / textures', len(models), len(materials), len(textures))


if __name__ == '__main__':
    build(Path(sys.argv[1]))
