"""Luoyu, street 20: closing sightlines, section sweeps and annotated floor plans."""
from pathlib import Path
import json
import struct

import numpy as np
import shapely as sh
from shapely.affinity import rotate, translate

from field_doors import inp


def setting(name):
    source = Path("game/terrain/entries/crafted/doors.gd").read_text("utf-8")
    body = source.split("const " + name + " = {", 1)[1].split("}", 1)[0]
    return json.loads("{" + body + "}")


def meshes():
    with Path("game/terrain/entries/crafted/luoyu.bin").open("rb") as stream:
        while header := stream.read(8):
            n, count = struct.unpack("<II", header)
            points = np.frombuffer(stream.read(12*n), "<f4").reshape(-1, 3).astype(float)
            stream.seek(n*36, 1)
            faces = np.frombuffer(stream.read(count*4), "<u4").reshape(-1, 3)
            yield points[faces]


def section(tris, y):
    selected = tris[(tris[:, :, 1].min(1) < y) & (tris[:, :, 1].max(1) > y)]
    x, t = selected, selected[:, [1, 2, 0]]
    hit = (x[:, :, 1]-y)*(t[:, :, 1]-y) < 0
    x, t = x[hit], t[hit]
    seg = x+(t-x)*(y-x[:, 1:2])/(t[:, 1:2]-x[:, 1:2])
    edges = sh.linestrings(seg[:, [0, 2]].reshape(-1, 2, 2).round(7))
    return sh.union_all(sh.get_parts(sh.polygonize(edges)))


def clearance(shell, panel, x, z):
    levels = [.042, .16, .18, .221, .237, .266, .497, .863, .888, .912, .914, .925,
              .955, .968, .975, .988, .995, 1.029, 1.4, 1.88, 1.901, 2.103]
    worst = 0.
    for y in levels:
        frame, moving = section(shell, y), section(panel, y)
        if frame.is_empty or moving.is_empty:
            continue
        for a in range(91):
            shape = translate(rotate(moving, -a, origin=(0, 0)), x, z)
            worst = max(worst, shape.intersection(frame).area)
    print("largest overlap mm²", round(worst*1e6, 4))
    assert worst < 1e-9


def swept(mesh, pin, u, v, angle):
    vertices = mesh.reshape(-1, 3)[:, [0, 2]]
    outline = np.asarray(sh.MultiPoint(vertices).convex_hull.exterior.coords)
    sweep = []
    for a in np.linspace(0, angle, 91):
        x, y = np.cos(a), np.sin(a)
        sweep.append(pin + outline @ [[x, -y], [y, x]] @ np.array([u, -v]))
    return sh.MultiPoint(np.concatenate(sweep)).convex_hull


def homes(parts):
    exterior = {str(r["编号"]): r for r in inp("落羽村/房子/落羽村.json")}
    rooms = {str(r["编号"]): r for r in inp("落羽村/里面/落羽村.json")}
    modes = setting("INDOOR")
    for key, (hand, direction, variant) in setting("LUOYU").items():
        floor = rooms[key]["里面"][0]
        obstacles = [(t["东西"], sh.box(*t["范围"])) for r in floor["房间"] for t in r["家具"]
                     if "范围" in t and t["东西"] not in ("地毯", "壁画", "挂画")]
        front, = exterior[key]["外观"]["门"]
        assert (front["宽"], front["高"]) == (1., 2.15)
        u, v = np.eye(2)
        pin = [front["中"] - .467*hand, .452 if direction > 0 else -.077]
        leaves = [swept(parts[variant-13], pin, hand*u, direction*v, np.pi/2)]
        internal = [d for d in floor["内门"] if d["种"] == "门"]
        for j, (mode, d) in enumerate(zip(modes[key], internal, strict=True)):
            assert (d["宽"], d["高"]) == (.95, 2.15)
            x, y = d["中"], d["在"]
            u, v = np.eye(2)
            if d["向"] == "v":
                x, y = y, x
                u, v = v, -u
            if mode & 1:
                v *= -1
            if mode & 2:
                u *= -1
            annex = key in ("12310", "12311", "12315") and j == len(internal)-1
            pin = np.array([x, y]) - .4685*u + (.202 if annex else .062)*v
            leaves.append(swept(parts[6], pin, u, v, .486*np.pi))
        closest = min((q.distance(shape), i, name) for i, q in enumerate(leaves)
                      for name, shape in obstacles)
        print(key, len(leaves), len(obstacles), closest)
        assert closest[0] > .001
        for j, leaf in enumerate(leaves):
            for other in leaves[:j]:
                assert other.distance(leaf) > .001


def main():
    parts = list(meshes())
    for variant in (1, 4):
        closed = np.concatenate([parts[0], parts[variant] + [-.467, 0, -.515]])
        aperture = sh.box(-.466, .025, .466, 2.115)
        polygons = sh.polygons(closed[:, :, :2])
        holes = aperture.difference(sh.union_all(polygons[sh.area(polygons)>1e-12]))
        print("closure hole m²", holes.area)
        assert holes.area < 1e-10
    clearance(parts[0], parts[1], -.467, -.515)
    clearance(parts[0], parts[4], -.467, -.515)
    clearance(parts[5], parts[6], -.4685, -.122)
    clearance(parts[7], parts[6], -.4685, -.402)
    homes(parts)


if __name__ == "__main__":
    main()
