"""Rebuild A16 test coordinates from #740 base.py, pave.py and walkpts.py."""
import json
import subprocess
from pathlib import Path

import numpy as np
import shapely
from shapely.geometry import LineString, Point, Polygon, shape
from shapely.ops import linemerge, substring, unary_union


# A16. Read only the three pinned JSON inputs from git. No pickle or remote execution.
def data(name):
    return json.loads(
        subprocess.check_output(
            ["git", "show", "56e7b1f555e4:docs/design/world/codex/麦丘村/" + name]
        )
    )


def make():
    S = {}
    for f in data("地图/路面.geojson")["features"]:
        S.setdefault(f["properties"]["material"], []).append(
            shape(f["geometry"]).buffer(0)
        )
    S = {k: unary_union(v) for k, v in S.items()}
    WK = S["人行道石板"]
    RD = unary_union([S["巷子"], S["柏油（公路）"]])
    FT = {}
    for f in data("地图/小物件.geojson")["features"]:
        FT.setdefault(f["properties"]["kind"], []).append(
            (
                np.array(f["geometry"]["coordinates"][:2], float),
                f["properties"]["angle"],
            )
        )
    Zj = data("整平的地/Godot/整平/麦丘村/整平.json")
    import math

    polys = lambda g: (
        []
        if g.is_empty
        else [
            q
            for q in (g.geoms if hasattr(g, "geoms") else [g])
            if q.geom_type == "Polygon" and q.area > 1e-4
        ]
    )
    _n = RD.buffer(1.1)
    _w = WK.buffer(0.32).buffer(-0.64).buffer(0.32)
    WK = (
        unary_union([WK.difference(_n), _w.intersection(_n.buffer(0.001))])
        .buffer(0.002)
        .buffer(-0.002)
    )
    WK = unary_union([q for q in polys(WK) if q.area > 1.5])

    def kerbline():
        o = []
        for q in polys(WK):
            for R in [q.exterior, *q.interiors]:
                a = shapely.get_coordinates(shapely.segmentize(R, 0.15))
                d = np.diff(a, axis=0)
                l = np.hypot(*d.T)
                k = l > 1e-6
                A, B = a[:-1][k], a[1:][k]
                d = d[k] / l[k][:, None]
                n = np.c_[d[:, 1], -d[:, 0]]
                m = (A + B) / 2
                n = (
                    n
                    * np.where(shapely.contains_xy(WK, *(m + n * 0.02).T), -1, 1)[
                        :, None
                    ]
                )
                on = shapely.intersects(
                    shapely.linestrings(np.stack([m, m + n * 0.45], 1)), RD_
                )
                N = len(on)
                idx = np.nonzero(on)[0]
                if not len(idx):
                    continue
                L = np.hypot(*(B - A).T)
                cum = np.r_[0, np.cumsum(L)]
                for x, y in zip(idx, np.roll(idx, -1)):
                    g = (cum[y] - cum[x + 1]) % cum[-1]
                    if 0 < g < 0.5:
                        z = (x + 1) % N
                        while z != y:
                            on[z] = True
                            z = (z + 1) % N
                o += [LineString([p, q_]) for p, q_ in zip(A[on], B[on])]
        return linemerge(o)

    RD_ = RD.buffer(0.04)
    shapely.prepare(RD_)
    kl = kerbline()
    KL = [
        g.simplify(0.015)
        for g in (kl.geoms if hasattr(kl, "geoms") else [kl])
        if g.length > 0.6
    ]
    KLU = unary_union(KL)
    print("路缘", round(KLU.length), "米", len(KL), "段")
    # 降下来的路缘：车门口和过街处。每个：在路缘线上的位置、半宽、外沿要接的高度（离路面）
    GT = [(np.array(g["柱子"], float), g["地高"], g["种类"]) for g in Zj["大门"]]

    # 已经做好的房子：门前那几块石板是它自己的，我们从它的边上接起；高度跟它一样，不跟整平的旧数字
    def loc(x0, y0, ry, u0, z0, u1, z1):
        t = math.radians(ry)
        c, s = math.cos(t), math.sin(t)
        return Polygon(
            [
                (x0 + u * c + z * s, y0 - u * s + z * c)
                for u, z in ((u0, z0), (u1, z0), (u1, z1), (u0, z1))
            ]
        )

    OWN = [
        loc(7287.26, 8528.13, 231.34, -0.875, 5.3, 1.035, 6.115),
        loc(7287.26, 8528.13, 231.34, 5.345, 5.3, 8.755, 6.255),
    ]
    GT = [g for g in GT if min(o.distance(LineString(g[0])) for o in OWN) > 0.6]
    DK = []

    def onk(p):
        i = min(range(len(KL)), key=lambda i: KL[i].distance(Point(p)))
        return i, KL[i].project(Point(p)), KL[i].distance(Point(p))

    for p, a in FT.get("dropk", []) + FT.get("dropw", []):
        i, s, d = onk(p)
        if d > 3.5:
            continue
        w = 1.9  # 半宽：车门宽加 0.35
        for g, h, k in GT:
            if np.hypot(*(g.mean(0) - p)) < 6 and k.startswith("cgate"):
                w = max(1.5, np.hypot(*(g[1] - g[0])) / 2 + 0.35)
        DK.append((i, s, w))
    NT = len(DK)
    TC = [(p, a) for p, a in FT.get("tactile", [])]
    for p, a in TC:
        i, s, d = onk(p)
        DK.append((i, s, 1.25)) if d < 3.5 else print("盲道离路缘远", p, d)
    print("降口", NT, "过街", len(DK) - NT)
    DKP = [
        (substring(KL[i], max(0, s - w), min(KL[i].length, s + w)), w) for i, s, w in DK
    ]
    SG = {}
    for L in KL:
        S = np.linspace(0.5, L.length - 0.5, 9)
        r = 0
        for s in S:
            a, b = [np.array(L.interpolate(s + e).coords[0]) for e in (-0.05, 0.05)]
            t = (b - a) / np.hypot(*(b - a))
            r += (
                1
                if WK.contains(Point((a + b) / 2 + np.array((-t[1], t[0])) * 0.1))
                else -1
            )
        SG[id(L)] = 1 if r > 0 else -1
    D = {"K": KL, "DK": DKP, "SG": [SG[id(L)] for L in KL], "WK": WK}
    r = lambda p: [float(p[0]), float(p[1])]
    W = {}
    for i, L in enumerate(D["K"]):
        if L.length < 40:
            continue
        S = np.arange(3, L.length - 3, 2.5)
        p = shapely.get_coordinates(shapely.line_interpolate_point(L, S))
        a = shapely.get_coordinates(shapely.line_interpolate_point(L, S - 0.2))
        b = shapely.get_coordinates(shapely.line_interpolate_point(L, S + 0.2))
        t = b - a
        t /= np.hypot(*t.T)[:, None]
        n = np.c_[-t[:, 1], t[:, 0]] * D["SG"][i]
        x = p + n * 1.0
        ok = shapely.contains_xy(D["WK"], *x.T)
        W[f"沿街_{i}"] = [r(q) for q in x[ok]]
    for k, (g, _) in enumerate(D["DK"]):
        m = np.array(g.interpolate(0.5, normalized=True).coords[0])
        a, b = [
            np.array(g.interpolate(t, normalized=True).coords[0]) for t in (0.45, 0.55)
        ]
        t = (b - a) / np.hypot(*(b - a))
        n = np.array((-t[1], t[0]))
        n *= 1 if D["WK"].contains(Point(m + n * 0.1)) else -1
        W[f"降口_{k}"] = [r(m - n * 1.5), r(m + n * 0.4), r(m + n * 1.6)]
    assert len(W) == 80 and len(DKP) == 72
    return W


if __name__ == "__main__":
    out = Path(__file__).with_name("walk80.json")
    out.write_bytes(json.dumps(make(), ensure_ascii=False, indent=1).encode())
