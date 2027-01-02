"""Repack PR 740 tree homes with their original indoor glTF assets and local placements."""
import json
import math
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import zlib

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools/town'))
from furnish_glb import glb

SOURCE = 'e3ac664e:docs/design/world/codex/'
OUT = ROOT / 'game/terrain/elder'


def read(pipe, name):
    pipe.stdin.write((SOURCE + name + '\n').encode())
    pipe.stdin.flush()
    header = pipe.stdout.readline().split()
    assert header[1] == b'blob', name
    raw = pipe.stdout.read(int(header[2]))
    assert pipe.stdout.read(1) == b'\n'
    return raw


def pack(pipe, names, temp):
    textures, materials, catalog, report = {}, {}, {}, {}
    (temp / 'tex').mkdir()
    with (OUT / 'furnish.bin').open('wb') as bank:
        for name in sorted(names):
            assert Path(name).name == name
            file = temp / (name + '.glb')
            raw = read(pipe, '共用/家具/' + file.name)
            file.write_bytes(raw)
            obj = json.loads(raw[20:20 + struct.unpack_from('<I', raw, 12)[0]])
            for image in obj.get('images', []):
                if 'uri' not in image:
                    continue
                path = (temp / image['uri']).resolve()
                assert path.parent == temp.resolve() / 'tex'
                if not path.exists():
                    path.write_bytes(read(pipe, '共用/家具/' + image['uri']))
            data, top, sha, drop, colors = glb(file, textures, materials)
            chunk = zlib.compress(data, 6)
            catalog[name] = [bank.tell(), len(chunk), len(data), top, sha, drop]
            bank.write(chunk)
            vertices, cursor, faces = [], 0, 0
            while cursor < len(data):
                layer, count, count_i = struct.unpack_from('<3I', data, cursor)
                assert layer in (0, 1) and count_i % 3 == 0
                vertices.append(np.frombuffer(data, '<f4', 3 * count, cursor+12).reshape(-1, 3))
                cursor += 12 + 40 * count + 4 * count_i
                faces += count_i // 3
            points = np.concatenate(vertices)
            assert cursor == len(data) and faces and np.isfinite(points).all()
            report[name] = [faces, points.min(0).round(3).tolist(), points.max(0).round(3).tolist()]
    with (OUT / 'furnish_palette.bin').open('wb') as file:
        file.write(struct.pack('<II', len(materials), len(textures)))
        for m in materials:
            file.write(struct.pack('<12f', *m))
        for blob in textures:
            file.write(struct.pack('<I', len(blob)))
            file.write(blob)
    print('models, textures, materials:', len(names), len(textures), len(materials))
    return catalog, report


def plan(home, catalog):
    site = home['位置']
    x, z = site['门面正中']
    ex, ez = site['往屋里']
    assert math.dist((ez, -ex), site['往右']) < .001
    things, links, mats, outline = [], [], [], []
    for storey in home['里面']:
        base = storey['底']
        outline.extend(storey['里面的边'])
        for room in storey['房间']:
            lift = .004 if room['名'] in ('洗澡间', '厕所') else 0.
            for wall, kind in enumerate(('家具', '墙上')):
                for item in room[kind]:
                    key = item['型号']
                    u, v = item['中' if wall else '心']
                    y = base + (item['底'] + catalog[key][5] if wall else lift)
                    sx, sz = item.get('放大', (1, 1))
                    things.append([key, u, round(y, 5), v, round(90-item['朝'], 4), sx, sz, wall])
                    if '接上去' in item:
                        link = item['接上去']
                        vine = isinstance(link['中'][0], list)
                        for a, b in link['中'] if vine else [link['中']]:
                            links.append([a, b, base+link['从'], base+link['到'], link['半径'], vine])
            for mat in room['地毯']:
                a, b = mat['心']
                mats.append([a, base+lift, b, 90-mat['朝'], mat['宽'], mat['深'],
                             home['叶子颜色']['五种'][mat['色']], mat['形'] == '圆'])
    u, v = np.min(outline, 0)
    w, d = np.max(outline, 0)
    height = max(row['底'] + row['层高'] for row in home['里面'])
    return dict(origin=[x, site['一楼地板海拔'], z], yaw=math.atan2(ex, ez),
                box=[u, v, w-u, d-v, height], items=things, links=links, rugs=mats)


def main():
    with subprocess.Popen(['git', 'cat-file', '--batch'], cwd=ROOT, stdin=subprocess.PIPE,
                          stdout=subprocess.PIPE) as pipe, tempfile.TemporaryDirectory() as temp:
        homes = [h for group in ('住家', '店', '公共屋子') for h in json.loads(read(
            pipe, f'精灵森林/古树/屋子/房子/{group}.json'))]
        rooms = [r for h in homes for level in h['里面'] for r in level['房间']]
        items = [i for r in rooms for kind in ('家具', '墙上') for i in r[kind]]
        catalog, report = pack(pipe, {i['型号'] for i in items}, Path(temp))
        plans = {str(h['编号']): plan(h, catalog) for h in homes}
    assert len(plans) == len(homes) == 176 and len(items) == 4440 and len(rooms) == 530
    print('rooms', len(rooms), 'pieces', len(items), 'triangles (max home)',
          max(sum(report[i[0]][0] for i in p['items']) for p in plans.values()))
    print('links, rugs', *(sum(len(p[key]) for p in plans.values()) for key in ('links', 'rugs')))
    print('largest model', max((row[0], key) for key, row in report.items()))
    print('sole gaps', [(key, round(row[1][1], 3)) for key, row in report.items() if abs(row[1][1])>.011])
    (OUT / 'furnish.json').write_bytes(json.dumps(dict(models=catalog, homes=plans),
        separators=(',', ':'), ensure_ascii=False).encode())


if __name__ == '__main__':
    main()
