"""One terrace garage grown out of a house above the street, and a street after snow clearing (heated / swept / left alone)."""

import itertools
import json
import shutil
import tempfile
from contextlib import contextmanager
from math import atan2, hypot, pi, sin
from pathlib import Path

import numpy as np
import shapely as sh
import snow_parking
import streets as st

# Adapted from #740 99704103, 雪山村庄/停车/参考程序/garage.py
from mesh import Frame, shade

RED = "7b2b33"
DARK = "3d2b26"
STONE = "a7a29b"
CREAM = "e2d6b6"
DECK = "8a6148"
SNOW = "f1f5f9"


class L:  # n = along the street (uphill), v = into the slope
    def __init__(s, g):
        s.o = np.array(g["原点"])
        s.N = np.array(g["沿街"])
        s.V = np.array(g["往里"])

    def q(s, n, v):
        return tuple(s.o + s.N * n + s.V * v)

    def poly(s, *p):
        return sh.Polygon([s.q(*k) for k in p])


def rect(l, n0, n1, v0, v1):
    return l.poly((n0, v0), (n1, v0), (n1, v1), (n0, v1))


def box(fr, l, n0, n1, v0, v1, lo, hi, col, solid=True, under=True):
    A = [(*l.q(n, v), lo) for n, v in ((n0, v0), (n1, v0), (n1, v1), (n0, v1))]
    B = [(x, y, hi) for x, y, _ in A]
    fr.q(*B, col, solid)
    if under:
        fr.q(*A[::-1], col)
    for j in range(4):
        fr.q(A[j - 1], A[j], B[j], B[j - 1], col, solid)


def ground(t, g):
    """bank beside the garage: from the pavement at most 1:1.4"""
    l = L(g)
    R = rect(l, -3.7, 10.5, -0.5, 13)
    x0, y0 = t.bounds[:2]
    a, b, c, d = R.union(rect(l, -19.5, -8, -0.5, 11)).bounds
    Y, X = np.mgrid[int(b - y0) : int(d - y0) + 2, int(a - x0) : int(c - x0) + 2]
    P = sh.points(X + x0, Y + y0)
    pv = sh.union_all([q.buffer(0) for p, q in t.paves if q.distance(R) < 16])
    ho = sh.union_all([q for p, q in t._rows("房子") if q.distance(R) < 16])
    m = sh.contains(R, P) & (sh.distance(pv, P) > 0) & (sh.distance(ho, P) > 0.0)
    e = sh.get_coordinates(sh.get_point(sh.shortest_line(P.ravel(), pv), 1))
    h = (
        t.road(*e.T).reshape(X.shape)
        + 0.12
        + np.maximum(sh.distance(pv, P) - 0.3, 0) / 1.4
    )
    ways = sh.union_all(
        [
            sh.LineString([k[:2] for k in r["线形"]]).buffer(r["宽"] / 2 + 0.9)
            for r in __import__("json").loads((t._dir / "道路高度.json").read_bytes())[
                "道路"
            ]
            if r["种类"] in ("path", "steps") and len(r["线形"]) > 1
        ]
    )
    R2 = rect(l, -19.5, -8, -0.5, 11)
    m |= sh.contains(R2, P) & (sh.distance(pv, P) > 0) & (sh.distance(ways, P) > 0)
    B = t._bed[Y, X]
    S = t._surface[Y, X]
    n = np.where(m, np.minimum(B, h), B)
    t._bed[Y, X] = n
    t._surface[Y, X] = np.where(S == B, n, S)


