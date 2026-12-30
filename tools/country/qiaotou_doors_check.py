"""Qiaotou road 21. Check both floor plans and the in-game partition order."""
import json
from pathlib import Path
import zlib

import numpy as np
import shapely as sh

from field_doors import inp
from luoyu_doors_check import clearance, meshes, setting, swept


def built_partitions():
    profiles = setting("QIAOTOU")
    with Path("game/town/interior_data/qiaotou.bin").open("rb") as f:
        plans = json.loads(f.read(int.from_bytes(f.read(4), "little")))
        start = f.tell()
        for p in plans:
            if p[0] not in profiles:
                continue
            f.seek(start + p[8])
            b = zlib.decompress(f.read(p[9]))
            yield p[0], json.loads(b[4:4+int.from_bytes(b[:4], "little")])[3]


def spec(floor, d):
    u, v = d["中"], d["在"]
    if d["向"] == "v":
        u, v = v, u
    return [u, floor * 2.8, -v, int(d["向"] == "v"), d["宽"], d["高"], 0]


def check(parts):
    facades = {str(h["编号"]): h for h in inp("桥头村/房子/桥头村.json")}
    homes = {str(h["编号"]): h for h in inp("桥头村/里面/桥头村.json")}
    annex = setting("ANNEX")
    internal = setting("INDOOR")
    built = dict(built_partitions())
    for key, (hand, direction, color) in setting("QIAOTOU").items():
        front, = facades[key]["外观"]["门"]
        assert (front["宽"], front["高"], front["颜色"]) == (1., 2.15, "#" + color)
        assert direction == 1
        floors = homes[key]["里面"]
        drawn = [spec(level, d) for level, room in enumerate(floors)
                 for d in room["内门"] if d["种"] == "门"]
        order = built[key] + ([annex[key]] if key in annex else [])
        assert np.allclose(sorted(drawn), sorted(order)), (key, drawn, order)
        u, v = np.eye(2)
        pin = np.array([front["中"] - .467*hand, .452])
        leaves = [[swept(parts[3], pin, hand*u, v, np.pi/2)]] + [[] for _ in floors[1:]]
        for j, (mode, q) in enumerate(zip(internal[key], order, strict=True)):
            assert q[4:6] == [.95, 2.15]
            u, v = np.eye(2)
            if q[3]:
                u, v = v, -u
            if mode & 1:
                v *= -1
            if mode & 2:
                u *= -1
            depth = .202 if j >= len(built[key]) else .062
            pin = np.array([q[0], -q[2]]) - .4685*u + depth*v
            leaves[round(q[1]/2.8)].append(swept(parts[6], pin, u, v, .486*np.pi))
        for level, room in enumerate(floors):
            obstacles = [(t["东西"], sh.box(*t["范围"])) for r in room["房间"] for t in r["家具"]
                         if "范围" in t and t["东西"] not in ("地毯", "壁画", "挂画")]
            if "楼梯" in homes[key]:
                obstacles.append(("楼梯", sh.box(*homes[key]["楼梯"]["范围"])))
            shapes = leaves[level]
            closest = min((q.distance(shape), i, name) for i, q in enumerate(shapes)
                          for name, shape in obstacles)
            other_leaf = min((q.distance(g), i, j) for i, q in enumerate(shapes)
                             for j, g in enumerate(shapes[:i]))
            print(key, level+1, len(shapes), len(obstacles), closest, other_leaf)
            assert closest[0] > .001 and other_leaf[0] > .001


if __name__ == "__main__":
    parts = list(meshes())
    x, y, _ = parts[0].reshape(-1, 3).T
    extend = (abs(abs(x)-.5045) < 1e-5) | ((abs(abs(x)-.475) < 1e-5) & (y > 2.10))
    assert extend.sum() == 72
    x[extend] = np.sign(x[extend]) * .526
    check(parts)
    closed = np.concatenate([parts[0], parts[3] + [-.467, 0, -.515]])
    aperture = sh.box(-.519, .025, .519, 2.16)
    polygons = sh.polygons(closed[:, :, :2])
    holes = aperture.difference(sh.union_all(polygons[sh.area(polygons)>1e-12]))
    print("closure hole m²", holes.area)
    assert holes.area < 1e-10
    clearance(parts[0], parts[3], -.467, -.515)
    clearance(parts[5], parts[6], -.4685, -.122)
    clearance(parts[7], parts[6], -.4685, -.402)
