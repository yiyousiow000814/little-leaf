"""Reconstruct #740 refuge decks. Run from checkout, passing the survey.gd CSV directory."""

import csv
import json
import math
import subprocess as sp
import sys
import zlib
from pathlib import Path

import numpy as np
import shapely as sh

HERE = Path("game/terrain/trainbridges")
DOC = Path("docs/design/godot3d/homes/rail38/rescue")
DRAFT = "3a768287"


def src(f):
    return json.loads(
        sp.check_output(
            ["git", "-c", "gc.auto=0", "show", DRAFT + ":docs/design/world/codex/" + f]
        )
    )


def amend(a, n, base):
    # Clip only material above the inclined station slab and its rear parapet.
    area = np.loadtxt(base / "53.csv", delimiter=",", skiprows=1)
    out = []
    for x, z, y, lift in area:
        v = np.array([x, z]) - a[0, :2]
        t = v @ [n[0, 1], -n[0, 0]]
        d = v @ n[0]
        if t < -1 or t > 24 or d < 0 or d >= 11:
            continue
        target = np.interp(t, [0.0, 8.0, 16.0, 24.0], a[:4, 2]) - 0.34
        ramp = max(0.0, d - 7.3) / 3.7
        k = ramp * ramp * (3 - 2 * ramp)
        if y > target + 0.003:
            new = target + (y - target) * k
            out.append(
                [int(x), int(z), round(y, 5), round(new, 5), round(lift + new - y, 6)]
            )
    write("grade", ["x", "z", "ground_before", "ground_after", "residual"], out)
    return out


def write(stem, cols, rows):
    with (DOC / (stem + ".csv")).open("w", encoding="utf8", newline="") as f:
        tab = csv.writer(f, lineterminator="\n")
        tab.writerow(cols)
        tab.writerows(rows)


def mesh(i, a, n, s, plot, steps):
    # Partition at each surveyed chainage so the stone crown follows every slope.
    from shapely.ops import split

    line = sh.LineString(a[:, :2])
    start, count, rise = steps

    def pos(t, d, h=0.0):
        u, v, y, nx, nz = [np.interp(t, s, r) for r in np.column_stack([a, n]).T]
        return np.array([u + d * nx, v + d * nz, y + h])

    def V(x):
        g = sh.Point(x)
        t = line.project(g)
        return np.r_[x[:2], np.interp(t, s, a[:, 2])]

    def uv(p):
        g = sh.Point(p[:2])
        return [line.project(g), line.distance(g)]

    verts = []

    def tri(k, *p):
        for v in p:
            verts.append([*v[[0, 2, 1]], *uv(v), k])

    def quad(k, p, q, r, v):
        tri(k, p, q, r)
        tri(k, p, r, v)

    def railing(p, q):
        z = np.array([0.0, 0.0, 1.0])

        def beam(u, v, r, h):
            d = v - u
            n = np.array([-d[1], d[0], 0.0])
            n *= r / np.linalg.norm(n)
            corners = [u - n, u + n, v + n, v - n]
            for j, t in enumerate(corners):
                f = corners[j - 1]
                quad(3, f, t, t + h * z, f + h * z)
            quad(3, *[t + h * z for t in corners])
            quad(3, *corners[::-1])

        length = np.linalg.norm(p - q)
        tang = (q - p) / length
        for h in [0.33, 0.68, 1.02]:
            beam(p + z * h, q + z * h, 0.029, 0.05)
        for t in np.linspace(0.048, length - 0.048, 1 + math.ceil(length / 2.1)):
            w = p + t * tang
            beam(w - 0.037 * tang - 0.03 * z, w + 0.037 * tang - 0.03 * z, 0.037, 1.089)

    # Remove generalized rail-side segments and replace by exact boundary.
    ring = np.array(plot.exterior.coords[:-1])
    head = int(np.argmin(np.linalg.norm(ring - a[0, :2], axis=1)))
    ring = np.roll(ring, -head, axis=0)
    tail = int(np.argmin(np.linalg.norm(ring - a[-1, :2], axis=1)))
    if line.distance(sh.Point(ring[1])) < 0.35:
        ring = np.concatenate((ring[:1], ring[:0:-1]))
        tail = len(ring) - tail
    poly = sh.Polygon(np.vstack([ring[:tail], a[:0:-1, :2]]))
    assert poly.is_valid and abs(poly.area - plot.area) < 4
    polys = [poly]
    for t in np.r_[s[1:-1], start - 0.96, start + 0.96]:
        blade = sh.LineString([pos(t, d)[:2] for d in [-1.0, 9.0]])
        polys = [g for sub in polys for g in split(sub, blade).geoms if g.area > 1e-6]
    for sub in polys:
        for piece in sh.constrained_delaunay_triangles(sub).geoms:
            pts = [V(x) for x in list(piece.exterior.coords)[:3]]
            tri(1, *pts)
        for l, r in zip(sub.exterior.coords, list(sub.exterior.coords)[1:]):
            p, q = V(l), V(r)
            mid = sh.Point(((p + q) * 0.5)[:2])
            if poly.boundary.distance(mid) > 0.00001:
                continue
            down = np.array([0.0, 0.0, 2.25])
            quad(2, p, q, q - down, p - down)
            if (
                line.distance(mid) > 5.6
                and abs(line.project(mid) - start) > 0.95
                and np.linalg.norm(p - q) > 0.18
            ):
                # handrails just behind original lamp row
                railing(p, q)
    run = 0.30
    for k in range(1, count + 1):
        left = 6.19 + (k - 1) * run
        right = left + run
        a0, b0, c0, d0 = [
            pos(start + t, d, -k * rise)
            for t, d in [(-1.0, left), (1.0, left), (1.0, right), (-1.0, right)]
        ]
        quad(4, a0, b0, c0, d0)
        up = np.array([0.0, 0.0, rise])
        quad(2, a0, b0, b0 + up, a0 + up)
        for p, q in [(a0, d0), (b0, c0)]:
            quad(2, p, q, q - down, p - down)
        if k == count:
            quad(2, c0, d0, d0 - down, c0 - down)
    for side in [-0.94, 0.94]:
        railing(
            pos(start + side, 6.23),
            pos(start + side, 6.19 + run * count, -rise * count),
        )
    return np.array(verts, "<f4").tobytes()


