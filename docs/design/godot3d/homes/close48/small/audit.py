import json
import os
from pathlib import Path
import struct
import sys
import numpy as np
import shapely as sh
from scipy.spatial import cKDTree

sys.path.insert(0, "tools/country")
from tactile_fix import xy, gather, c

root = Path(os.environ["TMP48"])


def live(i):
    return np.fromfile(root / f"site{i}.bin", "<f4").astype(float).reshape(-1, 3, 3)


def matches(tree, tri):
    distance, index = tree.query(tri.reshape(-1, 9), p=np.inf)
    return index[distance < 0.0021]


def verify():
    data = (c.OUT / "tactile_fix.bin").read_bytes()
    start = 4 + struct.unpack_from("<I", data, 0)[0]
    refs = json.loads(data[4:start])
    for i, (slug, point) in enumerate(
        (s, p) for s, points in xy.items() for p in points
    ):
        rows, apron, lip = gather(slug, *point)
        shifted = []
        for path, pos, _, idx, old, _ in rows:
            offset, n, _ = refs[path][str(pos)]
            keys = np.frombuffer(data, "<i4", n, start + offset)
            tri = np.frombuffer(data, "<f4", 9 * n, start + offset + 4 * n).reshape(
                -1, 3, 3
            )
            shifted.extend(tri[np.isin(keys, idx)])
        vertices = live(min(i, 5))
        tree = cKDTree(vertices.reshape(-1, 9))

        def mesh(x):
            return vertices[matches(tree, np.asarray(x))]

        pad = mesh(shifted)
        pavement = mesh(apron)
        edge = mesh(lip)

        def joined(x):
            return sh.union_all(sh.polygons(x[:, :, [0, 2]]))

        hull = joined(pad).convex_hull
        distance = hull.distance(joined(edge))
        spill = hull.difference(joined(pavement).buffer(0.004)).area
        assert abs(distance - 0.3) < 0.001 and len(shifted) == len(pad) and spill < 1e-6
        print(slug, point, len(pad), hull.centroid, round(distance, 4), round(spill, 6))


verify()

v = live(5)
print("crossing faces and unique", len(v), len(np.unique(v, axis=0)))
assert len(v) == len(np.unique(v, axis=0))
stair = live(6)
p = stair[np.max(abs(stair[:, :, 1] - 71.202), axis=1) < 0.002][:, :, [0, 2]].reshape(
    -1, 2
)
u = np.array([2.7, -1.9])
station = np.min((p - [9058, 6996.4]) @ (u / np.linalg.norm(u)))
print("market landing setback", round(station, 4))
assert 0.94 < station < 1.04

from entry_audit import decode
from collections import Counter
from ground48 import packets

_, data = decode(c.OUT / "ground48.bin", True)
d = json.loads(Path("game/town/kasa/yards.json").read_bytes())["terraces"]
stats = {}
for addr, k, t in packets("kasa", {"yards"}):
    if k not in ("Field", "RiceMirror"):
        continue
    a = data[addr][1][0][1][: len(t)]
    for val, cname in [(140, "paddyg"), (141, "paddyw"), (160, "paddy")]:
        mask = np.rint(t[:, 0, 6] * 255) == val
        if not mask.any():
            continue
        h = t[:, :, :3].mean(1, dtype=float)[:, [0, 2, 1]]
        rows = np.array([[r[0], r[2], r[3], r[4]] for r in d if r[1] == cname])
        _, j = cKDTree(rows[:, 1:] * [1, 1, 100000]).query(h[mask] * [1, 1, 100000])
        dif = np.round(a[:, 0, 1][mask].astype(float) - t[:, 0, 1][mask], 3)
        for sid, z in zip(rows[j, 0], dif):
            stats.setdefault(int(sid), set()).add(float(z))
result = Counter(tuple(sorted(y)) for y in stats.values())
assert result == {(0.22,): 154, (0.014,): 77}
print("plots", len(stats), result)
for i, target in [(7, 191.995), (8, 202.888)]:
    v = live(i)
    nr = (np.max(abs(v[:, :, 1] - target), axis=1) < 0.001).sum()
    print("site", i, "surface", target, "faces", nr)
    assert nr > 0