def windows(l, n, v, z, w, h, side):
    """framed four-pane window; side -1 faces the street, 's' faces downhill (n smaller)"""
    k = Frame(key="Timber")
    g = Frame(key="Windows")

    def b(f, a, c, lo, hi, out, col):
        if side == "s":
            box(f, l, v - out, v, n + a, n + c, lo, hi, col, False)
        else:
            box(f, l, n + a, n + c, v - out, v, lo, hi, col, False)

    b(k, -w / 2 - 0.12, w / 2 + 0.12, z - h / 2 - 0.12, z + h / 2 + 0.12, 0.05, CREAM)
    b(g, -w / 2, w / 2, z - h / 2, z + h / 2, 0.065, "a9c9cc")
    b(k, -0.03, 0.03, z - h / 2, z + h / 2, 0.085, CREAM)
    b(k, -w / 2, w / 2, z - 0.03, z + 0.03, 0.085, CREAM)
    b(k, -w / 2 - 0.2, w / 2 + 0.2, z - h / 2 - 0.2, z - h / 2 - 0.1, 0.14, CREAM)
    b(
        Frame(key="Kerb"),
        -w / 2 - 0.18,
        w / 2 + 0.18,
        z - h / 2 - 0.1,
        z - h / 2 - 0.05,
        0.13,
        SNOW,
    )


