"""Recover blocked entrances without deleting vehicles or street furniture.

python tools/country/entry_cars.py WALK_ROWS MAP_ROOT REPORT_CSV
Rows are the baseline Godot doorway survey, not the corrected scene.
Only frozen map positions whose footprints, meshes and grade are verified move.
"""

import csv
import json
import math
import struct
import sys
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

import numpy as np
import places as core
import shapely as sh
from shapely.geometry import shape

TARGET = core.ROOT / "terrain/places/cars_fix.json"


def incidents(folder, alternate=False):
    allrows = [
        json.loads(s)
        for f in sorted(folder.glob("*.rows"))
        for s in f.read_text(encoding="utf8").splitlines()
    ]
    success = {tuple(q[:2]) for q in allrows if q[2] == "pass"}
    for q in allrows:
        if len(q) > 13 and "yard" in q[13] and (tuple(q[:2]) in success) == alternate:
            yield q


def meshes(slug):
    d = core.ROOT / "town" / slug
    file = d / "town_traffic.json"
    if not file.exists():
        return
    for i, rows in enumerate(core.read_json(file)["streams"]):
        name = d / f"town_traffic{i:02}.bin"
        with name.open("rb") as f:
            for key, ref in rows:
                offset = f.tell()
                v = core.read(f).reshape(-1, 3, 3)
                for _ in range(3):
                    core.read(f, False)
                if key not in core.SKIP and len(v):
                    yield name.relative_to(core.ROOT).as_posix(), offset, key, v


def contact(q):
    x, _y, z, dx, dz, _w, u, d = q[3:11]
    if q[15] == "turn":
        u *= max(0, (-d - 0.49) / 0.61)
    return x + dx * u + dz * d, q[12], z + dz * u - dx * d


def candidates(folder, alternate=False):
    groups = defaultdict(list)
    for q in incidents(folder, alternate):
        groups[q[0]].append(q)
    for slug, rows in groups.items():
        pts = np.array(list(map(contact, rows)))
        matches = defaultdict(list)
        for path, offset, key, v in meshes(slug):
            lo, hi = v.min((0, 1)), v.max((0, 1))
            ix = np.flatnonzero(
                np.all(
                    (pts + [0.32, 1.92, 0.32] > lo) & (pts - [0.32, 0.1, 0.32] < hi),
                    axis=1,
                )
            )
            if not len(ix):
                continue
            a, b = v.min(1), v.max(1)
            for i in ix:
                p = pts[i]
                ids = np.flatnonzero(
                    np.all(
                        (p + [0.24, 1.66, 0.24] > a) & (p + [-0.24, 0.21, -0.24] < b),
                        axis=1,
                    )
                )
                if ids.size:
                    matches[i].append(
                        [key, len(ids), np.round(v[ids].mean((0, 1)), 2).tolist()]
                    )
        for i in matches:
            yield rows[i], matches[i]


@lru_cache(None)
def index():
    return core.read_json(TARGET)


def patch(path, offset, v):
    record = index().get(str(path), {}).get(str(offset))
    if not record:
        return v
    assert len(v) == record[0]
    tri = np.frombuffer(v, "<f4").reshape(-1, 3, 3).copy()
    for a, b, x, z, y in record[1]:
        if len(record)>2:
            u,h,w,rz,nx = record[2]
            center = np.array([u,h,w],np.float32)
            c,s = np.cos(rz),np.sin(rz)
            f,g = np.cos(nx),np.sin(nx)
            rotation = np.array([[c,-s*f,-s*g],[s,c*f,c*g],[0,-g,f]],np.float32)
            tri[a:b] = center + (tri[a:b]-center) @ rotation.T
        tri[a:b] += np.array([x, y, z], np.float32)
    return tri.tobytes()


def chunks(slug, xy, R):
    result = []
    for path, off, key, v in meshes(slug):
        if key != "traffic":
            continue
        if np.any(abs(v[0, 0, [0, 2]] - xy) > 5000):
            continue
        hit = np.all(abs((v[:, :, [0, 2]] - xy) @ R) < [2.74, 1.37], axis=-1)
        if np.any(hit.any(1) != hit.all(1)):
            return []
        ids = np.flatnonzero(hit.all(1))
        if len(ids):
            for arr in np.split(ids, np.flatnonzero(np.diff(ids) > 1) + 1):
                result.append(
                    (path, off, v.nbytes, int(arr[0]), int(arr[-1]) + 1, v[arr])
                )
    return result


