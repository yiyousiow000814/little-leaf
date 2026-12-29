"""Local doorstep foundations for #740 outlying houses and stations.

python tools/country/outland_ground.py MAP_ROOT
Never rewrite atlas pages, approved district elevations or vector roads.
"""

import csv
import itertools
import json
import math
import struct
import sys
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

import cape
import mesh
import station_footings
import numpy as np
import shapely as sh
from facades5 import Local
from scipy.ndimage import map_coordinates
from shapely.affinity import affine_transform
from shapely.geometry import shape

BASE = cape.BASE
OUT = BASE / "outland"
DOC = cape.ROOT / "docs/design/godot3d/homes/outland"
read = cape.read
EDGE = "afa28d"
SLAB = "c9bca6"
HAND = "536968"
OCHRE = "c99d59"
DECK = "ae8865"


def frame(h):
    p = h["位置"]
    return Local(
        *p["门面正中"], p["一楼地板海拔"], math.atan2(*p["往右"][::-1]), "Stone"
    )


def world(f, geom):
    return affine_transform(geom, [f.c, f.s, f.s, -f.c, f.x, f.y])


def local(f, geom):
    return affine_transform(
        geom, [f.c, f.s, f.s, -f.c, -f.x * f.c - f.y * f.s, f.y * f.c - f.x * f.s]
    )


def quad(g):
    return list(sh.get_parts(g)) if not g.is_empty else []