def garage(t, P, g):
    l = L(g)
    z, top = g["地面"], g["露台"]
    n0, n1 = g["宽从到"]
    v0, v1 = g["深从到"]
    T = 0.3
    s = Frame(key="Stone")
    w = Frame(key="Timber")
    c = Frame(key="Kerb")
    mid = z + 2.95
    a, b = g["门从到"]
    lin = z + 2.45
    lo = z - 1.6
    # stone storey
    box(s, l, n0, n0 + T, v0, v1, lo, mid, STONE)
    box(s, l, n1 - T, n1, v0, v1, lo, mid, STONE)
    box(s, l, n0 + T, n1 - T, v1 - 0.25, v1, lo, mid, STONE)
    box(s, l, n0, a, v0, v0 + T, lo, mid, STONE)
    box(s, l, b, n1, v0, v0 + T, lo, mid, STONE)
    box(s, l, a, b, v0, v0 + T, lin + 0.32, mid, STONE)
    box(
        w, l, a - 0.35, b + 0.35, v0 - 0.06, v0 + T, lin, lin + 0.32, DARK
    )  # one long beam, no post in the opening
    for p, q in ((a - 0.12, a), (b, b + 0.12)):
        box(w, l, p, q, v0 - 0.05, v0 + 0.1, z - 0.05, lin, DARK)
    # the sectional door is pushed up: lowest panel shows under the beam, the rest lies below the ceiling
    for i in range(5):
        box(
            w,
            l,
            a + 0.02,
            b - 0.02,
            v0 + 0.34 + i * 0.56,
            v0 + 0.34 + i * 0.56 + 0.53,
            lin + 0.03,
            lin + 0.10,
            shade(DECK, 0.9 + 0.06 * (i % 2)),
        )
    box(w, l, a + 0.02, b - 0.02, v0 + 0.2, v0 + 0.27, lin, lin + 0.12, DECK)
    box(
        Frame(key="Iron"),
        l,
        (a + b) / 2 - 0.12,
        (a + b) / 2 + 0.12,
        v0 + 0.15,
        v0 + 0.2,
        lin + 0.03,
        lin + 0.08,
        "2d3136",
    )
    box(w, l, n0, n1, v0, v1, mid - 0.12, mid, "5a4336")  # ceiling
    lamp = Frame(key="PorchLight")
    for n in (n0 + 1.7, n1 - 1.7):
        box(
            lamp,
            l,
            n - 0.3,
            n + 0.3,
            v0 + 3.6,
            v0 + 3.8,
            mid - 0.2,
            mid - 0.13,
            "ffe2ae",
            False,
        )
    # timber storey: the same red boards, dark corner posts and floor beam as the house
    fl = top - 0.26
    box(w, l, n0 + 0.05, n1 - 0.05, v0 + 0.05, v1, mid, fl, RED)
    for n in np.arange(n0 + 0.05, n1 - 0.04, 0.2):
        box(
            w,
            l,
            n - 0.012,
            n + 0.012,
            v0 + 0.022,
            v0 + 0.06,
            mid + 0.1,
            fl,
            shade(RED, 0.8),
            False,
        )
    for v in np.arange(v0 + 0.05, v1, 0.2):
        box(
            w,
            l,
            n0 + 0.022,
            n0 + 0.06,
            v - 0.012,
            v + 0.012,
            mid + 0.1,
            fl,
            shade(RED, 0.8),
            False,
        )
        box(
            w,
            l,
            n1 - 0.06,
            n1 - 0.022,
            v - 0.012,
            v + 0.012,
            mid + 0.1,
            fl,
            shade(RED, 0.8),
            False,
        )
    for n in (n0, n1 - 0.2):
        box(w, l, n, n + 0.2, v0, v0 + 0.2, mid, fl, DARK)
    box(w, l, n0 - 0.04, n1 + 0.04, v0 - 0.04, v1, mid - 0.02, mid + 0.16, DARK)
    m = (mid + fl) / 2 + 0.12
    for k in np.linspace(n0 + 1.3, n1 - 1.3, 3):
        windows(l, k, v0 + 0.05, m, 1.0, 1.0, -1)
    windows(l, (v0 + v1) / 2, n0 + 0.05, m, 1.0, 1.0, "s")
    # terrace: boards, dark edge, snow left along the rim
    o = 0.22
    box(w, l, n0 - o, n1 + 0.02, v0 - o, v1, fl, top - 0.05, DARK)
    e = g.get("接门廊")
    gl = g.get("走廊")
    # Butt the two floor sections against one another. The stair landing
    # starts 30 cm beyond the facade; bridge that last span to the porch.
    parts = [
        (n0 - o, n1 + 0.02, v0 - o, v1),
        (gl[0], n0 - o, gl[2], gl[3]),
        (e[0], e[1], e[2], 10.535),
        (e[1], 3.307, 9.11, 10.535),
    ]
    for i, (p, q, r_, u) in enumerate(parts):
        if i:
            box(w, l, p, q, r_, u, top - 0.26, top - 0.05, DARK)
        k = p
        j = 0
        while k < q - 0.01:
            h = min(k + 0.19, q)
            box(
                w,
                l,
                k,
                h - 0.012,
                r_,
                u,
                top - 0.05,
                top,
                shade(DECK, (0.96, 1.05, 1.0, 0.92, 1.07)[j % 5]),
                True,
                False,
            )
            k = h
            j += 1
    # A loose pair of skis and their poles rest in a wall rack on the
    # south passage. Keep the whole stair clear of gear and posts.
    for i in range(2):
        n = -5.92 + 0.17 * i
        hue = ("4d777d", "bb5334")[i]
        box(w, l, n - 0.069, n + 0.069, 7.48, 7.565, top + 0.02, top + 1.76, hue, False)
        for zoff in (0.56, 0.97, 1.34):
            box(
                w,
                l,
                n - 0.07,
                n + 0.07,
                7.452,
                7.485,
                top + zoff,
                top + zoff + 0.045,
                CREAM,
                False,
            )
        w.rod(
            (*l.q(n, 7.512), top + 1.744), (*l.q(n, 7.40), top + 1.864), 0.065, hue, n=8
        )
        w.rod(
            (*l.q(n + 0.42, 7.38), top),
            (*l.q(n + 0.42, 7.52), top + 1.31),
            0.021,
            DARK,
            n=6,
        )
        w.rod(
            (*l.q(n + 0.42, 7.52), top + 1.31),
            (*l.q(n + 0.42, 7.54), top + 1.45),
            0.036,
            CREAM,
            n=6,
        )
    box(w, l, -6.18, -5.12, 7.407, 7.71, top + 0.04, top + 0.20, DARK, False)
    for k in np.arange(n0 + 0.2, n1, 0.78):
        box(
            w,
            l,
            k - 0.06,
            k + 0.06,
            v0 - o - 0.2,
            v0 - o + 0.02,
            fl + 0.02,
            fl + 0.16,
            DARK,
        )
    if gl:
        p, q, r_, u = gl
        for n in (p + 0.12, (p + q) / 2):
            x, y = l.q(n, r_ + 0.12)
            zz = float(t.ground(x, y))
            box(
                w,
                l,
                n - 0.09,
                n + 0.09,
                r_ + 0.03,
                r_ + 0.21,
                zz - 0.4,
                top - 0.26,
                DARK,
            )
            w.rod(
                (x, y, top - 1.2), (*l.q(n + 0.75, r_ + 0.12), top - 0.24), 0.06, DARK
            )
    rng = np.random.default_rng(5)

    def drift(p0, p1, d, h0):  # snow pushed to the rim, uneven
        p0, p1 = np.array(p0, float), np.array(p1, float)
        LL = hypot(*(p1 - p0))
        m_ = max(4, int(LL / 0.3))
        f = np.linspace(0, 1, m_ + 1)
        dn = np.array(d, float)
        wd = (
            0.32 + 0.14 * np.sin(f * LL * 1.7 + 1) + 0.1 * rng.random(m_ + 1)
        ) * np.minimum(1, np.minimum(f, 1 - f) * 8 + 0.15)
        h = (
            h0
            * (0.75 + 0.35 * np.sin(f * LL * 1.1) + 0.2 * rng.random(m_ + 1))
            * np.minimum(1, np.minimum(f, 1 - f) * 8 + 0.1)
        )
        R = [
            [
                (*l.q(*(p0 + (p1 - p0) * f_ + dn * k * w_)), top + hh * r)
                for k, r in ((0, 0.75), (0.4, 1.0), (0.8, 0.5), (1.0, 0.0))
            ]
            for f_, w_, hh in zip(f, wd, h)
        ]
        for A, B in itertools.pairwise(R):
            for i in range(3):
                q_ = [A[i], A[i + 1], B[i + 1], B[i]]
                nrm = np.cross(np.subtract(q_[1], q_[0]), np.subtract(q_[2], q_[0]))
                c.q(*(q_ if nrm[2] > 0 else q_[::-1]), SNOW)

    drift((n0 - o, v0 - o), (n1, v0 - o), (0, 1), 0.2)
    drift((n0 - o, v0 - o), (n0 - o, gl[2] if gl else v1), (1, 0), 0.2)
    if gl:
        drift((gl[0], gl[2]), (gl[0], gl[3]), (1, 0), 0.12)
    box(
        c,
        l,
        n0 - o - 0.03,
        n1 + 0.02,
        v0 - o - 0.05,
        v0 - o + 0.1,
        fl + 0.17,
        top + 0.05,
        SNOW,
        False,
    )
    # rails, level all round
    i = 0.1
    line = [(n1 - 0.06, g["露台到"]), (n1 - 0.06, v0 - i), (n0 - i, v0 - i)]
    if gl:
        line += [
            (n0 - i, gl[2] + 0.08),
            (gl[0] + 0.08, gl[2] + 0.08),
            (gl[0] + 0.08, gl[3] - 0.05),
        ]
    else:
        line += [(n0 - i, v1)]
    import cliff_steps

    for p, q in itertools.pairwise(line):
        cliff_steps._rails(w, (*l.q(*p), top), (*l.q(*q), top))
    # floor and packed snow in front
    fl_ = Frame(key="Stone")
    box(fl_, l, n0 + T, n1 - T, v0 + 0.02, v1 - 0.25, z - 0.25, z + 0.021, "8d8c8a")
    # terrain next to the walls
    B = rect(l, n0, n1, v0, v1)
    ho = sh.union_all([q for p, q in t._rows("房子") if q.distance(B) < 4])
    pv = sh.union_all([q.buffer(0) for p, q in t.paves if q.distance(B) < 4])
    ring = (
        sh.union_all(
            [
                rect(l, n0 - 2.2, n0, v0 - 1.2, v1 + 0.5),
                rect(l, n1, n1 + 2.2, v0 - 1.2, v1 + 3),
            ]
        )
        .difference(ho)
        .difference(pv)
    )
    if P.stairs is not None:
        ring = ring.difference(P.stairs)
    for h, _, q in P.items:
        ring = ring.difference(h.union(q))
    ring = ring.buffer(-0.12).buffer(0.12)
    raw = lambda x, y: np.maximum(P.t._sample(P.raw, x, y), t.ground(x, y)) + 0.05
    tri = st._triangles(ring, 0.4)
    if len(tri):
        st._geometry("SandRoad", st._xyz(tri, raw), "eef2f7", True)
    return B


