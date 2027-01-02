"""#740 3a768287. Station-side tie-ins for the 3.6 m train.
Run from the repository root. Reuses the common packing and grade routines.
"""

import csv
import itertools
import json
import math
import struct

import numpy as np
import platforms38 as common

T = common.T
OUT = T / "outland"
DOC = common.DOC.parent / "country"
EDGES = common.EDGES
ANCHORS = json.loads((OUT / "index.json").read_bytes())["anchors"]
GROUND = json.loads((OUT / "ground.json").read_bytes())["streams"]
SITES = {
    # Edge index: hall, existing tie depth, surface height. The two high stations
    # keep the old ramp, stairs, well masonry, railings and the full back pavement.
    3: (35, 12.15, 16.189),
    42: (1930, 12.1, 89.989),
    43: (1932, 13.81, 58.491),
    44: (1934, 12.1, 97.989),
    45: (1936, 12.1, 94.389),
    46: (1938, 12.1, 102.489),
    47: (1940, 12.15, 104.791),
    48: (1942, 13.76, 94.991),
    52: (1950, 13.81, 64.591),
    57: (1960, 15.0, 47.689),
    59: (1964, 13.76, 87.491),
}
# Each local y axis points toward the track. Only the stated contiguous
# platform spans are replaced. The seagate footbridge and fishnet docks stay.
TOWNS = {
    49: ("windgrass", 1, -5.75, 19.52, [(123451, 0, 299), (127801, 0, 479)]),
    50: ("seagate", -1, -6.0, 19.93, [(133090, 0, 798), (143732, 1388, 2146)]),
    51: ("seagate", 1, -5.8, 19.93, []),
    53: ("huwei", 1, -5.76, 101.5, [(4797461, 0, 1592)]),
    54: ("fishnet", -1, -5.53, 23.74, [(132362, 1124, 1241), (145744, 0, 661)]),
    55: ("olive", 1, -5.68, 43.63, [(128426, 0, 311), (133082, 63, 431)]),
    56: ("heron", 1, -5.34, 16.13, [(122829, 0, 778)]),
}
CHECKS = []
LOG = []
BANK = bytearray()
INDEX = {}
TILES = ("bfb39e", "cbbda7", "c5b8a3", "d0c3ac", "c8bba5", "cdc0a9", "bcb09c", "c2b5a0")


def basis(yaw):
    c, s = math.cos(yaw), math.sin(yaw)
    return np.array([[c, s], [s, -c]])


def clip(original, limit):
    """Half-plane cut preserving all uncut faces, including the old joint depths."""
    result = []
    for a, b in zip(original, np.roll(original, -1, axis=0)):
        if a[1] <= limit:
            result.append(a)
        if (a[1] <= limit) != (b[1] <= limit):
            result.append(a + (b - a) * ((limit - a[1]) / (b[1] - a[1])))
    return result


def apron(i, key, origin, frame, limit, w):
    with (OUT / "ground.bin").open("rb") as f:
        f.seek(GROUND[str(key)][0])
        verts, _, colors = [
            np.frombuffer(common.chunk(f), "<f4").reshape(-1, 3, m) for m in (3, 3, 4)
        ]
    p = verts[:, :, [0, 2, 1]].astype(float)
    p[:, :, :2] = (p[:, :, :2] - origin) @ frame
    for q, col in zip(p, colors):
        tone = bytes(np.rint(col[0, :3] * 255).astype("uint8")).hex()
        # Salt marsh: pull the last tread, top landing and handrail back to
        # the coping seam together. Preserve the original clear depth indoors,
        # the full rail diameter and the stair rises. The old nose crossed
        # the surveyed train edge by 9 cm.
        if i == 47 and tone not in TILES + ("9c9281", "a49a88"):
            # The landing, ramp and step have different original depths.
            q[:, 1] = np.interp(
                q[:, 1],
                [0.0, 11.52, 12.56, 12.67, 12.98],
                [0.0, 11.52, 12.04, 12.15, 12.15],
            )
            w.tri(*q, tone)
            continue
        if q[:, 1].max() <= limit:
            w.tri(*q, tone)
            continue
        polygon = clip(q, limit)
        for j in range(2, len(polygon)):
            w.tri(polygon[0], polygon[j - 1], polygon[j], tone)


