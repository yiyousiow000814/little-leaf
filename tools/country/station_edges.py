"""Station street, e3ac664e. Refit only the window bays, after street_reveals.
Run from the repository root with python tools/country/station_edges.py.
"""
from collections import defaultdict
import json
import struct

import numpy as np
from places import OUT
from street_reveals import streams
from station_courts import court, PAVING, OFFSET

# (left, right, station facade x,z, floor). Includes the stone sill returns.
BAYS = [(8941.03, 8944.15, 8941.31, 7120.72, 59.8),
        (8945.05, 8947.16, 8947.96, 7120.12, 60.3),
        (8948.78, 8950.88, 8947.96, 7120.12, 60.3)]


def blocks():
    with (OUT / 'reveals.bin').open('rb') as fp:
        records = json.loads(fp.read(int.from_bytes(fp.read(4), 'little')))
        bank = fp.read()
    for src, pos, key, v, _, c in streams('leaf'):
        if key not in ('Paving', 'Sidewalk', 'Kerb'):
            continue
        slot = records.get(src, {}).get(str(pos))
        if slot:
            total, start, n, runs = slot
            assert total == len(v)
            def join(a, k, at):
                tail = np.frombuffer(bank, '<f4', n * 3 * k, at).reshape(-1, 3, k)
                return np.concatenate([a[i:j] for i, j in runs] + [tail])
            v = join(v, 3, start)
            c = join(c, 4, start + 72 * n)
        yield src, pos, key, v.astype(float), c


def cut(poly, func):
    # Carry colours and original heights across every cut, including
    # the shared edges of triangles from neighbouring material batches.
    s = func(poly)
    if min(s) >= 0:
        return poly, None
    if max(s) <= 0:
        return None, poly
    inside, outside = [], []
    for i, p in enumerate(poly):
        if s[i] * s[i-1] < 0:
            q = p + (poly[i-1] - p) * (s[i] / (s[i] - s[i-1]))
            inside.append(q)
            outside.append(q)
        if s[i] >= 0:
            inside.append(p)
        if s[i] <= 0:
            outside.append(p)
    return np.array(inside), np.array(outside)


def inset(poly, bay):
    lo, hi, x, z, floor = bay

    def depth(p):
        return z - p[:, 2] - .1005 * (p[:, 0] - x)

    def along(p):
        return p[:, 0] + .10 * depth(p)

    def level(p):
        # Splayed stone reveal. No cut beneath display tables (0.545 m).
        d = depth(p)
        f = np.clip((d - .16) / .32, 0., 1.)
        # Low sill return below the blue display window. Keep the original
        # table feet and the stone stairs outside this recessed strip.
        height = .115 if bay == BAYS[0] else .31
        return floor + height + f * (p[:, 1] - floor - height)

    faces = []
    for test in (lambda p: .48-depth(p), lambda p: depth(p)+.10,
                 lambda p: along(p)-lo, lambda p: hi-along(p)):
        poly, leftover = cut(poly, test)
        if poly is None:
            return None
        if leftover is not None:
            faces.append(leftover)
    upper, lower = cut(poly, lambda p: depth(p)-.16)
    for panel in (upper, lower):
        if panel is None:
            continue
        moved = panel.copy()
        moved[:, 1] = level(panel)
        moved[:, 3:6] *= .79 if panel is upper else .64
        faces.append(moved)
        for j in range(len(panel)):
            edge = panel[[j-1, j]]
            if any(np.max(abs(along(edge)-x0)) < 1e-6 for x0 in (lo, hi)):
                faces.append(np.vstack([edge, moved[[j, j-1]]]))
    return faces


def adjust(key, v, c):
    x, y, z = v.transpose(2, 0, 1)
    modified = {}
    # Close the 7-17 cm strip between the rear kerb and masonry, continuing
    # the exact height and material of the existing sidewalk to the wall.
    dist = 7115.93 - z - .103 * (x - 8973.48)
    run = (x > 8969.8) & (x < 8983.84)
    if key in ('Sidewalk', 'Kerb'):
        select = run & (dist > .09) & (dist < .218)
        z[select] += dist[select] - .012
    else:
        select = run & (abs(dist) < .25)
        y[select] -= .22
    for j in np.flatnonzero(select.any(axis=1)):
        modified[j] = [np.column_stack((v[j], c[j]))]
    if key in ('Sidewalk', 'Kerb'):
        for bay in BAYS:
            lo, hi, base_x, base_z, floor = bay
            d = base_z - z - .1005 * (x-base_x)
            mask = ((x.min(1)<hi+.03) & (x.max(1)>lo-.06)
                    & (d.min(1)<.48) & (d.max(1)>-.10))
            for j in np.flatnonzero(mask):
                source = modified.get(j, [np.column_stack((v[j], c[j]))])
                modified[j] = [q for p in source for q in (inset(p, bay) or [p])]
    return modified


def build():
    index = defaultdict(dict)
    bank = bytearray()
    for src, pos, key, v, c in blocks():
        patch = adjust(key, v, c)
        if (src, pos) == (PAVING, OFFSET):
            court(patch)
        if not patch:
            continue
        start = 0
        runs = []
        for j in sorted(patch):
            if start < j:
                runs.append((start, int(j)))
            start = int(j)+1
        if start < len(v):
            runs.append((start, len(v)))
        out = np.asarray([poly[[0, j-1, j]] for faces in patch.values()
                          for poly in faces for j in range(2, len(poly))], '<f4')
        xyz = out[:, :, :3]
        normals = np.cross(xyz[:, 2]-xyz[:, 0], xyz[:, 1]-xyz[:, 0])
        size = np.linalg.norm(normals, axis=1)
        good = size > 1e-6
        normals = normals[good] / size[good, None]
        if (src, pos) == (PAVING, OFFSET):
            # Thin blades take light from the sky on both faces. Keep the
            # full face normal for masonry, metal, gravel and the stone lip.
            leaves = (out[good, :, 4] > out[good, :, 3]).all(axis=1)
            tips = normals[leaves] * .47 + [0., 1., 0.]
            normals[leaves] = tips / np.linalg.norm(tips, axis=1)[:, None]
        index[src][pos] = [len(v), len(bank), len(normals), runs]
        print(src, pos, key, len(patch), '->', len(normals))
        for arr in (xyz[good], normals.repeat(3, axis=0), out[good, :, 3:]):
            bank.extend(arr.tobytes())
    head = json.dumps(index, separators=(',', ':')).encode()
    (OUT / 'station_edges.bin').write_bytes(struct.pack('<I', len(head)) + head + bank)


if __name__ == '__main__':
    build()