def prints(t, P, walk, z, site):
    """footprints in the snow left on the pavement, wheel marks from every drive to the street"""
    R = sh.box(*site["范围"])
    rng = np.random.default_rng(8)
    side = sh.union_all(
        [g.buffer(0) for p, g in t.paves if p["material"] == "人行道石板"]
    ).intersection(R)
    street = sh.union_all(
        [g.buffer(0) for p, g in t.paves if p["material"] == "炉火街自己的铺地"]
    ).intersection(R)
    side = side.difference(street)
    sh.prepare(side)
    feet = []
    ln = street.buffer(2.72).boundary.intersection(side.buffer(-0.1))
    for k in sh.get_parts(sh.line_merge(ln) if ln.geom_type != "LineString" else ln):
        if k.length < 4:
            continue
        for w in range(2):
            a = rng.uniform(0, 3)
            while a < k.length - 1:
                p = np.array(k.interpolate(a).coords[0])
                q = np.array(k.interpolate(min(a + 0.3, k.length)).coords[0])
                d = (q - p) / max(hypot(*(q - p)), 1e-6)
                m = np.array([-d[1], d[0]])
                i = len(feet) % 2
                feet.append(
                    (
                        p
                        + m
                        * (
                            (0.12 if i else -0.12)
                            + 0.18 * sin(a * 0.31 + w * 2)
                            + (0.28 * w - 0.14)
                        ),
                        d,
                    )
                )
                a += 0.62 + 0.05 * rng.random()
                if rng.random() < 0.01:
                    a += rng.uniform(4, 14)
    out = []
    for p, d in feet:
        m = np.array([-d[1], d[0]])
        a = np.linspace(0, 2 * pi, 9)[:-1]
        out.append(
            sh.Polygon(
                p
                + np.outer(np.cos(a) * 0.17, d)
                + np.outer(np.sin(a) * 0.07 * (1 + 0.25 * np.cos(a)), m)
            )
        )
    f = sh.union_all(out).difference(P.swept.buffer(-0.03))
    tri = st._triangles(f, 0.4)
    if len(tri):
        st._geometry(
            "SandRoad", st._xyz(tri, lambda x, y: walk(x, y) + 0.026), "8fa5bd"
        )
    cars = [
        (np.array(g.coords[0]), p)
        for p, g in t._rows("小物件")
        if p["kind"].startswith("car") and g.within(R)
    ]
    S = []
    for c, p in cars:
        a = np.array(sh.get_coordinates(sh.shortest_line(sh.Point(c), street))[1])
        L_ = hypot(*(a - c))
        if not 4 < L_ < 13:
            continue
        d = (a - c) / L_
        m = np.array([-d[1], d[0]])
        for w in (-0.82, 0.82):
            for o in (0,):
                q = [
                    c
                    + d * v
                    + m * (w + o * min(1, v / 5) + 0.06 * sin(v * 1.3 + o * 9))
                    for v in np.arange(2.2, L_ + 0.5, 0.3)
                ]
                if len(q) > 2:
                    S.append(sh.LineString(q).buffer(0.09, cap_style=2))
    for c, p in cars:  # people walk from the car door to the pavement
        a = np.array(sh.get_coordinates(sh.shortest_line(sh.Point(c), street))[1])
        L_ = hypot(*(a - c))
        if not 4 < L_ < 13:
            continue
        d = (a - c) / L_
        m = np.array([-d[1], d[0]])
        sg = rng.choice([-1, 1])
        for j, v in enumerate(np.arange(0.2, L_ - 1.0, 0.58)):
            q = (
                c
                + d * (v + 0.05 * rng.random())
                + m * (sg * (1.32 + 0.12 * sin(v * 0.9)) + (0.12 if j % 2 else -0.12))
            )
            an = np.linspace(0, 2 * pi, 9)[:-1]
            S.append(
                sh.Polygon(
                    q + np.outer(np.cos(an) * 0.17, d) + np.outer(np.sin(an) * 0.075, m)
                )
            )
    if S:
        g = (
            sh.union_all(S)
            .difference(P.swept.buffer(0.02))
            .difference(
                sh.union_all([h for p, h in t._rows("房子") if h.distance(R) < 1])
            )
        )
        pv = sh.union_all([side, street])
        sh.prepare(pv)
        tri = st._triangles(g, 0.35)
        st._geometry(
            "SandRoad",
            st._xyz(
                tri,
                lambda x, y: (
                    np.where(sh.contains(pv, sh.points(x, y)), walk(x, y), z(x, y))
                    + 0.028
                ),
            ),
            "a9bacb",
        )
    return len(feet)