def former_fill():
    # Incorporate the baked station subsoil before capping elevations.
    # Atlas alone does not include the ferry access ramp's 2.5 m embankment.
    with (OUT / "grade.bin").open("rb") as f:
        while header := f.read(20):
            name, count = struct.unpack("<16sI", header)
            page = name.decode().rstrip("\0")
            if page not in ("14_11.bin", "11_13.bin"):
                f.seek(count * 8, 1)
                continue
            with (T / "atlas" / page).open("rb") as tile:
                layer = np.frombuffer(common.chunk(tile), "<f4").copy()
            for j, val in struct.iter_unpack("<If", f.read(count * 8)):
                layer[j] = val
            common.LOCAL[page] = layer


def ferry_wall(w):
    # Close the riser under the original sloped ramp and its landing.
    # The cap remains a single surface, inset below the existing stonework.
    for a, b in itertools.pairwise(np.linspace(-31.4, -1.15, 23)):

        def top(x):
            return 94.74 + (x + 31.4) * 2.50 / 30.25

        if top(b) < 94.93:
            continue
        for v in (13.327, 11.973):
            w.quad(
                [a, v, 94.55], [b, v, 94.55], [b, v, top(b)], [a, v, top(a)], "af9c85"
            )
    for v in (11.54, 13.63):
        w.quad(
            [-1.15, v, 94.51],
            [1.15, v, 94.51],
            [1.15, v, 97.08],
            [-1.15, v, 97.08],
            "ad9d87",
        )


