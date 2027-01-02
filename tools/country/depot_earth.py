"""#740 c99e56ce, 3.6 m workshops. Compose the four local grades in metres."""

import csv
import itertools
import json
import struct
import subprocess
from pathlib import Path

import numpy as np
import shapely as sh
from platforms38 import T, Work, chunk, packed, save

REV = "c99e56ce3edc891c0447bf769db27fd3d3ed82ee"
DOC = Path("docs/design/godot3d/homes/rail38/grade")
DIR = T / "depots"

# Connected world.tscn replaces the preview DEM on install.
with (T / "atlas/full.bin").open("rb") as land:
    DEM = np.frombuffer(chunk(land), "<f4").reshape(2934, 4668)


def read(name):
    return json.loads(
        subprocess.check_output(
            ["git", "-c", "gc.auto=0", "show", REV + ":docs/design/world/codex/" + name]
        )
    )


pages = {}


def page(x, z):
    t = ((x - 3) // 768, (z - 3) // 768)
    return f"{t[0]}_{t[1]}.bin"


def lookup(x, z):
    p = page(x, z)
    if p not in pages:
        with (T / "atlas" / p).open("rb") as f:
            pages[p] = np.frombuffer(chunk(f), "<f4").copy()
        for source in (
            "rooms/soil",
            "rooms/thresholds",
            "outland/grade",
            "terraces/soil",
            "rooms/sill_grade",
            "places/platform_grade",
            "places/halls_grade",
        ):
            src = T / (source + ".bin")
            if not src.exists():
                continue
            with src.open("rb") as f:
                while head := f.read(20):
                    name, count = struct.unpack("<16sI", head)
                    if name.rstrip(b"\0").decode() != p:
                        f.seek(count * 8, 1)
                        continue
                    for j, val in struct.iter_unpack("<If", f.read(count * 8)):
                        pages[p][j] = val
    idx = (z - 3) % 768 * 769 + (x - 3) % 768
    u, c = divmod(x - 3, 6)
    v, b = divmod(z - 3, 6)
    h0 = (
        (6 - c) * ((6 - b) * DEM[v, u] + b * DEM[v + 1, u])
        + c * ((6 - b) * DEM[v, u + 1] + b * DEM[v + 1, u + 1])
    ) / 36.0
    return p, idx, h0, h0 + pages[p][idx]


def tracks(r, origin, frame):
    return [
        np.column_stack(
            ((np.array(s["线形"])[:, :2] - origin) @ frame.T, np.array(s["线形"])[:, 2])
        )
        for s in r
        if s["线"] in ("森林停车场", "小叶车辆段", "绿洲停车场", "眠风车辆段")
        and np.linalg.norm(origin - np.array(s["线形"])[0, :2]) < 1200
    ]


def grade(k, o, r, offsets):
    data = o["位置"]
    xz = np.array(data["门面正中"])
    M = np.array([data["往右"], data["往屋里"]])
    M /= np.linalg.norm(M, axis=1)[:, None]
    a, b, c, e = o["体量"][0]["范围"]
    y = data["一楼地板海拔"]
    if k == 1978:
        M = M[::-1]
        a, c, b, e = b, e, a, c
    tracks_here = tracks(r, xz, M)
    # Two workshops have their rolling gates on the end opposite the
    # approaching rails. Keep a usable forecourt even before a redesign.
    court = k in (1966, 1972)
    pad = 12
    far = 37 if court else pad
    area = np.rint(
        np.array([[u, v] for u in (a - pad, c + far) for v in (b - pad, e + pad)]) @ M
        + xz
    ).astype(int)
    lo, hi = area.min(0), area.max(0)
    ij = np.mgrid[lo[0] : hi[0] + 1, lo[1] : hi[1] + 1].reshape(2, -1).T
    q = (ij - xz) @ M.T
    u, v = q.T
    dist = np.hypot(
        np.maximum(np.maximum(a - u, u - c), 0), np.maximum(np.maximum(b - v, v - e), 0)
    )
    keep = dist < 11
    if court:
        keep |= (u > c) & (v > -11) & (v < e + 8)
    ij, q, dist = ij[keep], q[keep], dist[keep]
    u, v = q.T
    obs = [lookup(*p) for p in ij]
    previous = np.array([obs_i[3] for obs_i in obs])
    blend = np.clip((8 - dist) / 6, 0, 1)
    target = previous + (y - 0.115 - previous) * blend * blend * (3 - 2 * blend)
    # Rail bed geometry is 529 mm below each survey, not a constant
    # horizontal plane. Sample separate sidings so the uphill line
    # retains its own grade right up to the coping.
    pts = sh.points(q)
    D = []
    H = []
    for line in tracks_here:
        line_xy = sh.LineString(line[:, :2])
        D.append(sh.distance(pts, line_xy))
        knots = np.r_[0, np.linalg.norm(np.diff(line[:, :2], axis=0), axis=1).cumsum()]
        H.append(np.interp(sh.line_locate_point(line_xy, pts), knots, line[:, 2]))
    D = np.array(D)
    H = np.array(H)
    idx = D.argmin(0), np.arange(len(ij))
    d = D[idx]
    rail = H[idx]
    ratio = np.clip((3.45 - d) / 1.10, 0.0, 1.0)
    amount = np.clip((11 - dist) / 5.0, 0.0, 1.0)
    target += ratio * amount * (rail - 0.615 - target)
    if court:
        # Do not flatten the neighbouring rural road/trails or the
        # forest siding. Ease back up to the existing slope at the edge.
        along = u - c
        extent = np.maximum.reduce([along - 18, 0.8 - v, v - 10, np.zeros_like(u)])
        weight = np.clip(1 - extent / 15, 0, 1)
        weight = np.minimum(weight, np.clip(along / 4, 0, 1))
        weight = np.minimum(weight, np.clip((v + 7) / 7, 0, 1))
        if k == 1966:
            weight = np.minimum(weight, np.clip((16 - v) / 5, 0, 1))
        centre = xz + np.array([c + 19, 6]) @ M
        for feat in read("城外/全图/道路.geojson")["features"]:
            line = sh.from_geojson(json.dumps(feat["geometry"]))
            if line.distance(sh.Point(centre)) < 35:
                clear = (
                    sh.distance(sh.points(ij), line) - feat["properties"]["width"] * 0.5
                )
                weight = np.minimum(weight, np.clip((clear - 1.25) / 7.4, 0, 1))
        weight *= 1 - np.clip((4.7 - d) / 2.1, 0, 1)
        # A slight upward grade lets the court drain and reduces the cut.
        apron = y - 0.105 + np.maximum(along - 1.2, 0) * 0.024
        target += (apron - target) * weight
        # A rail ends 2.1 m short of this threshold. Keep the pedestrian
        # lip shallow right outside, without burying the last sleeper.
        ramp = np.clip((along + 1.52) / 1.18, 0, 1)
        ramp *= np.clip((v - 0.3) / 1.3, 0, 1) * np.clip((e - v) / 1.9, 0, 1)
        ramp *= np.clip((4.6 - along) / 1.1, 0, 1)
        target += (apron - target) * ramp
        # Keep the parked car and stacked goods on small level shoulders
        # within the cut. Feather their edges into the surrounding grade.
        pads = (
            [(5049.82, 7795.93, 108.6, 2.4)]
            if k == 1972
            else [
                (8261.30, 8383.04, 57.06, 1.35),
                (8264.35, 8378.16, 55.35, 1.25),
                (8254.46, 8379.9, 58.61, 1.35),
                (8264.63, 8375.12, 56.48, 1.18),
                (8256.53, 8380.9, 58.41, 0.75),
            ]
        )
        for xx, zz, level, radius in pads:
            radius_to_pad = np.linalg.norm(ij - [xx, zz], axis=1)
            target += (level - target) * np.clip(
                1 - (radius_to_pad - radius) / 1.45, 0, 1
            )
    # Seat the buried foundation below the actual floor. Paving is
    # supplied by the depot exporter and stays clear of this layer.
    target[dist < 0.26] = np.minimum(target[dist < 0.26], y - 0.13)
    if k == 1978:
        verge = np.clip((v - e - 1.8) / 0.8, 0, 1)
        target += (previous - target) * verge
    if k == 1975:
        # The old concrete apron extends 3 m towards the staff entrance.
        target[(v < 0) & (v > -3) & (u > a) & (u < c)] = y - 0.13
    for (name, j, base, old), new in zip(obs, target):
        if abs(old - new) > 0.002:
            offsets.setdefault(name, {})[j] = new - base
    w = Work()

    def beam(x1, x2, v1, v2, bottom, top1, top2, color, ends=(1, 3)):
        corners = np.array(
            [[x1, v1, top1], [x2, v1, top2], [x2, v2, top2], [x1, v2, top1]]
        )
        w.quad(*corners, color)
        for i in (0, 2, *ends):
            m, n = corners[i], corners[(i + 1) % 4]
            w.quad([*m[:2], bottom], [*n[:2], bottom], n, m, color)

    # Side of the through track. Keep the wall behind the clearance line.
    side = 1 if k in (1975, 1978) else -1
    face = e if side == 1 else b
    tint, cap = {
        1975: ("b7875d", "e2bb88"),
        1966: ("ae9c82", "d5c8a4"),
        1972: ("908a7e", "c5bfa6"),
        1978: ("84878e", "bec0b8"),
    }[k]
    ranges = {
        1966: [(a, -26.16), (-24.14, 10.2)],
        1972: [(a, -30.129), (-27.42, 34.25)],
        1975: [(a, c)],
        1978: [(a, c)],
    }
    middle = face + side * (1.86 if k == 1978 else 0.196)

    def top(u):
        if k == 1978:
            return y + 0.07
        h = []
        for line in tracks_here:
            if line[:, 0].min() - 0.25 <= u <= line[:, 0].max() + 0.25:
                t = line[np.argsort(line[:, 0])]
                if (np.interp(u, t[:, 0], t[:, 1]) - face) * side > 1.5:
                    h.append(
                        (
                            abs(np.interp(u, t[:, 0], t[:, 1]) - face),
                            np.interp(u, t[:, 0], t[:, 2]),
                        )
                    )
        here = min(h)[1] if h else y
        return max(y - 0.025, here - 0.335)

    segments = []
    for left, right in ranges[k]:
        nodes = np.linspace(left, right, int(np.ceil((right - left) / 1.48)) + 1)
        for u0, u1 in itertools.pairwise(nodes):
            y0, y1 = top(u0), top(u1)
            if k in (1966, 1972) and left == a:
                # Narrow side service path behind the envelope. The first
                # part rises to meet the old high ballast on the Leaf siding.
                y0, y1 = (max(y - 0.011, vv - 0.18) for vv in (y0, y1))
                if k == 1966:
                    y0, y1 = (
                        max(y - 0.011, y0 + 0.045 if u0 < -29 else y0),
                        max(y - 0.011, y1 + 0.045 if u1 < -29 else y1),
                    )
                v1, v2 = (-0.487 if k == 1966 else -0.422), -0.065
            else:
                v1, v2 = middle - 0.112, middle + 0.112
            beam(
                u0,
                u1,
                v1 + 0.022,
                v2 - 0.022,
                y - 2.55,
                y0 - 0.014,
                y1 - 0.014,
                tint,
                ends=[i for i, t in ((1, u1 == right), (3, u0 == left)) if t],
            )
            beam(u0 + 0.004, u1 - 0.004, v1, v2, min(y0, y1) - 0.105, y0, y1, cap)
            segments.append(
                [
                    k,
                    *np.round(xz + np.array([u0, (v1 + v2) * 0.5]) @ M, 3),
                    round(y0, 3),
                    *np.round(xz + np.array([u1, (v1 + v2) * 0.5]) @ M, 3),
                    round(y1, 3),
                ]
            )
    if k == 1966:
        beam(-26.16, -24.14, -0.42, -0.065, y - 1.0, y - 0.011, y - 0.011, cap)
    if k == 1978:
        # The Crane workshop sits on a 91 mm floor slab. Close the gap
        # below the slab, recessed slightly from the existing sill trim.
        beam(
            a + 0.05,
            c - 0.05,
            b + 0.055,
            e - 0.055,
            y - 1.62,
            y - 0.064,
            y - 0.064,
            tint,
        )
        # Short staff access at the side of the smaller rolling gate.
        for i in range(3):
            left = -0.004 - (i + 1) * 0.45
            upper = y - 0.015 - i * 0.195
            beam(left, left + 0.449, -2.01, -1.22, y - 1.0, upper, upper, cap)
    p = np.array(w.p)
    p[:, :, :2] = p[:, :, :2] @ M + xz
    p = p[:, :, [0, 2, 1]].astype("<f4")
    if k != 1978:
        p = p[:, ::-1]
    ns = np.cross(p[:, 2] - p[:, 0], p[:, 1] - p[:, 0])
    ns /= np.linalg.norm(ns, axis=1)[:, None]
    colors = (np.array(w.c, dtype="<f4") / 255).repeat(3, 0)
    buf = b"".join(packed(t.tobytes()) for t in [p, ns.repeat(3, 0), colors])
    print(k, len(p), len(segments), len(q), previous.min(), previous.max())
    return buf, segments


def main():
    r = read("城外/全图/铁路高度.json")["铁路分段"]
    homes = {
        o["编号"]: o
        for name in ("城外/房子/散屋/大房子.json", "白鹤城/房子设计/大房子/大房子.json")
        for o in read(name)
        if o["编号"] in (1966, 1972, 1975, 1978)
    }
    offsets = {}
    walls = []
    streams = {}
    models = bytearray()
    for k, o in sorted(homes.items()):
        streams[k] = len(models)
        buf, s = grade(k, o, r, offsets)
        models += buf
        walls += s
    header = json.dumps(streams).encode()
    save(DIR / "retaining.bin", struct.pack("<I", len(header)) + header + models)
    buf = bytearray()
    for name, cells in sorted(offsets.items()):
        buf += struct.pack("<16sI", name.encode(), len(cells))
        for index, dz in sorted(cells.items()):
            buf += struct.pack("<If", index, dz)
    save(DIR / "grade.bin", buf)
    DOC.mkdir(exist_ok=True, parents=True)
    with (DOC / "walls.csv").open("w", encoding="utf-8-sig", newline="") as fp:
        w = csv.writer(fp)
        w.writerow(["id", "x", "z", "h", "end_x", "end_z", "end_h"])
        w.writerows(walls)
    print(sum(map(len, offsets.values())))


if __name__ == "__main__":
    main()