@contextmanager
def stage(D):
    """Apply deltas by original IDs in a private copy. Leave the map untouched."""
    with tempfile.TemporaryDirectory(prefix="leaf_snow_") as tmp:
        root = Path(tmp)
        town = root / D.name
        site = json.loads(Path(__file__).with_name("snow_site.json").read_bytes())
        snow_parking.patch(site, D)
        shutil.copytree(D, town, ignore=shutil.ignore_patterns("*.jpg", "停车"))
        for file in (
            "新加的台阶.json",
            "小物件名称和大小.json",
            "坏掉的东西.json",
            "停车的地方/停车平台/雪山村庄.json",
            "停车的地方/还歪的车.json",
        ):
            dst = root / "共用" / file
            dst.parent.mkdir(parents=True, exist_ok=True)
            src = D.parent / "共用" / file
            if src.exists():
                shutil.copyfile(src, dst)
        for name, key in [
            ("地块", "拿掉地块"),
            ("路面", "拿掉路面"),
            ("小物件", "拿掉"),
        ]:
            path = town / "地图" / (name + ".geojson")
            rows = json.loads(path.read_bytes())
            items = rows["features"]
            remove = site[key]
            if name == "小物件":
                for idx, kind, _, _, x, y, *rot in site["挪动"]:
                    row = items[idx]
                    assert row["properties"]["kind"] == kind
                    row["geometry"]["coordinates"] = [x, y]
                    if rot:
                        row["properties"]["angle"] = rot[0]
                for idx, kind in remove:
                    assert items[idx]["properties"]["kind"] == kind
                remove = [idx for idx, _ in remove]
            rows["features"] = [f for i, f in enumerate(items) if i not in remove]
            path.write_bytes(json.dumps(rows, ensure_ascii=False).encode())
        path = town / "地图/道路高度.json"
        rows = json.loads(path.read_bytes())
        for r in rows["道路"]:
            for origin, steps in site["台阶"]:
                if r["线形"][0][:2] == origin:
                    r["台阶"] = steps
        path.write_bytes(json.dumps(rows, ensure_ascii=False).encode())
        yield town, site


