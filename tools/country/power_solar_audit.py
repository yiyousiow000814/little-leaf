"""Survey #740 solar geometry and identify external canopy bearing conflicts."""

import csv
import json
import re
import struct
import zlib
from collections import defaultdict
from functools import lru_cache
from pathlib import Path

import numpy as np
from power_solar_pads import align
from scipy.ndimage import map_coordinates
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

home = Path("docs/design/godot3d/homes/power/solar")


def block(f, skip):
    _size, n = struct.unpack("<II", f.read(8))
    if skip:
        f.seek(n, 1)
        return
    return np.frombuffer(zlib.decompress(f.read(n)), "<f4")


def runs(k, mat, colors, width):
    for p in sorted(Path("game/town").glob(f"*/{k}.json")):
        root = json.loads(p.read_bytes())
        if k == "town_traffic" and not root.get("counts", {}).get("solcan"):
            continue
        for j, batches in enumerate(root.get("streams", [])):
            if not any(m == mat for m, n in batches):
                continue
            with (p.parent / f"{k}{j:02d}.bin").open("rb") as f:
                for material, _ in batches:
                    off = f.tell()
                    take = material == mat
                    v, _, c, _ = [block(f, not take or l % 2) for l in range(4)]
                    if not take:
                        continue
                    c = (c.reshape(-1, 3, 4)[:, 0, :3] * 255).round().astype("int32")
                    v = v.reshape(-1, 3, 3)
                    rgb = c[:, 0] * 65536 + c[:, 1] * 256 + c[:, 2]
                    indices = np.flatnonzero(np.isin(rgb, colors))
                    if not len(indices):
                        continue
                    for r in np.split(
                        indices, np.flatnonzero(np.diff(indices) > width) + 1
                    ):
                        yield p.parent.name, j, off, v, r


def group_quads(r, k):
    by = defaultdict(list)
    for slug, _, off, v, ids in r:
        if len(ids) % k:
            raise ValueError((slug, off))
        by[slug].extend(v[ids].reshape(-1, k * 3, 3).astype("float64"))
    return by


def rectangles(by, w, d):
    for slug, faces in by.items():
        a = np.array(faces)
        mid = (a.max(1) + a.min(1)) * 0.5
        use = np.ones(len(mid), bool)
        for idx, q in enumerate(a):
            if not use[idx]:
                continue
            delta = q - q[0]
            length = np.linalg.norm(delta, axis=1)
            u = delta[np.argmin(abs(length - 0.814))]
            u /= np.linalg.norm(u)
            v = np.cross(u, [0, 1, 0])
            dx = (mid - mid[idx]) @ u / 0.844
            dz = (mid - mid[idx]) @ v / 1.216
            members = (
                use
                & (abs(dx) < w - 0.5)
                & (abs(dz) < d - 0.5)
                & (abs(dx - np.rint(dx)) < 0.03)
                & (abs(dz - np.rint(dz)) < 0.03)
                & (abs(mid[:, 1] - mid[idx, 1]) < 0.01)
            )
            if members.sum() != w * d:
                raise ValueError((slug, mid[idx], members.sum()))
            use[members] = False
            yield slug, mid[members].mean(0), np.ptp(a[members, :, 1]), u


def town_solar():
    return list(
        rectangles(
            group_quads(
                runs("town_traffic", "traffic", [0x375574, 0x355271, 0x435F79], 1), 2
            ),
            5,
            4,
        )
    )