def main():
    base = Path(sys.argv[1])
    bank = bytearray()
    fixtures = []
    sites = []
    survey = []
    index = json.loads(Path("game/terrain/outland/index.json").read_bytes())["anchors"]
    for q, loc, side, steps in zip(
        src("共用/火车加宽/月台边.json")["月台边"][-5:],
        ["J4", "K4", "K5", "K5", "K6"],
        [1, 1, 1, -1, -1],
        [
            [54.0, 11, 0.172],
            [52.0, 8, 0.17],
            [54.0, 6, 0.17],
            [60.0, 7, 0.175],
            [54.0, 16, 0.17],
        ],
        strict=True,
    ):
        i = q["月台"]
        a = np.array(q["边"])
        a = a[np.r_[True, np.diff(a[:, :2], axis=0).any(1)]]
        d = np.gradient(a[:, :2], axis=0)
        n = side * d[:, ::-1] * [-1, 1] / np.linalg.norm(d, axis=1)[:, None]
        line = sh.LineString(a[:, :2])
        s = np.r_[0, np.linalg.norm(np.diff(a[:, :2], axis=0), axis=1).cumsum()]
        canopies = {}
        things = []
        paths = "城外/格子/" + loc + "/"
        features = src(paths + "地块.geojson")["features"]
        plot = next(
            sh.geometry.shape(f["geometry"])
            for f in features
            if f["properties"]["kind"] == "platform"
            and sh.geometry.shape(f["geometry"]).distance(line) < 0.01
        )
        raw = mesh(i, a, n, s, plot, steps)
        block = zlib.compress(raw, 8)
        rear = [len(bank), len(block), len(raw)]
        bank.extend(block)

        for name in ["房子", "小物件"]:
            for f in src(paths + name + ".geojson")["features"]:
                g = sh.geometry.shape(f["geometry"])
                kind = f["properties"]["kind"]
                if line.distance(g) > 6.2 or kind not in ("canopy", "lamp", "sospole"):
                    continue
                p = g.centroid
                run = line.project(p)
                h = np.interp(run, s, a[:, 2])
                if kind == "canopy":
                    key = str(f["properties"]["id"])
                    old = index[key][1]
                    # Keep the overhangs of adjacent shelters from co-planar shimmer.
                    if canopies and abs(list(canopies.values())[-1][1] - h) < 0.05:
                        h += 0.122
                    canopies[key] = [old, round(h, 4)]
                else:
                    things.append([round(p.x, 3), round(p.y, 3), round(h, 4)])
                fixtures.append([i, kind, round(p.x, 3), round(p.y, 3), round(h, 4)])
        if i == 53:
            cut = amend(a, n, base)
        sites.append(
            [
                i,
                a.tolist(),
                n.round(7).tolist(),
                s.round(5).tolist(),
                rear,
                steps,
                canopies,
                things,
            ]
        )
        survey.append(
            [
                i,
                len(q["边"]),
                len(a),
                round(line.length, 3),
                len(canopies),
                len(things),
                *steps,
            ]
        )
    (HERE / "rescue.bin").write_bytes(bank)
    (HERE / "refuge53.json").write_text(
        json.dumps([[x, z, h] for x, z, _, _, h in cut], separators=(",", ":")) + "\n"
    )
    write(
        "sites",
        [
            "id",
            "source",
            "unique",
            "length",
            "shelters",
            "fixtures",
            "stair_at",
            "steps",
            "rise",
        ],
        survey,
    )
    write("fixtures", ["id", "kind", "x", "z", "alt"], fixtures)
    (HERE / "rescue.json").write_text(
        json.dumps(sites, separators=(",", ":")) + "\n", encoding="utf8"
    )


if __name__ == "__main__":
    main()