def survey(t, D, rows):
    site = t.snow_site
    ground(t, site["露台车库"])
    return [
        p
        for p in rows
        if not any(
            abs(p["中心"][0] - a) + abs(p["中心"][1] - b) < 0.5
            for a, b in site["不要的平台"]
        )
    ] + site["新平台"]


def prepare(t, P, D):
    site = t.snow_site
    snow_parking.prepare(t, P, D, site)
    g = site["露台车库"]
    l = L(g)
    P.stairs = sh.union_all(
        [
            sh.LineString([r["从"][:2], r["到"][:2]]).buffer(
                r["宽"] / 2 + 0.22, cap_style=2
            )
            for r in site["楼梯"]
        ]
    )
    t.snow_openings = t.snow_openings.union(rect(l, -4, 4.8, -0.5, 8.8)).union(
        P.stairs.buffer(0.25)
    )
    row = site["楼梯"][0]
    a, b = np.array(row["从"]), np.array(row["到"])
    axis = sh.LineString([a[:2], b[:2]])
    x, y, u, v = axis.buffer(8).bounds
    x0, y0 = t.bounds[:2]
    j, i = np.mgrid[int(y - y0) : int(v - y0) + 2, int(x - x0) : int(u - x0) + 2]
    pts = sh.points(i + x0, j + y0)
    k = sh.line_locate_point(axis, pts) / axis.length
    level = a[2] + k * (b[2] - a[2])
    gap = sh.distance(axis, pts)
    centre = (gap < row["宽"] / 2 + 1.1) & (k > 0)
    protected = sh.union_all(
        [s for _, s in t.paves if s.distance(axis) < 9]
        + [
            s.buffer(1.5 if s.distance(axis) > 3 else -1.2)
            for _, s in t._rows("房子")
            if s.distance(axis) < 10
        ]
    )
    side = (gap < 8) & ~sh.contains(protected, pts)
    bed = t._bed[j, i]
    cut = np.where(
        centre, level - 0.75, level + np.maximum(gap - row["宽"] / 2 - 0.9, 0) / 1.3
    )
    low = np.where(side | centre, np.minimum(bed, cut), bed)
    base = rect(l, *g["宽从到"], *g["深从到"])
    low = np.where(
        sh.distance(base, pts) < 1.21, np.minimum(g["地面"] - 0.065, low), low
    )
    t._surface[j, i] = np.where(t._surface[j, i] == bed, low, t._surface[j, i])
    t._bed[j, i] = low