def find_shift(q, slug, xy, a, kind, props, bldgs, doors, walk):
    R = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
    parts = chunks(slug, xy, R)
    if not parts:
        return None, "mesh boundary"
    v = np.concatenate([i[-1] for i in parts]).reshape(-1, 3)
    p = (v[:, [0, 2]] - xy) @ R
    if len(v) < 250 or np.ptp(v[:, 1]) > 5 or np.ptp(p[:, 0]) < 4:
        return None, "not isolated"
    if any(np.all(abs((i - xy) @ R) < [3, 1.7]) for i in props):
        return None, "other prop"
    basis = sh.MultiPoint(v[:, [0, 2]]).convex_hull
    feet = sh.MultiPoint(v[v[:, 1] < v[:, 1].min() + 1.45][:, [0, 2]]).convex_hull
    x, z = q[3], q[5]
    n = np.array([q[7], -q[6]])
    path = sh.LineString([[x, z] - n * 1.36, [x, z] + n * 0.1])
    from shapely.affinity import translate

    for shift in np.arange(0.2, 3.41, 0.1):
        for sign in (1, -1):
            move = np.round(R[:, 0] * sign * shift, 5)
            poly = translate(basis, *move)
            base = translate(feet, *move)
            if path.distance(base) < 0.39:
                continue
            if any(poly.distance(o) < 0.08 for o in bldgs):
                continue
            if any(poly.distance(o) < 1.23 for o in doors):
                continue
            if any(poly.distance(sh.Point(o)) < 0.6 for o in props):
                continue
            if not any(s.covers(base) for s in walk):
                continue
            return ((*move, 0), parts), "shelter shifted"
    return None, "verify layout"


# Surveyed along-bay moves only. Recheck the rendered axle heights and map limits
# at bake time so new parking layouts cannot inherit these blindly.
MOVES = {
    ("canopy", "8696"): 0.7,
    ("coast", "5384"): -0.7,
    ("leaf", "1571"): 0.4,
    ("leaf", "1399"): 0.8,
}


@lru_cache(maxsize=1)
def ground(slug):
    from vehicle_support import Ground

    return Ground(core.ROOT / "town" / slug / "earth.json")


def car_shift(q, slug, xy, prop, load):
    import topo
    import town_traffic

    kind = prop["kind"]
    l, w = np.array(town_traffic.CARS[kind][:2]) * prop["scale"] * 0.5
    a = prop["angle"]
    R = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
    delta = np.round(R[:, 0] * MOVES[slug, q[1]], 5)
    hull = sh.Polygon(np.array([[-l, -w], [l, -w], [l, w], [-l, w]]) @ R.T + xy + delta)
    assert any(
        shape(o["geometry"]).buffer(0.02).covers(hull)
        for o in load("地块")
        if o["properties"]["kind"].startswith("dv")
    )
    assert all(not hull.intersects(shape(o["geometry"])) for o in load("房子"))
    door = np.array([q[3], q[5]])
    assert (
        sh.LineString([door, door - 1.25 * np.array([q[7], -q[6]])]).distance(hull)
        > 0.32
    )
    for path, off, key, v in meshes(slug):
        if key != "traffic":
            continue
        # Untrimmed models have a single 232-face block ending with four tyres.
        local = (v[:, :, [0, 2]] - xy) @ R
        hits = np.flatnonzero(np.all(abs(local) < [l + 0.08, w + 0.16], axis=(1, 2)))
        if not len(hits):
            continue
        first = int(hits[0])
        stop = first + 232
        tri = v[first:stop].reshape(-1, 3)
        loc = local[first:stop].reshape(-1, 2)
        assert (
            len(tri) == 696
            and np.allclose(abs(loc.min(0)[0]), l, atol=0.003)
            and np.allclose(loc.max(0)[0], l, atol=0.003)
        )
        assert np.all(abs(loc) < [l + 0.01, w + 0.28])
        anchors = np.array(
            [[i * 0.643 * l, j * (w - 0.047)] for i in [-1, 1] for j in [-1, 1]]
        )
        heights = np.array(
            [tri[np.linalg.norm(loc - u, axis=1) < 0.18, 1].min() for u in anchors]
        )
        g = ground(slug)
        topo.bounds = g.bounds
        contacts = anchors @ R.T + xy
        assert np.max(abs(g.heights(contacts, heights) - heights)) < 0.001
        grade = g.heights(contacts + delta, heights) - heights
        assert np.ptp(grade) < 0.0001 and np.max(abs(grade)) < 0.03
        return (*delta, round(float(grade.mean()), 6)), [
            (path, off, v.nbytes, first, stop, tri)
        ]
    raise ValueError((slug, q[1], xy))


def alternates(folder):
    for q, r in candidates(folder, True):
        yield [
            q[0],
            q[1],
            round(q[3], 3),
            round(q[5], 3),
            r[0][0],
            "",
            "",
            "",
            "",
            "other entrance passed",
            "",
        ]


