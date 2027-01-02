"""Verify the nine addressed homes, projected rebates and authored furniture extents."""
import json
from pathlib import Path
import re
import struct

import numpy as np
import shapely as sh

from field_doors import inp


def check_cover():
    def read_mesh(stream):
        count, length = struct.unpack('<II', stream.read(8))
        points = np.frombuffer(stream.read(12 * count), dtype='<f4').reshape(-1, 3)
        stream.seek(36 * count, 1)
        faces = np.frombuffer(stream.read(4 * length), dtype='<u4').reshape(-1, 3)
        return points[faces]

    with (ROOT / 'parts.bin').open('rb') as stream:
        for width, height in [(1.032, 2.09), (.832, 2.04)]:
            frame = read_mesh(stream)
            leaf = read_mesh(stream) + [-width / 2, 0, .008]
            aperture = sh.box(-width / 2, 0, width / 2, height)
            projections = sh.polygons(np.concatenate([frame, leaf])[:, :, :2])
            holes = aperture.difference(sh.union_all(projections[sh.area(projections)>1e-12]))
            print('Closed area uncovered', width, height, holes.area)
            assert holes.area < 1e-8


def table(key):
    text = (ROOT / 'doors.gd').read_text(encoding='utf-8')
    return json.loads(re.search('const ' + key + ' = ({[^}]*})', text).group(1))


def swing(xy, u, v, width, angle):
    t = np.linspace(0, angle, 31)
    hinge = xy - u * width * .5
    sweep = u * np.cos(t[:, None]) + v * np.sin(t[:, None])
    return sh.MultiPoint(np.vstack([hinge, hinge + width * sweep])).convex_hull.buffer(.035)


def check_houses():
    hand, inside = table('HAND'), table('INDOOR')
    authored = {str(h['编号']): h for h in inp('麦丘村/房子设计/房子/麦丘.json')}
    portals = json.loads(Path('game/wheat/village.json').read_text(encoding='utf-8'))['entries']
    for key, hinges in hand.items():
        h = authored[key]
        rooms = h['里面'][0]
        furniture = [(t['东西'], sh.box(*t['范围'])) for r in rooms['房间'] for t in r['家具']
                     if '范围' in t and t['东西'] not in ('地毯', '壁画')]
        obstacles = list(furniture)
        leaves = []
        for i, (row, d) in enumerate(zip(portals[key], h['外观']['门'], strict=True)):
            assert d['宽'] == row[4] and d['高'] == row[5]
            inward = (key, i) not in [('11094', 0), ('11099', 1)]
            sign = 1 - 2 * i
            v = np.dot(np.array([row[0], row[2]]) - h['位置']['门面正中'], h['位置']['往屋里'])
            centre = [d['中'], v + sign * (.452 if inward else -.072)]
            axis = np.array([sign * hinges[i], 0])
            towards = np.array([0, sign if inward else -sign])
            leaves.append(swing(centre, axis, towards, row[4] - .068, np.pi / 2))
        doors = [d for d in rooms['内门'] if d['种'] == '门']
        for i, (mode, d) in enumerate(zip(inside[key], doors, strict=True)):
            x, y = d['中'], d['在']
            u, v = np.eye(2)
            if d['向'] != 'u':
                x, y = y, x
                u, v = v, -u
            if mode & 1:
                v *= -1
            if mode & 2:
                u *= -1
            deep = key != '11096' and i == len(doors) - 1
            centre = np.array([x, y]) + v * (.198 if deep else .058)
            leaves.append(swing(centre, u, v, d['宽'] - .025, np.pi * .486))
        for j, leaf in enumerate(leaves):
            for label, obstacle in obstacles:
                area = leaf.intersection(obstacle).area
                assert area < 1e-6, (key, j, label, area)
            obstacles.append((str(j), leaf))
        print(key, 'swept leaves', len(leaves), 'furniture footprints', len(furniture))


def check_porch():
    from mai_goods import REPLACE
    import zlib
    source = Path('game/terrain/hand/mai_goods.bin').read_bytes()
    homes = {offset: str(key) for key, (offset, _) in REPLACE.items()}
    portals = json.loads(Path('game/wheat/village.json').read_text(encoding='utf-8'))['entries']
    hinges = table('HAND')
    with (ROOT / 'parts.bin').open('rb') as stream:
        parts = []
        for _ in range(13):
            n, c = struct.unpack('<II', stream.read(8))
            parts.append(np.frombuffer(stream.read(n * 12), dtype='<f4').reshape(-1, 3))
            stream.seek(36 * n + c * 4, 1)
    for i in range(struct.unpack_from('<I', source)[0]):
        offset, pos = struct.unpack_from('<II', source, 4 + i * 8)
        key = homes[offset]
        row = portals[key][0]
        count, size = struct.unpack_from('<II', source, pos + 24)
        points = np.frombuffer(zlib.decompress(source[pos + 32:pos + 32 + size]), '<f4').reshape(-1, 3)
        a = row[3]
        x, y = np.cos(a), np.sin(a)
        local = (points - row[:3])[:, [0, 2]] @ np.array([[x, -y], [y, x]])
        goods = sh.MultiPoint(local).convex_hull
        sign = 1 if key == '11094' else -1
        pin = np.array([-.516 * hinges[key][0], .072 if sign > 0 else -.452])
        leaf = parts[1] if key != '11093' else np.concatenate([parts[1], parts[12]])
        corners = np.asarray(sh.MultiPoint(leaf[:, [0, 2]]).convex_hull.exterior.coords)
        sweep_points = []
        for angle in np.linspace(0, np.pi * .5, 91):
            x, y = np.cos(angle), np.sin(angle)
            sweep_points.append((corners @ [[x, y], [-y, x]]) * [hinges[key][0], sign] + pin)
        space = goods.distance(sh.MultiPoint(np.concatenate(sweep_points)).convex_hull)
        print(key, 'porch clearance', round(space, 3))
        assert space > .015

if __name__ == '__main__':
    ROOT = Path('game/terrain/entries/crafted')
    check_cover()
    check_houses()
    check_porch()