class Survey:
    def __init__(self, D):
        self.D = D
        with (BASE / "atlas/full.bin").open("rb") as fp:
            self.dem = cape.unpack(fp).reshape(2934, 4668)
        self.locked = defaultdict(set)
        for name in ("soil", "thresholds", "crossing56"):
            with (BASE / f"rooms/{name}.bin").open("rb") as fp:
                while page := fp.read(16):
                    n = struct.unpack("<I", fp.read(4))[0]
                    self.locked[page.rstrip(b"\0").decode()].update(
                        i for i, val in struct.iter_unpack("<If", fp.read(n * 8))
                    )
        self.changes = defaultdict(dict)
        self.profiles = []
        self.logs = []
        self.lifts = []
        self.stone_flights = {}
        self.stats = Counter()
        tracks = [
            shape(f["geometry"]) for f in read(D / "城外/全图/铁路.geojson")["features"]
        ]
        self.tracks = sh.STRtree(tracks)

    @lru_cache(maxsize=9)  # noqa: B019 - one survey per CLI process
    def tile(self, i, j):
        page = BASE / f"atlas/{i}_{j}.bin"
        if not page.exists():
            return None
        with page.open("rb") as fp:
            return cape.unpack(fp)

    @lru_cache(maxsize=16)  # noqa: B019 - bounded tile cache
    def cell(self, i, j):
        root = self.D / "城外/格子" / (chr(i + 65) + str(1 + j))
        streets, parcels = [], []
        for src, dest in [("路面", streets), ("地块", parcels)]:
            path = root / (src + ".geojson")
            if not path.exists():
                continue
            for feat in read(path)["features"]:
                if src == "地块" and feat["properties"]["kind"] not in (
                    "platform",
                    "pier",
                    "deck",
                ):
                    continue
                geom = shape(feat["geometry"])
                if not geom.is_valid:
                    geom = geom.buffer(0)
                dest.append(
                    (
                        feat["properties"].get(
                            "kind", feat["properties"].get("material", "road")
                        ),
                        geom,
                    )
                )
        return sh.STRtree([g for k, g in streets]), parcels, [k for k, g in streets]

    def setup(self, f, h):
        self.f = f
        self.house = h
        self.id = h["编号"]
        roads = []
        lanes = []
        self.plots = defaultdict(list)
        point = sh.Point(f.x, f.y)
        for i in range(int((f.x - 65) // 2004), int((f.x + 65) // 2004) + 1):
            for j in range(int((f.y - 65) // 2004), int((f.y + 65) // 2004) + 1):
                grid, plots, kinds = self.cell(i, j)
                for ix in grid.query(point, predicate="dwithin", distance=65):
                    roads.append(
                        local(f, grid.geometries[ix].intersection(point.buffer(75)))
                    )
                    if kinds[ix] != "步道红砖":
                        lanes.append(roads[-1])
                for kind, g in plots:
                    if g.distance(point) < 65:
                        self.plots[kind].append(local(f, g))
        self.road = sh.union_all(roads)
        self.lanes = sh.union_all(lanes)
        self.rail = sh.union_all(
            [
                local(f, self.tracks.geometries[ix].intersection(point.buffer(80)))
                for ix in self.tracks.query(point, predicate="dwithin", distance=65)
            ]
        ).buffer(2.27)
        self.exclusion = sh.union_all([self.road.buffer(0.2), self.rail])
        sh.prepare(self.exclusion)
        self.lows = {}
        self.touched = 0

    def grade(self, g, z, blend=2.8, flat=0.84, cut=False, level=1):
        # Existing district grades take priority over duplicate outland records.
        if self.id in (13612, 13617, 9865, 5813):
            return
        # 1 m samples on both sides of every shared tile seam.
        if not g.area:
            return
        f = self.f
        a, b, c, d = world(f, g).bounds
        y, x = np.mgrid[
            math.floor(b - blend) : math.ceil(d + blend) + 1,
            math.floor(a - blend) : math.ceil(c + blend) + 1,
        ]
        u, v = (x - f.x) * f.c + (y - f.y) * f.s, (x - f.x) * f.s - (y - f.y) * f.c
        dist = sh.distance(g, sh.points(u, v))
        keep = (dist < blend) & ~sh.intersects_xy(self.exclusion, u, v)
        x, y, u, v, dist = (j[keep] for j in (x, y, u, v, dist))
        a = np.clip((blend - dist) / (blend - flat), 0, 1)
        weight = a * a * (3 - 2 * a)
        desired = f.h + (z(u, v) if callable(z) else np.full(len(x), z))
        base = map_coordinates(self.dem, [(y - 3) / 6, (x - 3) / 6], order=1)
        for px, py, w, dest, raw in zip(
            x.tolist(), y.tolist(), weight.tolist(), desired.tolist(), base.tolist()
        ):
            for i in {(px - 3) // 768, (px - 4) // 768}:
                for j in {(py - 3) // 768, (py - 4) // 768}:
                    page = f"{i}_{j}.bin"
                    idx = (py - 3 - j * 768) * 769 + px - 3 - i * 768
                    lift = self.tile(i, j)
                    if lift is None or idx in self.locked[page]:
                        continue
                    before = float(lift[idx]) + raw
                    if cut:
                        dest = min(before, dest)
                    delta = dest - before
                    score = (w == 1.0, level * w, -abs(delta))
                    prior = self.changes[page].get(idx)
                    if prior and prior[0] >= score:
                        continue
                    self.changes[page][idx] = (
                        score,
                        float(lift[idx]) + delta * w,
                        self.id,
                        delta * w,
                    )

    def dump(self):
        peaks = defaultdict(float)
        counts = Counter()
        with (OUT / "grade.bin.tmp").open("wb") as fp:
            for page, changes in sorted(self.changes.items()):
                records = []
                for i, (_, lift, key, delta) in sorted(changes.items()):
                    if abs(delta) < 0.002:
                        continue
                    peaks[key] = max(peaks[key], abs(delta))
                    counts[key] += 1
                    records.append(struct.pack("<If", i, lift))
                if records:
                    fp.write(
                        struct.pack("<16sI", page.encode(), len(records))
                        + b"".join(records)
                    )
        (OUT / "grade.bin.tmp").replace(OUT / "grade.bin")
        with (DOC / "ground.csv").open("w", encoding="utf-8-sig", newline="") as fp:
            wr = csv.writer(fp, lineterminator="\n")
            wr.writerow(
                [
                    "编号",
                    "名称",
                    "X",
                    "Y",
                    "一楼",
                    "普通台阶",
                    "地面样本数含跨页",
                    "最大绝对高差",
                    "备注",
                ]
            )
            for k, label, x, y, h, n, memo in self.logs:
                wr.writerow([k, label, x, y, h, n, counts[k], round(peaks[k], 3), memo])
        print(
            "grade",
            len(counts),
            sum(counts.values()),
            sorted(peaks.items(), key=lambda x: -x[1])[:14],
        )


def block(f, x, y, w, d, z, t=0.15, c=SLAB):
    f.b(x, y, z - t * 0.5, w, d, t, c)


def paved(f, g, z, c=SLAB, depth=0.35, spacing=0.79):
    """Cut aprons at carriageways and wall planes, add jointed stone flags."""
    if g.is_empty or g.area < 0.01:
        return
    xmin, ymin, xmax, ymax = g.bounds
    for patch in quad(g):
        if patch.area < 0.01:
            continue
        for ring in (patch.exterior, *patch.interiors):
            pts = list(ring.coords)
            for a, b in itertools.pairwise(pts):
                f.q(
                    (*a, z),
                    (*b, z),
                    (*b, z - depth),
                    (*a, z - depth),
                    mesh.shade(c, 0.82),
                )
    # a continuous mortar bed, supported by the facing above
    for tri in quad(sh.constrained_delaunay_triangles(g)):
        f.tri(
            *[
                (x, y, z - 0.012)
                for x, y in list(sh.orient_polygons(tri).exterior.coords)[:3]
            ],
            mesh.shade(c, 0.78),
        )
    n, m = (
        max(1, round((xmax - xmin) / spacing)),
        max(1, round((ymax - ymin) / (spacing * 0.72))),
    )
    xs = np.linspace(xmin, xmax, n + 1)
    ys = np.linspace(ymin, ymax, m + 1)
    sh.prepare(g)
    for a in range(n):
        for b in range(m):
            x, y = xs[a] + 0.006, ys[b] + 0.006
            X, Y = xs[a + 1] - 0.006, ys[b + 1] - 0.006
            if x >= X or y >= Y:
                continue
            tone = mesh.shade(c, 0.94 + 0.014 * ((a * 3 + b * 5 + a * b) % 8))
            rect = sh.box(x, y, X, Y)
            if g.covers(rect):
                f.q((x, y, z), (X, y, z), (X, Y, z), (x, Y, z), tone)
            else:
                for tri in quad(
                    sh.constrained_delaunay_triangles(g.intersection(rect))
                ):
                    f.tri(
                        *[
                            (i, j, z)
                            for i, j in list(sh.orient_polygons(tri).exterior.coords)[
                                :3
                            ]
                        ],
                        tone,
                    )


def rail(f, x, y, Y, z, Z, tone=HAND):
    for h, r in ((0.94, 0.038), (0.5, 0.021)):
        f.rod((x, y, z + h), (x, Y, Z + h), r, tone, n=7)
    n = max(1, math.ceil(abs(Y - y) / 1.44))
    for t in np.linspace(0.0, 1.0, n + 1):
        a = y + t * (Y - y)
        b = z + t * (Z - z)
        f.rod((x, a, b - 0.15), (x, a, b + 0.96), 0.035, tone, n=6)
        block(f, x, a, 0.128, 0.128, b + 0.048, 0.082, "796e60")


def tactile(f, w, y, z):
    block(f, 0, y, w, 0.44, z + 0.011, 0.025, OCHRE)
    for x in np.arange(-w / 2 + 0.08, w / 2, 0.109):
        for t in (-0.142, 0, 0.142):
            f.rod((x, y + t, z + 0.007), (x, y + t, z + 0.021), 0.026, "d6b472", n=5)


def flight(f, length, width, dh, n, landing=0, rails=True):
    """Follow positive local V. Step zero is the inside landing."""
    run = (length - landing) / n
    s = 0
    for j in range(n):
        if j == n // 2 and landing:
            block(f, 0, s + landing / 2, width, landing, dh * j / n, 0.38, EDGE)
            s += landing
        h = (j + 1) * dh / n
        block(f, 0, s + run / 2, width, run + 0.001, h, 0.48, SLAB)
        block(
            f,
            0,
            s + 0.026 if dh > 0 else s + run - 0.026,
            width,
            0.052,
            h + 0.003,
            0.058,
            "e6dcc7",
        )
        s += run
    if rails:
        for side in [-1, 1]:
            x = (width * 0.5 - 0.065) * side
            if landing:
                a = run * (n // 2)
                z = dh * (n // 2) / n
                for y, Y, b, B in [
                    (0, a, 0, z),
                    (a, a + landing, z, z),
                    (a + landing, length, z, dh),
                ]:
                    rail(f, x, y, Y, b, B)
            else:
                rail(f, x, 0, length, 0, dh)


def ramp(f, length, width, dh, wood=False):
    n = max(1, math.ceil(length / (0.28 if wood else 1.1)))
    edge = width / 2
    for j in range(n):
        y, Y = length * j / n, length * (j + 1) / n
        z, Z = dh * j / n, dh * (j + 1) / n
        col = mesh.shade(DECK if wood else SLAB, 1 - 0.019 * ((j * 7) % 4))
        f.q((-edge, y, z), (edge, y, z), (edge, Y, Z), (-edge, Y, Z), col)
        for x in [-edge, edge]:
            f.q((x, y, z), (x, Y, Z), (x, Y, Z - 0.21), (x, y, z - 0.21), EDGE)
        f.q(
            (-edge, y, z), (edge, y, z), (edge, y, z - 0.21), (-edge, y, z - 0.21), EDGE
        )
    for x in [-edge + 0.045, edge - 0.045]:
        rail(f, x, 0, length, 0, dh, "795942" if wood else HAND)


def approach(site, info):
    f = site.f
    start, end = np.array(info["起"]), np.array(info["到"])
    L = np.linalg.norm(end - start)
    dx, dy = (end - start) / L
    g = Local(*start, f.h, math.atan2(dx, -dy), "Stone")
    rise = info["站前广场"] - info["进站口地面"]
    n = info["几级"]
    width = info["宽"]
    landing = info["中间平台"]
    assert abs(f.h - info["进站口地面"]) < 0.01 and abs(L - n * 0.3 - landing) < 0.024
    flight(g, L, width, rise, n, landing)
    for at, z in [(-0.34, 0), (L + 0.34, rise)]:
        block(g, 0, at, width, 0.72, z - 0.004, 0.36, EDGE)
        tactile(g, width - 0.24, at, z)
    # Grade outside the ticket gate in its own frame.
    site.f = g
    site.exclusion = local(g, world(f, site.exclusion))
    site.grade(
        sh.box(-1.88, -1, 1.88, L + 1.17),
        lambda u, v: rise * np.clip(v / L, 0, 1) - 0.41,
        2.27,
        0.83,
        level=6,
    )
    site.grade(sh.box(-2.2, L + 0.74, 2.2, L + 1.61), rise - 0.074, 2.2, 0.15, level=7)
    site.grade(sh.box(-1.9, -1.8, 1.9, -0.73), -0.08, 1.6, 0.17, level=7)
    if "缓坡" in info["旁边"]:
        # Turn along the front of the station rather than out into the road.
        run = abs(rise) * 12.1
        side = 1 if site.id != 16648 else -1
        block(g, side * 2.22, -0.72, 1.48, 1.44, -0.004, 0.28)
        ramp(g.sub(side * 2.96, -0.72, -0.004, -side * math.pi / 2), run, 1.42, rise)
        block(g, side * (3.64 + run), -0.72, 1.36, 1.42, rise - 0.004, 0.22)
        site.grade(
            sh.box(
                min(side * 2.86, side * (run + 4.32)),
                -1.45,
                max(side * 2.86, side * (run + 4.32)),
                0.03,
            ),
            lambda x, y: rise * np.clip((x * side - 2.96) / run, 0, 1) - 0.127,
            1.7,
            0.46,
            level=6,
        )
        site.stats["front_ramp"] += 1
    else:
        # Side guide, twin safety rails, sill plates and an accessible platform.
        x = 2.43
        for side in [-1, 1]:
            z0 = min(0, rise) - 0.15
            z1 = max(0, rise) + 1.21
            g.b(x + side * 0.69, 0, (z0 + z1) * 0.5, 0.119, 0.218, z1 - z0, HAND)
            g.b(x + side * 0.69, 0, z1 + 0.03, 0.175, 0.261, 0.081, "c3996a")
        for at, z in [(-1.25, 0), (1.25, rise)]:
            block(g, x, at, 1.68, 1.0, z - 0.008, 0.29)
        # Connect the remote lift landing to the square at the same elevation.
        block(g, x, (1.75 + L + 0.7) / 2, 1.68, L + 0.7 - 1.75, rise - 0.01, 0.27)
        rail(g, x + 0.83, 1.22, L + 0.56, rise, rise)
        for t in np.arange(1.6, L + 0.4, 1.43):
            g.b(x, t, rise - abs(rise) / 2 - 0.4, 1.38, 0.24, abs(rise) + 0.6, EDGE)
        site.grade(
            sh.box(1.65, -0.74, 3.22, 0.74), min(0, rise) - 0.28, 1.47, 0.27, level=9
        )
        site.grade(sh.box(1.65, 0.79, 3.22, L + 0.81), rise - 0.19, 1.4, 0.16, level=8)
        site.lifts.append([site.id, *g.at(x, 0), g.a, rise])
        site.stats["lift"] += 1
    site.stats["front"] += 1
    site.stats["station_front_steps"] += n


def high_platform(site, geometry, limit, a, b, v, rise):
    """Retain the two elevated platforms on masonry rather than a dirt bank."""
    f = site.f
    # Clip the slab to the rail side of the well. The strip on the hall
    # side was a 0.8 m ledge floating across the station windows.
    left, right = -limit - a, limit + b
    lip = v + 1.
    deck = geometry.difference(sh.box(left, 0, right, lip))
    paved(f, deck, rise - .009, depth=rise+3.6, spacing=1.46)

    # Jointed coping, lower sill and narrow stone piers along the original
    # track-facing edge. Recess the facing inside the surveyed railway limit.
    edge = max(
        itertools.pairwise(geometry.exterior.coords),
        key=lambda segment: abs(segment[0][0]-segment[1][0]) + sum(p[1] for p in segment)
    )
    start, end = sorted(edge)
    dx, dy = end[0]-start[0], end[1]-start[1]
    length = math.hypot(dx,dy)
    wall = f.sub(start[0],start[1],0,math.atan2(dy,dx))
    bays = math.ceil(length / 3.5)
    for i in range(bays):
        step = length / bays
        middle = (i+.5)*step
        block(wall, middle, -.075, step-.014, .185, rise+.014, .16, "dfcfaf")
        block(wall, middle, -.061, step-.012, .192, rise-.21, .095, "998672")
        block(wall, i*step+.14, -.035, .23, .17, rise-.32, rise+3.5, "ab947e")

    # Track-side benches on 1933 are double-sided. Carry both feet on
    # the lip, keeping the 1.38 m sloping path and its inner rail clear.
    shelf = site.id == 1932
    lip_edge = lip-.293 if shelf else lip
    if shelf:
        block(f,right/2,(lip+lip_edge)/2,right,lip-lip_edge,
              rise-.014,.146,"b9aa93")
    # Fence the exposed drop along the back of the platform. The open
    # ends are the top landings, so never run a rail across the flights.
    runs = [(left, right, lip)] if not shelf else [(left, 0, lip), (0, right, lip_edge)]
    for lo, hi, edge in runs:
        y = edge+.049
        for z, rad in ((.48,.021),(.72,.015),(1.03,.037)):
            f.rod((lo,y,rise+z),(hi,y,rise+z),rad,HAND,n=8)
            if shelf and hi==0:
                f.rod((0,lip_edge+.049,rise+z),(0,y,rise+z),rad,HAND,n=8)
        for x in np.linspace(lo+.046,hi-.046,math.ceil((hi-lo)/1.48)+1):
            block(f, x, y, .09, .09, rise+.05, .073, "9b8264")
            f.rod((x,y,rise),(x,y,rise+1.04),.031,HAND,n=7)

    # Stone cheeks stop the side of the flight and ramp being open
    # beneath the handrail when viewed from the concourse.
    for sign, run, half, inset in ((-1,a,.99,.23),(1,b,.68,.117)):
        x, end = sign*limit, sign*(limit+run)
        for t in (-half, half):
            j = v+t
            f.q((x,j,-inset), (end,j,rise-inset), (end,j,-3.75),
                (x,j,-3.75), "958470")
    # Flush side returns at the ramp and a solid support at each end.
    f.q((limit,v+.68,-.015),(right,v+.68,rise-.015),
        (right,lip,rise-.015),(limit,lip,-.015), "ac9985")
    for sign, run, half in ((-1,a,1.),(1,b,.69)):
        block(f, sign*(run+limit-.046), v, .09, 2*half, rise-.22,
              rise+3.5, "9c8c75")


def station(site, info):
    f = site.f
    dh = info["差"]
    n = round(abs(dh) / 0.17)
    # The platform is just 4 m behind the projecting central bay. Turn
    # both flights along it, with a flush 2.2 m landing at the back door.
    platform = min(site.plots["platform"], key=lambda g: g.distance(sh.Point(0, 12)))
    geometry = platform.difference(site.rail)
    if site.id == 1960:
        geometry = geometry.union(sh.box(-2, 11.54, 2, 14.85))
    walls = sh.union_all(
        [sh.box(*a["范围"]) for a in site.house["体量"] if a["底"] == 0]
    )
    geometry = geometry.difference(walls.buffer(0.016, join_style="mitre"))
    site.grade(geometry, dh - 0.13, 2.5, 0.63, level=2)
    site.grade(walls, -0.109, 1.7, 0.12, level=3)
    if not n:
        paved(f, geometry, -0.011, depth=0.63, spacing=1.43)
        site.stats["direct"] += 1
        return
    # Platforms are parallel to the rails. Stay on the protected side of
    # the tactile strip; reserve 2.27 m from the rail centreline.
    v = 12.65 if site.id != 1940 else 12.00
    sign = 1 if site.id in (1932, 1950, 1964, 1940) else -1
    a = n * 0.3
    b = abs(dh) * 12.1
    limit = 1.15
    pad = sh.box(-limit, 11.34, limit, v + 1.04)
    mask = pad.union(
        sh.box(
            -a - limit if sign == 1 else -b - limit,
            v - 1.0,
            b + limit if sign == 1 else a + limit,
            v + 1.0,
        )
    )
    deck = geometry.difference(mask)
    # The published Salt station platform clips the footprint. Bridge
    # only to the platform edge instead of laying flags over the tracks.
    if site.id == 1940:
        v = 11.98
        mask = sh.box(-a - limit, 11.54, b + limit, v + 0.68)
        deck = geometry.difference(mask)
    if site.id in (1932, 1950):
        high_platform(site, geometry, limit, a, b, v, dh)
    else:
        paved(f, deck, dh - 0.009, depth=0.49, spacing=1.46)
    pad_depth = v + (1.0 if site.id != 1940 else 0.66) - 11.52
    block(f, 0, 11.52 + 0.5 * pad_depth, limit * 2, pad_depth, -0.008, 0.43)
    flight(
        f.sub(-sign * limit, v, -0.008, sign * math.pi / 2), a, 2.0, dh, n, rails=n > 1
    )
    ramp(f.sub(sign * limit, v, -0.008, -sign * math.pi / 2), b, 1.38, dh)
    site.grade(
        mask,
        lambda x, y: (
            np.where(
                x * sign < 0,
                np.clip((-x * sign - limit) / a, 0, 1),
                np.clip((x * sign - limit) / b, 0, 1),
            )
            * dh
            - 0.257
        ),
        1.4,
        0.68,
        level=6,
    )
    # A small level end landing joins the ramp to the full platform.
    for di, len_ in [(sign, b), (-sign, a)]:
        block(f, di * (len_ + limit + 0.58), v, 1.16, 1.38, dh - 0.005, 0.36, EDGE)
    site.stats["rear_steps"] += n
    site.stats["rear_ramp"] += 1


def overwater(site):
    f = site.f
    deck = min(site.plots["deck"], key=lambda g: g.distance(sh.Point(0, 0)))
    pier = min(site.plots["pier"], key=lambda g: g.distance(deck))
    # Preserve both the wooden deck and the lake surface below. Cut the deck
    # around the authored porch (already part of the house shell).
    solids = [
        sh.box(*a["范围"])
        for a in site.house["外面的东西"]
        if a["东西"] == "方块" and a["底"] < 0
    ]
    paved(f, deck.difference(sh.union_all(solids)), -0.029, DECK, 0.165, spacing=0.98)
    a = np.array(sh.get_coordinates(pier.minimum_rotated_rectangle)[:4])
    j = np.argmin(np.linalg.norm(np.roll(a, -1, axis=0) - a, axis=1))
    ends = np.array(
        [(a[j] + a[(j + 1) % 4]) * 0.5, (a[(j + 2) % 4] + a[(j + 3) % 4]) * 0.5]
    )
    if deck.distance(sh.Point(ends[0])) > deck.distance(sh.Point(ends[1])):
        ends = ends[::-1]
    start, end = ends
    # Some pier centrelines reach through the porch to the middle of the
    # house. Handrails start at the edge of the deck, never in the doorway.
    approach = sh.LineString([start, end])
    apron = deck.union(sh.union_all(solids))
    parts = quad(approach.intersection(apron))
    if parts:
        t = max(approach.project(sh.Point(pt)) for pt in sh.get_coordinates(parts))
        if 0.04 < t < approach.length - 0.5:
            start = np.array(approach.interpolate(t - 0.03).coords[0])
    L = np.linalg.norm(end - start)
    g = f.sub(*start, -0.034, math.atan2(*(end - start)[::-1]) - math.pi / 2)
    # Land on the existing boardwalk, not the lakebed.
    ramp(g, L, 1.4, 0, True)
    for y in np.arange(0.36, L, 2.35):
        for x in [-0.57, 0.57]:
            g.rod((x, y, -3.85), (x, y, 0), 0.079, "76533b", n=6)
    site.stats["wood"] += 1


def stone_flight(site, run):
    """Two runs of dressed stone with a level half landing between them."""
    half, tread, rise, width, gap = 12, 0.28, 0.17, 1.80, 0.95
    slope = half * tread
    length = slope * 2 + gap
    site.stone_flights.setdefault(site.id, []).append(
        [run.x, run.h, run.y, run.s, -run.c, half, tread, rise, width, gap]
    )
    # A single cut stone at each level. The two bevels are part of the
    # tread and riser, with no inset plate for the depth buffer to resolve.
    for j in range(half * 2):
        start = tread * j + (gap if j >= half else 0.0)
        end = start + tread
        h = -(j + 1) * rise
        section = [
            (start, h), (end - 0.009, h), (end - 0.002, h - 0.013),
            (end, h - 0.025), (end, h - 0.36), (start, h - 0.36),
        ]
        left, right = [
            [(x, y, z) for y, z in section] for x in (-width / 2, width / 2)
        ]
        tone = mesh.shade(SLAB, 0.97 + 0.01 * ((j * 7) % 5))
        for k, shade in enumerate((1, 1.015, 0.99, 0.97, 0.86)):
            run.q(left[k], right[k], right[k + 1], left[k + 1], mesh.shade(tone, shade))
        for k in range(1, len(section) - 1):
            run.tri(left[0], left[k], left[k + 1], tone)
            run.tri(right[0], right[k + 1], right[k], tone)
    block(run, 0, length / 2, width, gap, -half * rise, 0.38, EDGE)
    # Handrails follow a slope but post feet must sit on actual treads.
    # Place one shoe at each change of slope rather than doubling the ends.
    for side in (-1, 1):
        x = side * (width / 2 - 0.075)
        breaks = [(0, 0), (slope, -half * rise),
                  (slope + gap, -half * rise), (length, -2 * half * rise)]
        for (a, z), (b, h) in zip(breaks, breaks[1:]):
            for height, radius in ((0.94, 0.038), (0.5, 0.022)):
                run.rod((x, a, z + height), (x, b, h + height), radius, HAND, n=12)
        for first, level in ((0, 0), (slope + gap, -half * rise)):
            for j in (0, 4, 8, 11):
                y = first + (j + 0.5) * tread
                foot = level - (j + 1) * rise
                run.rod((x, y, foot), (x, y, foot + 0.94 + rise / 2), 0.035, HAND, n=10)
                block(run, x, y, 0.124, 0.124, foot + 0.044, 0.047, "796e60")


def granary(site):
    """Return stair between the upper threshing yard and lower brick footpath."""
    f = site.f
    # A red-brick spur runs beneath both foundations on the old 6 m DEM.
    # Keep the lower through path, all carriageways and rail formation fixed.
    site.exclusion = sh.union_all(
        [
            site.lanes.buffer(0.20),
            site.rail,
            site.road.intersection(sh.box(-30, -30, 30, -6.3)),
        ]
    )
    site.grade(sh.box(-13, -1.6, 10, 4.5), -0.21, 10.5, 0.12, level=4)

    def threshing_bank(u, v):
        # The wheelbarrow was surveyed before the cut for the stair.
        # Retain a level earthen turnout for its tyre and both feet, then
        # taper the patch into the bank clear of the lower lane.
        slope = np.clip(v * 1.12 - 3.18, -7.7, -0.23)
        radius = np.hypot((u - 16.77) / 2.8, (v - 0.60) / 2.35)
        t = np.clip((radius - 0.84) / 0.97, 0.0, 1.0)
        return -1.25 + (slope + 1.25) * t * t * (3.0 - 2.0 * t)

    site.grade(
        sh.box(10, -4.1, 19, 2.05),
        threshing_bank,
        5.6,
        0.15,
        level=5,
    )
    site.grade(sh.box(-10, 0, -6, 3.5), 0.35, 2.9, 0.1, level=5)
    site.grade(sh.box(-1.5, -6.1, 11, -1.96), -8.63, 2.12, 0.35, cut=True, level=9)
    # The DEM lies below the brick skin. Bring the invisible subgrade under
    # the last tread up to the measured crossfall while leaving the paving alone.
    site.exclusion = sh.union_all([site.lanes.buffer(0.2), site.rail])
    site.grade(
        sh.box(-1.3, -7.9, 1.3, -6.9),
        lambda u, v: -8.34 + 0.072 * u,
        1.74,
        0.34,
        level=12,
    )
    z = -0.011

    # Abutment buried into the bank with dressed corners and a projecting coping.
    def masonry(u, v, w, d, h):
        block(f, u, v, w - 0.10, d - 0.10, h - 0.14, h + 10.5, "907c67")
        block(f, u, v, w, d, h, 0.145, "c4ad88")
        for i in range(math.ceil(w / 2.5) + 1):
            x = u + (w - 0.31) * (i / math.ceil(w / 2.5) - 0.5)
            block(f, x, v - d / 2, 0.24, 0.17, h - 0.12, h + 10.1, "a18a72")
        for i in range(1, 5):
            block(f, u, v - d / 2, w - 0.06, 0.095, h - i * 1.86, 0.095, "b7a086")

    masonry(4.67, -1.09, 11.84, 2.22, z)
    masonry(-0.10, -3.10, 2.2, 1.8, z)
    masonry(9.63, -4.01, 1.92, 3.70, z - 4.08)
    masonry(-0.10, -4.96, 2.2, 1.92, z - 8.16)
    block(f, -0.1, -6.48, 2.2, 1.14, z - 8.16, 1.3, SLAB)
    # Return the retaining wall along the bank and guard the exposed edge.
    for i in range(3):
        v = -3.07 - i * 1.67
        block(f, -1.29, v, 0.26, 1.67, z - 2.48 * i, 10.3 - 2.48 * i, "9b836e")
        block(f, -1.29, v, 0.31, 1.67, z + 0.072 - 2.48 * i, 0.12, "cebc9a")
    for i in range(4):
        block(f, -1.29, -3.84, 0.30, 0.42, z - 0.1 - 2.02 * i, 1.98, "87715d")
    rail(f, -1.13, -3.92, -2.1, z, z)
    rail(f, 10.52, -5.79, -2.14, z - 4.08, z - 4.08)
    for x, y, sign, h in [(1.0, -3.1, 1, z), (8.67, -4.96, -1, z - 4.08)]:
        run = f.sub(x, y, h, -sign * math.pi / 2)
        stone_flight(site, run)
        for i in range(24):
            v = (i + 0.5) * 0.28 + (0.95 if i >= 12 else 0)
            high = -0.17 * (i + 1) - 0.28
            block(run, 0, v, 1.69, 0.28, high, h + high + 10.5, "947e69")
        block(run, 0, 3.835, 1.69, 0.95, -2.24, h + 8.25, "927962")
    for x, y, X, h in [
        (-1.13, -3.93, 0.94, z),
        (8.74, -5.79, 10.52, z - 4.08),
        (8.74, -2.27, 10.52, z - 4.08),
        (1.06, -2.13, 10.52, z),
    ]:
        rail(f.sub(x, y, 0, -math.pi / 2), 0, 0, X - x, h, h)
    # Butter the joints right up to the arris. A deep open slot used to
    # expose a nearly black underside, then a sunlit lip as the eye rose.
    # Each dressed stone now curves back a few mm to a shared bed of lime.
    rng = np.random.default_rng(13868)

    def facing(frame, length, top, bottom):
        bed = -0.047
        frame.b(
            length / 2, bed + 0.037, (top + bottom) / 2, length, 0.074,
            top - bottom, "907f6c",
        )
        j = 0
        while top > bottom:
            dz = min(rng.uniform(0.19, 0.35), top - bottom)
            if top - bottom - dz < 0.095:
                dz = top - bottom
            x = 0
            while x < length - 0.01:
                width = rng.uniform(0.42, 0.83)
                if j % 2 and x == 0:
                    width *= 0.53
                if x + width > length - 0.18:
                    width = length - x
                tone = str(
                    rng.choice(["ab967b", "ae987e", "b2a18a", "bba38a", "a89580"])
                )
                relief = rng.uniform(0.003, 0.005)
                rim = min(0.022, dz * 0.24, width * 0.18)
                rings = []
                for inset, y in [(0.002, bed + 0.002), (rim, bed - relief)]:
                    rings.append([
                        (x + inset, y, top - dz + inset),
                        (x + width - inset, y, top - dz + inset),
                        (x + width - inset, y, top - inset),
                        (x + inset, y, top - inset),
                    ])
                outer, inner = rings
                frame.q(*inner, tone)
                for k, value in enumerate((0.96, 0.91, 0.95, 1.00)):
                    frame.q(
                        outer[k - 1], outer[k], inner[k], inner[k - 1],
                        mesh.shade(tone, value),
                    )
                x += width
            j += 1
            top -= dz

    facing(f.sub(-1.14, -3.95), 2.06, -0.17, -8.4)
    facing(f.sub(-1.15, -2.15, 0, -math.pi / 2), 1.79, -0.17, -8.4)
    facing(f.sub(1.04, -2.15), 9.46, -0.17, -4.15)
    facing(f.sub(8.73, -5.81), 1.75, -4.26, -8.6)
    # Courses on the inner spine follow the upper stair's soffit.
    block(f, 4.855, -3.93, 7.66, 0.09, -4.42, 4.15, "776b5b")
    # Build outwards from the high abutment, under each tread. Reversing
    # the interval would put the lining above the stairs, in empty space.
    # The mortar fills the whole riser pitch with no slit between courses.
    spine = f.sub(1.06, -3.984)
    for j in range(1, 25):
        length = 0.28 * j + (0.95 if j >= 12 else 0) - 0.08
        top = z - 0.17 * j - 0.06
        facing(spine, length, top, top - 0.17)
    facing(spine, 7.59, z - 0.17 * 25 - 0.06, -8.39)
    for i in range(24):
        u = 8.67 - (i + 0.5) * 0.28 - (0.95 if i >= 12 else 0)
        high = -4.09 - (i + 1) * 0.17
        facing(f.sub(u - 0.135, -5.805), 0.27, high - 0.49, -8.5)
    # Small cliff plants grow from projecting stone shelves, away from feet.
    for x, y, h in [
        (-1.31, -4.66, -2.43),
        (-1.32, -6.16, -4.91),
        (9.67, -5.87, -5.97),
        (9.32, -5.87, -5.97),
    ]:
        block(f, x, y, 0.35, 0.26, h, 0.14, "968165")
        for _ in range(9):
            a = rng.uniform(-0.125, 0.125)
            b = rng.uniform(-0.09, 0.08)
            r = rng.uniform(0.14, 0.33)
            root = (x + a, y + b, h - 0.01)
            tip = (x + a * 2, y + b - 0.09, h + r)
            leaf = (x + a * 1.7, y + b - 0.04, h + 0.65 * r)
            for direction in (-1, 1):
                colour = str(rng.choice(["9cbd5f", "658451", "799948", "abcd64"]))
                edge = (leaf[0] + 0.045 * direction, leaf[1] - 0.025, leaf[2] - 0.024)
                f.q(root, edge, tip, leaf, colour)
            if r > 0.29:
                f.rod(tip, (tip[0], tip[1], tip[2] + 0.065), 0.027, "efd18d", n=6)

    site.stats["steps"] += 48
    site.stats["paving"] += 1


def house(site, front, rear):
    f = site.f
    h = site.house
    k = site.id
    p = h["位置"]
    n = p["门前台阶"]
    memo = ""
    slabs = [o for o in h["外面的东西"] if o["东西"] == "铺地"]
    footprints = [sh.box(*o["范围"]) for o in h["体量"] if o["底"] < 0.5]
    floor = sh.union_all(footprints)
    if k in range(2148, 2157):
        overwater(site)
        return "水屋保留原地，木道按地块；岸接另核"
    if k == 13059:
        site.grade(sh.box(1.74, -3.65, 3.6, -2.01), -0.91)
        return "壳中已有五级木阶"
    if not floor.is_empty:
        blend = 10.5 if k in (13167, 16689, 16574, 13114, 13866, 13867, 13868) else 3.35
        site.grade(floor, -0.101, blend, 0.65)
    if k == 13868:
        granary(site)
        return "高差8.16米，改为四跑折返石阶，保留底部通行步道"
    if k in front:
        site.grade(sh.box(-2.8, -0.15, 2.8, 2.6), -0.107, 1.9, 0.46, level=3)
        approach(site, front[k])
        return "站前专用台阶"
    if k in rear:
        station(site, rear[k])
        n = 0
        memo = "站前、月台按小站专表"
    if k == 16644:
        # 0.51 m separates the facade and outer sidewalk edge. Run the
        # six treads alongside the wall on a 1.15 m deep projecting stoop.
        block(f, 0, -0.64, 1.38, 1.2, -0.011, 1.35, SLAB)
        flight(
            f.sub(-0.69, -0.64, -0.011, math.pi / 2), 1.89, 1.2, -1.02, 6, rails=False
        )
        rail(f.sub(-0.69, -0.64, -0.011, math.pi / 2), -0.53, 0, 1.89, 0, -1.02)
        rail(f, 0.63, -1.18, -0.08, -0.011, -0.011)
        block(f, -3.02, -0.64, 0.88, 1.2, -1.031, 0.39, EDGE)
        site.grade(sh.box(-3.56, -1.26, -2.68, -0.24), -1.13, 1.33, 0.1, level=7)
        site.stats["steps"] += 6
        return "临人行道的六级台阶沿墙转向左侧，落地到人行道"
    if k in (1972, 1975):
        # The published workshop tracks continue through these openings.
        # Build a recessed concrete sill, leaving the railheads visible.
        for door in h["里面"][0]["门"]:
            if not door.get("大门"):
                continue
            a, b = door["在"], door["中"]
            if door["面"] == "E":
                block(
                    f, a + 1.49, b, 3.0, 4.16, -0.024, 3.62 if k == 1972 else 1.48, EDGE
                )
            elif k == 1972:
                block(f, b, -0.59, 2.66, 1.16, -0.011, 1.86, EDGE)
        memo = "检修库原铁轨下补齐道口基础"
    if k == 13349:
        slabs = [{"范围": [-1.1, -0.18, 1.1, 0.9], "料": "slab"}]
    front_done = False
    for slab in sorted(slabs, key=lambda o: o["范围"][1]):
        a, b, c, d = slab["范围"]
        if k in rear:
            if b > 0:
                continue
            b = -3.88 if k not in (1942, 1950) else -2.50
        width = c - a
        mat = "ab9270" if slab["料"] == "earth" else SLAB
        g = (
            sh.box(a, b, c, d)
            .difference(floor)
            .difference(site.road)
            .difference(site.rail)
        )
        if n and not front_done:
            w = min(3.3, width)
            run = 0.316 * n
            middle = (a + c) * 0.5
            # Keep the authored count. Recess into the landing instead of
            # letting the bottom tread collide with the existing pavement.
            found = False
            for trialwidth in (w, min(w, 1.5)):
                for pullback in np.arange(0, max(0.05, -b - 0.51), 0.08):
                    start = b + pullback
                    trial = sh.box(
                        middle - trialwidth / 2,
                        start - run,
                        middle + trialwidth / 2,
                        start,
                    )
                    if (
                        trial.intersection(site.exclusion).area > 0.012
                        or trial.intersection(floor).area > 0.015
                    ):
                        continue
                    found = True
                    w = trialwidth
                    if pullback:
                        g = g.difference(
                            sh.box(
                                middle - w / 2 - 0.04,
                                start - run,
                                middle + w / 2 + 0.04,
                                start + 0.005,
                            )
                        )
                        memo += f" 台阶向门内收{pullback:.2f}米"
                    b = start
                    break
                if found:
                    break
        # Footway polygons commonly reach right into the house. Preserve
        # their footprint and all road elevations, cap just the last metres.
        overpath = not front_done and n and not found and k != 16644
        if overpath:
            cap = (
                sh.box(a, b, c, d)
                .difference(floor)
                .difference(site.lanes)
                .difference(site.rail)
            )
            w = min(width, 2.12)
            steps = sh.box(middle - w / 2, b - run, middle + w / 2, b)
            if not steps.intersects(site.lanes) and not steps.intersects(site.rail):
                paved(f, cap, -0.011, mat, spacing=0.93)
                flight(
                    f.sub(middle, b, -0.011, math.pi),
                    run,
                    w,
                    -n * 0.17,
                    n,
                    rails=n >= 4,
                )
                front_done = True
                memo += " 红砖步道末端按原级数铺阶"
                site.stats["steps"] += n
                site.stats["overpath"] += 1
                if not g.is_empty:
                    site.grade(
                        g,
                        -0.099,
                        11.5 if k in (16689, 13167, 16574) else 2.6,
                        0.72,
                        level=2,
                    )
                site.stats["paving"] += 1
                continue
        paved(f, g, -0.011, mat, spacing=0.93 if g.area < 160 else 1.47)
        site.stats["paving"] += 1
        if g.is_empty:
            memo += " 原铺地与道路或建筑重合"
            continue
        site.grade(
            g, -0.099, 11.5 if k in (16689, 13167, 16574) else 2.6, 0.72, level=2
        )
        if n and not front_done:
            steps = sh.box(middle - w / 2, b - run, middle + w / 2, b)
            if steps.intersection(site.exclusion).area > 0.02:
                # Shorten the paved landing, never move the road edge.
                memo += " 楼梯与路面相交待复核"
                site.stats["clash"] += 1
                continue
            front_done = True
            flight(
                f.sub(middle, b, -0.011, math.pi), run, w, -n * 0.17, n, rails=n >= 4
            )
            site.grade(
                sh.box(middle - w / 2, b - run - 0.9, middle + w / 2, b),
                lambda u, v, b=b: -0.23 - 0.17 * np.clip((b - v) / 0.316, 0, n),
                1.88,
                0.57,
                level=4,
            )
            site.stats["steps"] += n
        elif p.get("门前", "").startswith("门口"):
            site.grade(sh.box(a, -3, c, 0), -0.079, 2.42, 0.89, level=3)
    if not slabs and p.get("门前", "").startswith("门口"):
        for door in h["里面"][0]["门"]:
            if door.get("大门") and door.get("面") == "S":
                x = door["中"]
                w = door["宽"] / 2 + 0.4
                site.grade(
                    sh.box(x - w, door["在"] - 3, x + w, door["在"]),
                    -0.069,
                    2.6,
                    0.91,
                    level=3,
                )
    return memo


def bake(D):
    root = D / "城外/房子"
    houses = {
        s["编号"]: s
        for rel in ("散屋", "三间小车坊")
        for s in read(root / rel / "大房子.json")
    }
    front = {f["进站口"]: f for f in read(root / "散屋/站前台阶.json")["站"]}
    rear = {f["id"]: f for f in read(root / "散屋/小站到月台.json")["站"]}
    assert len(houses) == 546 and len(front) == 7 and len(rear) == 11
    site = Survey(D)
    OUT.mkdir(parents=True, exist_ok=True)
    DOC.mkdir(parents=True, exist_ok=True)
    streams = {}
    with (OUT / "ground.bin.tmp").open("wb") as fp:
        for k, h in sorted(houses.items()):
            f = frame(h)
            site.setup(f, h)
            mesh.groups.clear()
            notes = house(site, front, rear)
            site.logs.append(
                [k, h["名字"], f.x, f.y, f.h, h["位置"]["门前台阶"], notes]
            )
            if mesh.groups:
                streams[k] = [fp.tell(), *cape.emit(fp, mesh.groups)]
    site.dump()
    station_footings.apply(write=True, stations=rear)
    (OUT / "ground.bin.tmp").replace(OUT / "ground.bin")
    (OUT / "ground.json").write_text(
        json.dumps(
            {"streams": streams, "lifts": site.lifts, "stone_flights": site.stone_flights},
            separators=(",", ":"),
        ),
        encoding="utf8",
    )
    print(len(streams), site.stats)


if __name__ == "__main__":
    bake(Path(sys.argv[1]))