def flight(t, row):
    a, b = np.array(row["从"]), np.array(row["到"])
    length = np.linalg.norm((b - a)[:2])
    direction = atan2(*((b - a)[:2][::-1]))
    tread, side, rail = (
        Frame(*a[:2], 0, direction, key) for key in ("Paving", "Stone", "Timber")
    )
    half = row["宽"] / 2
    n = 28
    rise = (b[2] - a[2]) / n
    run = (length - 1.2) / (n - 2)
    station = 0.0
    knots = [(station, a[2])]
    for j in range(1, n + 1):
        z = a[2] + rise * j
        span = 1.2 if j == 14 else row["平台"] if j == n else run
        end = station + span
        tone = ("c6cacc", "d2d7d8", "d9dbdc")[j % 3]
        snow_parking._box(tread, station, end, -half, half, z - 1.25, z, tone)
        if j in (14, n):
            knots.extend([(station, z), (end, z)])
        station = end
    for sign in (-1, 1):
        line = knots[:-1] if sign == 1 else knots
        for (u, h), (v, k) in itertools.pairwise(line):
            snow_parking._guard(rail, side, u, h, v, k, sign, half, t)
    for dz in (0.53, 0.82, 1.12):
        rail.rod(
            (station, -0.81, z + dz), (station, 0.70, z + dz), 0.066, "674531", n=5
        )
    rail.b(station, 0.7, z + 0.58, 0.115, 0.115, 1.16, "644433")
    assert abs(station - row["平台"] - length) < 1e-6
    return [n, float(rise), float(run)]


def build(t, P, D):
    site = t.snow_site
    garage(t, P, site["露台车库"])
    steps = flight(t, site["楼梯"][0])
    rest = snow_parking.build(t, P, D, site)
    import snow_clear

    drifts = snow_clear.build(t, P, D)
    feet = prints(t, P, P.walk, t.z, site["雪"])
    return {
        "snow_faces": drifts,
        "garage_steps": steps,
        "shared_stairs": rest,
        "footsteps": feet,
    }