def write(name, rows):
    with (home / name).open("w", encoding="utf8", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(
            ["zone", "type", "x", "altitude", "z", "tilt_deg", "plane_error_mm"]
        )
        out.writerows(rows)


out = []
for slug, mid, err, u in town_solar():
    out.append([slug, "town_solcan", *np.round(mid, 3), 0.0, round(err * 1000, 3)])
assert len(out) == 365
for kind, color, gap in [
    ("roofsun", 0x475C73, 51),
    ("solar", 0x415F79, 1),
    ("adobe", 0x465A68, 11),
]:
    for slug, j, off, v, r in runs("houses", "Iron", [color], gap):
        x = v[r].astype("float64").reshape(-1, 3)
        mid = x.mean(axis=0)
        q = x - mid
        normal = np.linalg.svd(q, full_matrices=False)[-1][-1]
        angle = np.rad2deg(np.arccos(abs(normal[1])))
        out.append(
            [
                slug,
                kind,
                *np.round(mid, 3),
                round(angle, 3),
                round(np.max(abs(q @ normal)) * 1000, 3),
            ]
        )
for slug, boxes in group_quads(runs("ornaments", "Paint", [0x385476], 1), 12).items():
    boxes = np.array(boxes)
    points = (boxes.max(1) + boxes.min(1)) * 0.5
    k = cKDTree(points)
    graph = k.sparse_distance_matrix(k, 1.4)
    n, idx = connected_components(graph)
    for i in range(n):
        m = idx == i
        assert m.sum() == 16
        mid = points[m].mean(axis=0)
        out.append(
            [
                slug,
                "solar",
                *np.round(mid, 3),
                0.0,
                round(np.ptp(boxes[m, :, 1].max(axis=1)) * 1000, 3),
            ]
        )
print("Records", len(out), "max residual mm", max(i[-1] for i in out))
write("town.csv", out)


def page_data(f):
    n, s = struct.unpack("<II", f.read(8))
    b = zlib.decompress(f.read(s))
    assert n == len(b)
    return np.frombuffer(b, "<f4")


atlas = Path("game/terrain/atlas")
with (atlas / "full.bin").open("rb") as f:
    dem = page_data(f).reshape(2934, 4668)
additional = defaultdict(list)
text = (atlas.parent / "world.gd").read_text(encoding="utf-8")
for fname in json.loads(re.search(r'for path in (\["rooms/soil".*?\]):', text)[1]):
    path = atlas.parent / (fname + ".bin")
    if not path.is_file():
        continue
    with path.open("rb") as f:
        while page := f.read(16):
            n = struct.unpack("<I", f.read(4))[0]
            a = page.split(b"\0")[0].decode("ascii")
            additional[a].append(
                np.frombuffer(f.read(n * 8), [("idx", "<u4"), ("h", "<f4")])
            )


@lru_cache(16)
def read(p):
    with (atlas / p).open("rb") as f:
        b = page_data(f).copy()
    for rec in additional[p]:
        b[rec["idx"]] = rec["h"]
    return b.reshape(769, 769)


def height(x, z):
    i = int((x - 3) // 768)
    j = int((z - 3) // 768)
    p = f"{i}_{j}.bin"
    return float(
        map_coordinates(dem, [[(z - 3) / 6.0], [(x - 3) / 6.0]], order=1)[0]
    ) + (
        float(
            map_coordinates(read(p), [[z - 3 - j * 768], [x - 3 - i * 768]], order=1)[0]
        )
        if (atlas / p).is_file()
        else 0.0
    )


home = Path("docs/design/godot3d/homes/power/solar")
terraces = align(height, dem)
with (atlas.parent / "power/solar/pads.bin").open("rb") as pad_file:
    while page := pad_file.read(16):
        count = struct.unpack("<I", pad_file.read(4))[0]
        additional[page.split(b"\0")[0].decode("ascii")].append(
            np.frombuffer(pad_file.read(count * 8), [("idx", "<u4"), ("h", "<f4")])
        )
read.cache_clear()
tab = []
for k, x, y, z, a, s, op in list(csv.reader((home / "crossings.csv").open()))[1:]:
    if k != "solcan":
        continue
    x, y, z, a, s = map(float, [x, y, z, a, s])
    y = terraces.get((x, z), y)
    c = np.cos(a)
    sn = np.sin(a)
    h = np.array(
        [
            height(x + i * c - j * sn, z + i * sn + j * c)
            for i in (-1.992, 1.992)
            for j in (-2.329, 2.329)
        ]
    )
    tab.append(
        [
            x,
            y,
            z,
            a,
            *np.round(h, 3),
            round(np.ptp(h), 3),
            round(y - 0.045 - min(h), 3),
            round(y + 3.17 - 0.181 / 2 - max(h), 3),
        ]
    )
print(
    "high variation",
    sum(r[-3] > 0.45 for r in tab),
    "air gap",
    sum(r[-2] > 0.02 for r in tab),
    "low clearance",
    sum(r[-1] < 2.4 for r in tab),
)

with (home / "solcan.csv").open("w", encoding="utf8", newline="") as f:
    out = csv.writer(f, lineterminator="\n")
    out.writerow(
        [
            "x",
            "y",
            "z",
            "yaw",
            "h_minus_minus",
            "h_minus_plus",
            "h_plus_minus",
            "h_plus_plus",
            "soil_span_m",
            "post_gap_m",
            "clearance_m",
        ]
    )
    out.writerows(tab)

# Clip the actual paving and terrain triangles to the eave rectangle.
paving = atlas.parent / "paving"
locations = np.array(tab)[:, [0, 2]]
sheets = defaultdict(list)
for filename, x0, z0, x1, z1, start, n, size, nv in struct.iter_unpack(
    "<4s4f4I", (paving / "index.bin").read_bytes()
):
    take = np.flatnonzero(
        ((locations >= [x0 - 4, z0 - 4]) & (locations <= [x1 + 4, z1 + 4])).all(axis=1)
    )
    if not len(take):
        continue
    with (paving / (filename.rstrip(b"\x00").decode() + ".bin")).open("rb") as f:
        f.seek(start)
        b = zlib.decompress(f.read(n))
        assert len(b) == size
        v = np.frombuffer(b, "<f4", count=nv * 3).reshape(-1, 3)
        t = v[np.frombuffer(b, "<i4", offset=20 * nv).reshape(-1, 3)]
        lo = t.min(axis=1)[:, [0, 2]]
        hi = t.max(axis=1)[:, [0, 2]]
        for i in take:
            keep = ((lo <= locations[i] + 4) & (hi >= locations[i] - 4)).all(axis=1)
            if keep.any():
                sheets[i].append(t[keep])


def clip(tri, centre, bounds):
    low = centre - bounds
    high = centre + bounds
    valid = tri[
        ((tri.min(1)[:, [0, 2]] <= high) & (tri.max(1)[:, [0, 2]] >= low)).all(1)
    ]
    y = []
    for row in valid:
        points = list(row)
        for ax, sgn, line in [
            (0, 1, low[0]),
            (0, -1, high[0]),
            (2, 1, low[1]),
            (2, -1, high[1]),
        ]:
            if not points:
                break
            new = []
            prev = points[-1]
            for pt in points:
                if ((prev[ax] - line) * sgn >= 0) != ((pt[ax] - line) * sgn >= 0):
                    new.append(
                        prev + (pt - prev) * ((line - prev[ax]) / (pt[ax] - prev[ax]))
                    )
                if (pt[ax] - line) * sgn >= 0:
                    new.append(pt)
                prev = pt
            points = new
        y.extend(p[1] for p in points)
    return min(y), max(y)


def plan(i, row):
    x, y, z, a = row[:4]
    c, s = np.cos(a), np.sin(a)
    grid = np.array(
        [
            [[xx, height(xx, zz), zz] for xx in range(int(x) - 5, int(x) + 7)]
            for zz in range(int(z) - 5, int(z) + 7)
        ]
    )
    pairs = np.stack(
        (grid[:-1, :-1], grid[:-1, 1:], grid[1:, :-1], grid[1:, 1:]), axis=-2
    )
    ground = pairs[:, :, [0, 1, 2, 1, 2, 3], :].reshape(-1, 3, 3)
    to_local = np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]])
    triangles = (np.concatenate([ground, *sheets[i]]) - [x, y, z]) @ to_local
    posts = np.array([[u, v] for v in (-2.329, 2.329) for u in (-1.992, 1.992)])
    pads = np.array([clip(triangles, t, np.array([0.061, 0.063])) for t in posts])
    feet = pads[:, 0] - 0.075
    h = np.maximum(pads[:, 1], np.array(row)[[4, 6, 5, 7]] - y)
    axis = 0
    span = np.ptp(h)
    if max(span, row[-3]) > 0.45:
        axis = (
            1
            if np.linalg.norm(h[[0, 2]] - h[[1, 3]]) >= np.linalg.norm(h[:2] - h[2:])
            else 2
        )
    half = np.array([2.14, 2.477])

    def top(sign):
        m = np.zeros(2)
        r = half.copy()
        if axis:
            off = axis - 1
            r[off] = (r[off] - 0.15) * 0.5
            m[off] = (r[off] + 0.15) * sign
        return clip(triangles, m, r)[1]

    levels = np.array([top(-1), top(1)])
    clearance = 3.0795 - levels.max()
    roof = np.array([3.0795, 3.0795])
    if axis:
        high = int(np.argmax(levels))
        diff = np.clip(abs(levels[1] - levels[0]) * 0.56, 0.16, 0.52)
        roof[high] += diff * 0.5
        roof[1 - high] -= diff * 0.5
    roof += max(0.0, 2.52 - np.min(roof - levels))
    return [axis, *np.round(feet, 4), *np.round(roof, 4)], [
        int(bool(sheets[i])),
        round(span, 3),
        axis,
        *np.round(levels + y, 3),
        round(clearance, 3),
        *np.round(roof + y, 3),
        round(np.min(roof - levels), 3),
        round(min(pads[:, 0] - feet), 3),
    ]


params = {}
report = []
for i, row in enumerate(tab):
    key = f"{round(row[0] * 100)}_{round(row[2] * 100)}"
    params[key], measure = plan(i, row)
    report.append([*row[:4], *measure])
assert len(params) == 155
print(
    "Split X/Z",
    sum(r[0] == 1 for r in params.values()),
    sum(r[0] == 2 for r in params.values()),
    "clears",
    min(r[-2] for r in report),
    "max",
    max(r[-2] for r in report),
)
assert min(r[-2] for r in report) >= 2.5
Path("game/terrain/power/solar/carports.json").write_text(
    json.dumps(params, separators=(",", ":")) + "\n", encoding="utf8", newline="\n"
)
with (home / "sections.csv").open("w", encoding="utf8", newline="") as f:
    out = csv.writer(f, lineterminator="\n")
    out.writerow(
        [
            "x",
            "y",
            "z",
            "yaw",
            "paving_near",
            "span_m",
            "split_axis",
            "peak1",
            "peak2",
            "clearance_before",
            "soffit1",
            "soffit2",
            "clearance_after",
            "embed_min",
        ]
    )
    out.writerows(report)