def platform(i, w, origin, frame, v, y):
    row = EDGES[i]
    p = common.edge_data(row)
    edge = np.column_stack(((p[:, :2] - origin) @ frame, p[:, 2]))
    edge = edge[np.argsort(edge[:, 0])]
    assert np.all(np.diff(edge[:, 0]) > 0.01)
    xs = list(edge[:, 0])
    if i == 47:
        xs.append(14.94739)
    if i == 48:
        ferry_wall(w)
    # The sampling includes every original point, including curved end returns.
    xs = sorted(xs)
    knots = np.r_[
        np.concatenate(
            [
                np.linspace(a, b, math.ceil((b - a) / 1.46), endpoint=False)
                for a, b in itertools.pairwise(xs)
            ]
        ),
        xs[-1],
    ]

    def point(x, d):
        z, h = (np.interp(x, edge[:, 0], edge[:, j]) for j in (1, 2))
        span = z - v
        # Finish the slope before the safety band where possible.
        blend = min(
            1.0, max(0.0, (span - d) / max(0.18, span - min(0.82, span * 0.32)))
        )
        return np.array([x, z - d, y + blend * (h - y)])

    def xyz(q):
        return [*(origin + q[:2] @ frame), q[2]]

    def width(x):
        return np.interp(x, edge[:, 0], edge[:, 1]) - v

    depth = 6.5 if i in (43, 52) else 3.75
    count = max(1, round((np.mean(edge[:, 1]) - v - 0.82) / 1.05))

    def samples(x):
        span = width(x)
        line = 0.6
        return [
            0.0,
            0.16,
            line - 0.1,
            line + 0.1,
            *np.linspace(line + 0.1, span, count + 1)[1:],
        ]

    for k, (a, b) in enumerate(itertools.pairwise(knots)):
        da, db = samples(a), samples(b)
        assert min(np.diff(da)) > 0.01 and min(np.diff(db)) > 0.01, (i, a, b, da, db)
        for j in range(len(da) - 1):
            tone = (
                TILES[(k * 5 + j * 3 + k * j) % 8]
                if i in SITES or i == 58
                else "d1bfa8"
            )
            if j == 0:
                tone = "dfcfaf"
            if j == 2:
                tone = "e4b447"
            l, r = point(a, da[j]), point(b, db[j])
            u, t = point(a, da[j + 1]), point(b, db[j + 1])
            if k and b - a > 0.38 and j != 2:
                # Inset 13 mm bedding joint, never an overlay.
                ratio = 0.013 / (b - a)
                lo, hi = l + (r - l) * ratio, u + (t - u) * ratio
                w.quad(l, lo, hi, u, "9c9281")
                l, u = lo, hi
            w.quad(l, r, t, u, tone)
        l, r = point(a, 0.0), point(b, 0.0)
        for high, low, tone in [
            (0.0, 0.145, "c7b598"),
            (0.145, 0.28, "998672"),
            (0.28, depth, "998677"),
        ]:
            w.quad(
                l - [0, 0, high],
                l - [0, 0, low],
                r - [0, 0, low],
                r - [0, 0, high],
                tone,
            )
        if i in (43, 52) and k % 2 == 0:
            # Preserve the raised station's jointed pilasters, entirely
            # inboard of the surveyed face.
            left = l + 0.09 * (r - l)
            right = l + 0.25 * (r - l)
            w.quad(
                left - [0, -0.004, 0.28],
                left - [0, -0.004, depth],
                right - [0, -0.004, depth],
                right - [0, -0.004, 0.28],
                "ab947e",
            )
        l, r = point(a, da[-1]), point(b, db[-1])
        if i == 47 and a >= 14.947:
            # The paved court terminates on a bias (14.9474 at v12.15,
            # 14.3243 at v11.29). Mitre the first slab to meet that edge.
            left = np.array([14.3243 if a < 15.0 else a, 11.29, 104.799])
            right = np.array([b, 11.29, 104.799])
            w.quad(left, right, r, l, TILES[k % 8])
            if b == knots[-1]:
                w.quad(right, r, r - [0, 0, depth], right - [0, 0, depth], "998677")
            l, r = left, right
        w.quad(l, r, r - [0, 0, depth], l - [0, 0, depth], "a49a88")
    for x in (knots[0], knots[-1]):
        l, r = point(x, 0), point(x, width(x))
        if x == knots[0]:
            l, r = r, l
        w.quad(l, r, r - [0, 0, depth], l - [0, 0, depth], "998677")
    # Trim soil only directly below the new track-facing part.
    bounds = np.array([xyz(point(x, d))[:2] for x in knots for d in (0, width(x))])
    lo, hi = np.floor(bounds.min(0)).astype(int), np.ceil(bounds.max(0)).astype(int)
    for x in range(int(lo[0]) - 5, int(hi[0]) + 6):
        for z in range(int(lo[1]) - 5, int(hi[1]) + 6):
            a, b = ([x, z] - origin) @ frame
            if a < xs[0] - 0.75 or a > xs[-1] + 0.75:
                continue
            d = np.interp(a, edge[:, 0], edge[:, 1]) - b
            if i == 48 and b >= 10.5 and d >= -1.42:
                # Remove the grassy wedge on both sides of the access ramp.
                cap = min(y, float(point(a, max(d, 0))[2])) - 0.19
                # Extend the track ballast under the lip. A grid cell on
                # the platform side otherwise left sawteeth at sleeper level.
                common.lower(x, z, min(cap, y - 1.84 + max(d - 1.4, 0) * 0.67))
                continue
            if -0.65 <= d <= width(a) + 0.05:
                common.lower(x, z, float(point(a, max(d, 0))[2] - 0.16))
    if i in SITES:
        k = SITES[i][0]
        h = ANCHORS[str(k)][1]
        start = [[0.0, 11.86, h - 0.008]]
        # The short approach is at right angles to the longitudinal
        # stair. Use the true accessible lane outside the well rail.
        if i in (43, 47, 48, 52, 59):
            sign = 1 if i == 48 else -1
            x = sign * (1.15 + 0.3 * round(abs(y + 0.009 - h) / 0.17) + 0.68)
            if i == 52:
                x = -8.6
            if i == 48:
                x = 9.65
            z = 11.98 if i == 47 else 12.65
            start.extend([[0.0, z, h - 0.008], [x, z, y]])
            if i == 48:
                # Past the last step keep to the rail side of the bench.
                start[2:] = [[1.0, 13.12, h - 0.008], [5.75, 13.12, y], [x, 13.12, y]]
        else:
            x = 0.0
        path = [xyz(q) for q in start + [point(x, 0.27)]]
        CHECKS.append([i, row["站"] + "厅", path])
        if i == 47:
            CHECKS.append(
                [
                    i,
                    "盐田棚前收口",
                    [xyz([20.0, 11.38, 104.79]), xyz(point(20.0, 0.18))],
                ]
            )
        if i == 48:
            CHECKS.append(
                [
                    i,
                    "渡口坡道外侧",
                    [
                        xyz(point(t, width(t) - 0.56))
                        for t in (-22.0, -12.0, -4.0, 1.0, 4.0)
                    ],
                ]
            )
    for j, q in enumerate(edge):
        d = 0.6
        shift = 0.055 if j == 0 else -0.055 if j == len(edge) - 1 else 0.0
        LOG.append(
            [
                i,
                row["站"],
                *xyz(q),
                *xyz(point(q[0], d)),
                d,
                *xyz(point(q[0] + shift, 0.06)),
            ]
        )
    # Platform test paths are taken from two different longitudinal positions.
    lanes = {
        3: (0.235, 0.905),
        44: (0.11, 0.795),
        46: (0.1, 0.795),
        52: (0.068, 0.795),
        57: (0.15, 0.69),
        58: (0.235, 0.9),
        55: (0.5, 0.795),
    }
    for t in lanes.get(i, (0.235, 0.795)):
        x = xs[0] + t * (xs[-1] - xs[0])
        w0 = width(x)
        path = [
            xyz(point(x, d))
            for d in (w0 - (0.25 if i in (43, 52) else 0.06), (w0 + 0.18) * 0.5, 0.18)
        ]
        CHECKS.append([i, row["站"], path])