def referenced_blocks():
    # Crossing corrections can replace even one part of a multi-block stop.
    # Never move the remaining part independently.
    import doorway_walk as dw

    with (dw.PLACES / "index.bin").open("rb") as fp:
        paths, regions = json.loads(dw.packet(fp))
    found = set()
    with (dw.PLACES / "atlas.bin").open("rb") as atlas:
        for region in regions.values():
            for row in region[4]:
                if row[6] != 2:
                    continue
                atlas.seek(row[7] + row[8])
                for k, pos, _, n in struct.iter_unpack("<4i", atlas.read(row[9] * 16)):
                    found.add((paths[k][0], pos, n * 36))
    return found


def build(folder, D, out):
    available = referenced_blocks()
    sys.path[:0] = [
        str(core.ROOT.parent / "tools" / i) for i in ("town", "wheat", "shell")
    ]
    import traces as t

    fixes = {}
    data = defaultdict(list)
    for q, r in candidates(folder):
        data[q[0]].append((q, r))
    table = []
    for slug in sorted(data):
        root = D / t.PLACES.get(slug, "星川") / "地图"

        def load(name, root=root):
            return core.read_json(root / (name + ".geojson"))["features"]

        items = load("小物件")
        pts = np.array([f["geometry"]["coordinates"] for f in items])
        kinds = [f["properties"]["kind"] for f in items]
        houses = load("房子")
        walls = [shape(i["geometry"]) for i in houses]
        doors = [
            sh.Point(i["properties"]["door"][:2])
            for i in houses
            if i["properties"].get("door")
        ]
        walk = [
            shape(i["geometry"]).buffer(0.02)
            for i in load("路面")
            if "人行" in i["properties"]["material"]
        ]
        for q, r in data[slug]:
            x, _h, z = contact(q)
            kind = "station" if r[0][0] == "station" else "traffic"
            xx = zz = nx = nz = ""
            why = "verify station" if kind == "station" else "verify traffic"
            if kind != "station":
                dist = np.linalg.norm(pts - [x, z], axis=1)
                for i in np.argsort(dist):
                    if dist[i] > 3.5:
                        break
                    if not kinds[i].startswith(("bs_", "car")):
                        continue
                    kind = kinds[i]
                    xx, zz = pts[i]
                    if kind.startswith("car"):
                        if (slug, q[1]) not in MOVES:
                            why = "verify parking grade & bay"
                            break
                        shift = car_shift(q, slug, pts[i], items[i]["properties"], load)
                        why = "shift within bay"
                    else:
                        props = [
                            pts[j]
                            for j in np.where(dist < 12)[0]
                            if i != j
                            and kinds[j]
                            not in ("busbox", "grate", "arrow", "yield", "stopline")
                        ]
                        block = [p for p in walls if p.distance(sh.Point(x, z)) < 12]
                        also = [
                            p
                            for p in doors
                            if p.distance(sh.Point(x, z)) < 12
                            and p.distance(sh.Point(q[3], q[5])) > 0.4
                        ]
                        shift, why = find_shift(
                            q,
                            slug,
                            pts[i],
                            items[i]["properties"]["angle"],
                            kind,
                            props,
                            block,
                            also,
                            walk,
                        )
                    if shift and not all(
                        tuple(part[:3]) in available for part in shift[1]
                    ):
                        shift = None
                        why = "atlas junction - preserve original"
                    if shift:
                        if (slug, q[1]) == ("leaf", "1571"):
                            why = "shift within bay - carport pillar remains"
                        delta, parts = shift
                        nx, nz = np.round(pts[i] + delta[:2], 5)
                        for path, off, size, start, stop, v in parts:
                            fixes.setdefault(path, {}).setdefault(str(off), [size, []])[
                                1
                            ].append([start, stop, *delta])
                        pts[i] += delta[:2]
                    break
            table.append(
                [
                    slug,
                    q[1],
                    round(q[3], 3),
                    round(q[5], 3),
                    kind,
                    xx,
                    zz,
                    nx,
                    nz,
                    why,
                    delta[2] if nx != "" else "",
                ]
            )
    # A broad-phase overlap is not by itself a blocked household. Preserve
    # furniture next to a secondary entrance if another round trip succeeded.
    table.extend(alternates(folder))
    print(Counter(r[-2] for r in table))
    TARGET.write_text(json.dumps(fixes, sort_keys=True) + "\n", encoding="utf8")
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(
            [
                "area",
                "house",
                "door X",
                "door Y",
                "candidate",
                "origin X",
                "origin Y",
                "target X",
                "target Y",
                "note",
                "vertical shift (m)",
            ]
        )
        w.writerows(table)


if __name__ == "__main__":
    build(*map(Path, sys.argv[1:]))