def packed_ground(key, w):
    points = np.array(w.p, dtype="<f4")[:, :, [0, 2, 1]]
    n = np.cross(points[:, 2] - points[:, 0], points[:, 1] - points[:, 0])
    lengths = np.linalg.norm(n, axis=1)
    mask = lengths > 1e-7
    p = points[mask]
    normals = (n[mask] / lengths[mask, None]).repeat(3, axis=0)
    c = (np.asarray(w.c, dtype="<f4")[mask] / 255).repeat(3, axis=0)
    INDEX[str(key)] = [
        len(BANK),
        [[0, len(p)]],
        [*p.min((0, 1)).tolist(), *p.max((0, 1)).tolist()],
    ]
    for data in (p, normals, c):
        BANK.extend(common.packed(data.tobytes()))


def submit(target, source, offsets):
    for j, (offset, a, b) in enumerate(offsets):
        (target if not j else common.Work()).submit(
            source, offset, [(a, b), (1676, 1678)] if offset == 4797461 else [(a, b)]
        )


def store():
    doc = json.dumps(INDEX, separators=(",", ":")).encode()
    common.save(OUT / "platforms.bin", struct.pack("<I", len(doc)) + doc + BANK)
    patches = bytearray()
    lookup = {}
    for path, rows in common.ITEMS.items():
        lookup[path] = []
        for off, val in rows.items():
            lookup[path].extend([off, len(patches)])
            patches += val
    header = json.dumps([{}, lookup], separators=(",", ":")).encode()
    common.save(
        T / "places/platforms_out.bin",
        struct.pack("<I", len(header)) + header + patches,
    )
    grade = bytearray()
    for page, cells in sorted(common.SOIL.items()):
        if not cells:
            continue
        grade += struct.pack("<16sI", page.encode(), len(cells))
        for pos, h in sorted(cells.items()):
            grade += struct.pack("<If", pos, h)
    common.save(T / "places/platform_out_grade.bin", grade)
    DOC.mkdir(parents=True, exist_ok=True)
    (DOC / "routes.json").write_text(
        json.dumps(CHECKS, ensure_ascii=False), encoding="utf-8"
    )
    with (DOC / "measure.csv").open("w", encoding="utf-8-sig", newline="") as fp:
        rows = csv.writer(fp)
        rows.writerow(
            [
                "index",
                "station",
                "x",
                "z",
                "height",
                "mark_x",
                "mark_z",
                "mark_height",
                "setback",
                "probe_x",
                "probe_z",
                "probe_y",
            ]
        )
        for i, name, *r in LOG:
            rows.writerow([i, name, *[round(float(v), 4) for v in r]])
    print(len(INDEX), len(LOG), sum(len(p) for p in common.SOIL.values()))


def bake():
    former_fill()
    for i, (k, v, y) in SITES.items():
        x, _, z, _, _, yaw = ANCHORS[str(k)][:6]
        frame = basis(yaw)
        origin = np.array([x, z])
        w = common.Work()
        apron(i, k, origin, frame, v, w)
        platform(i, w, origin, frame, v, y)
        if i == 57:
            first = len(w.p)
            platform(58, w, origin, -frame, -29.56, y)
            w.p[first:] = [[(-q[0], -q[1], q[2]) for q in tri] for tri in w.p[first:]]
        w.p = [
            [(*(origin + np.array(q[:2]) @ frame), q[2]) for q in tri] for tri in w.p
        ]
        packed_ground(k, w)
    for i, (slug, side, v, y, offsets) in TOWNS.items():
        if i != 51:
            w = common.Work()
        p = np.array(EDGES[i]["边"])[:, :2]
        axis = p[-1] - p[0]
        frame = basis(math.atan2(axis[1], axis[0])) * side
        first = len(w.p)
        platform(i, w, p[0], frame, v, y)
        w.p[first:] = [
            [(*(p[0] + np.array(q[:2]) @ frame), q[2]) for q in tri]
            for tri in w.p[first:]
        ]
        if i == 50:
            continue
        path = (
            "wheat/huwei/village.bin" if i == 53 else f"town/{slug}/town_traffic00.bin"
        )
        submit(w, path, offsets if i != 51 else TOWNS[50][-1])
    store()


if __name__ == "__main__":
    bake()
