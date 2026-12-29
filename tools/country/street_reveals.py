"""Build recessed masonry approaches where high pavements crossed doorways.

Input centres and axes are frozen from the 765 walk, in metres. Uses the
registered facade frame, never a changed probe, path or collision mask.
Run after entry_street.py. Outputs sparse replacement triangles and a bed
under the landings only; does not rewrite the source maps or town streams.
"""

import itertools
import json
import math
import struct
from collections import defaultdict
from pathlib import Path

import entry_street as es
import numpy as np
import places as core
import shapely as sh


def streams(slug):
    p = core.ROOT / "town" / slug / "earth.json"
    if not p.is_file():
        p = core.ROOT / "wheat" / ("" if slug == "wheat" else slug) / "village.json"
    for layer, path, names, head in core.sources(p, core.read_json(p)):
        if layer not in ("streets", "earth", "village", "fixtures", "town_traffic"):
            continue
        file = path.relative_to(core.ROOT).as_posix()
        with path.open("rb") as f:
            for _ in range(head):
                core.read(f, False)
            for key, ref in names:
                offset = f.tell()
                useful = (
                    key == "station"
                    or layer == "streets"
                    or key in core.ROAD
                    or key.startswith(("Lane_", "Walk_", "Drive"))
                )
                v = core.read(f, useful)
                n = core.read(f, useful)
                c = core.read(f, useful)
                if not head:
                    core.read(f, False)
                if useful:
                    v = np.frombuffer(
                        es.base_patch(file, offset, v.tobytes()), "<f4"
                    ).reshape(-1, 3, 3)
                    yield file, offset, key, v, n.reshape(-1, 3, 3), c.reshape(-1, 3, 4)


def close_triangles(v, row, radius=2.6):
    x, y, z, a, b = row[3:8]
    u = (v[:, :, 0] - x) * a + (v[:, :, 2] - z) * b
    w = (v[:, :, 2] - z) * a - (v[:, :, 0] - x) * b
    sel = (
        (u.min(1) < radius)
        & (u.max(1) > -radius)
        & (w.min(1) < radius)
        & (w.max(1) > -1.1)
        & (v[:, :, 1].max(1) > y - 4)
        & (v[:, :, 1].min(1) < y + 3)
    )
    return np.stack([u[sel], v[sel, :, 1] - y, w[sel]], axis=2)


def heights(v, x, z):
    if not len(v):
        return np.array([])
    a, b, c = v[:, :, :].transpose(1, 0, 2).astype(float)
    den = (b[:, 2] - c[:, 2]) * (a[:, 0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (
        a[:, 2] - c[:, 2]
    )
    den[den == 0] = np.nan
    u = (
        (b[:, 2] - c[:, 2]) * (x - c[:, 0]) + (c[:, 0] - b[:, 0]) * (z - c[:, 2])
    ) / den
    w = (
        (c[:, 2] - a[:, 2]) * (x - c[:, 0]) + (a[:, 0] - c[:, 0]) * (z - c[:, 2])
    ) / den
    return (u * a[:, 1] + w * b[:, 1] + (1 - u - w) * c[:, 1])[
        (u >= -1e-5) & (w >= -1e-5) & (u + w <= 1.00001)
    ]


SIDE_FLIGHTS = {"11476", "11621", "1590"}
WALK = {
    "station",
    "Paving",
    "Sidewalk",
    "Path",
    "Walk",
    "Foot",
    "Border",
    "Cobbles",
    "Marking",
    "Kerb",
    "Stone",
    "SandRoad",
}
DIR = Path(__file__).parent
DEST = core.OUT / "reveals.bin"


def identify(rows):
    byplace = defaultdict(list)
    for slug, hid, x, y, z, a, b, w, *rail in rows:
        # Unit length matters when clipping metre-wide treads far from origin.
        s = math.hypot(a, b)
        byplace[slug].append([slug, hid, tuple(rail), x, y, z, a / s, b / s, w])
    return byplace


def world(row, u, d, h):
    x, y, z, a, b = row[3:8]
    return [x + a * u - b * d, y + h, z + b * u + a * d]


def candidates(rows):
    for file, pos, key, v, n, c in streams(rows[0][0]):
        if key not in WALK and key != "Asphalt":
            continue
        lo, hi = v.min((0, 1)), v.max((0, 1))
        nearby = [
            r
            for r in rows
            if lo[0] - 6 < r[3] < hi[0] + 6 and lo[2] - 6 < r[5] < hi[2] + 6
        ]
        if not nearby:
            continue
        x, z = v[:, :, [0, 2]].min(1).T
        xx, zz = v[:, :, [0, 2]].max(1).T
        for r in nearby:
            if key == "Asphalt" and r[1] not in ("1858", "1557"):
                continue
            cx, _cy, cz = r[3:6]
            sel = np.flatnonzero(
                (x < cx + 6) & (xx > cx - 6) & (z < cz + 6) & (zz > cz - 6)
            )
            if len(sel):
                yield (
                    r,
                    (file, pos, len(v)),
                    key,
                    sel,
                    v[sel].astype(float),
                    n[sel],
                    c[sel],
                )


def colour(rgb):
    return np.tile([*rgb, 1.0], (3, 1))


def quad(out, a, b, c, d, rgb):
    out.extend([([a, b, c], colour(rgb)), ([a, c, d], colour(rgb))])


def stairs(row, end, level, width, n, rise, out, wall, depth):
    # Front landing and a flight rising away from the entrance.
    # Treads finish at the same level as the upper paving.
    half = width * 0.5
    # Three courts are approached sideways, along a raised drive or pavement.
    turn = {"1709": 1, "1710": 1, "17710": -1}.get(row[1])
    extra = 0.68 if turn else 0.0
    back = end + extra

    def at(u, d, h):
        return world(row, u, d, h)

    top = (0.651, 0.552, 0.432)
    shade = (0.462, 0.372, 0.287)
    soil = min(-0.38, level - 0.2)
    h0 = level - n * rise
    for k in range(n + 1):
        first = -0.09 if not k else end - (n + 1 - k) * depth
        last = back if n == k else end - (n - k) * depth
        y = h0 + k * rise
        # Top normal faces the sky in Godot's clockwise convention.
        edge = first + 0.031
        quad(
            out,
            at(-half, first, y),
            at(half, first, y),
            at(half, edge, y),
            at(-half, edge, y),
            (0.716, 0.627, 0.495) if k else top,
        )
        quad(
            out,
            at(-half, edge, y),
            at(half, edge, y),
            at(half, last, y),
            at(-half, last, y),
            top,
        )
        if k:
            quad(
                out,
                at(-half, first, y - rise),
                at(half, first, y - rise),
                at(half, first, y),
                at(-half, first, y),
                shade,
            )
        else:
            quad(
                out,
                at(-half, first, soil),
                at(half, first, soil),
                at(half, first, y),
                at(-half, first, y),
                shade,
            )
        for sign in (-1, 1):
            u = half * sign
            quad(
                out,
                at(u, first, soil),
                at(u, last, soil),
                at(u, last, y),
                at(u, first, y),
                shade,
            )
    end = back
    quad(
        out,
        at(half, end, soil),
        at(-half, end, soil),
        at(-half, end, level),
        at(half, end, level),
        shade,
    )
    # Narrow stone caps and cheeks hold the old pavement level at both sides.
    for sign in (-1, 1):
        if turn:
            end = back - (depth + extra) if turn == sign else back
            wall = [(-0.09, level + 0.045), (end, level + 0.045)]
        a = half * sign
        b = (half + 0.115) * sign
        for i in range(len(wall) - 1):
            t, h = wall[i]
            d, k = wall[i + 1]
            if row[1] in SIDE_FLIGHTS and sign == 1 and i == 0:
                # Leave the inside edge of the corner landing open at the door.
                continue
            quad(out, at(a, t, h), at(b, t, h), at(b, d, k), at(a, d, k), top)
            for edge in [a, b]:
                quad(
                    out,
                    at(edge, t, soil),
                    at(edge, d, soil),
                    at(edge, d, k),
                    at(edge, t, h),
                    shade,
                )
            if not i:
                quad(
                    out, at(a, t, soil), at(b, t, soil), at(b, t, h), at(a, t, h), shade
                )
            if i == len(wall) - 2:
                quad(
                    out, at(a, d, soil), at(b, d, soil), at(b, d, k), at(a, d, k), shade
                )

        # Cap high drops with a slim painted guard and a timber handrail.
        if abs(level) < 0.6:
            continue
        u = (a + b) * 0.5

        def rail(d0, d1, y0, y1, h, w, color, u=u):
            ring = []
            for d, y in ((d0, y0), (d1, y1)):
                ring.append(
                    [at(u + x, d, y + v) for x, v in [(-w, 0), (w, 0), (w, h), (-w, h)]]
                )
            for j in range(4):
                quad(out, ring[0][j - 1], ring[0][j], ring[1][j], ring[1][j - 1], color)
            quad(out, *ring[0], color)
            quad(out, *ring[1][::-1], color)

        steel = (0.107, 0.136, 0.153)
        oak = (0.424, 0.243, 0.117)
        first = 1.4 if row[1] in SIDE_FLIGHTS and sign == 1 else 0.09
        last_post = end - 0.09
        if row[2]:
            # The shell already supplies the inclined handrail. Terminate
            # the horizontal guard where the sloping rail clears the coping.
            # Survey values are the rail's inner setback and gradient.
            setback, gradient = row[2]
            exposed = setback + max(0.0, (level + 0.05 - 0.95) / gradient)
            last_post = min(last_post, exposed - 0.06)
        stops = list(
            np.linspace(first, last_post, 1 + math.ceil((last_post - first) / 1.04))
        )
        if level < 0:
            stops = sorted([*stops, end - depth * n])

        def base(d, wall=wall):
            return np.interp(d, *zip(*wall))

        for t in stops:
            y = base(t)
            rail(t - 0.024, t + 0.024, y - 0.025, y - 0.025, 0.805, 0.024, steel)
            rail(t - 0.04, t + 0.04, y - 0.018, y - 0.018, 0.10, 0.04, steel)
        for t, d in itertools.pairwise(stops):
            for lift in (0.29, 0.54):
                rail(t, d, base(t) + lift, base(d) + lift, 0.028, 0.015, steel)
            rail(t, d, base(t) + 0.77, base(d) + 0.77, 0.053, 0.038, oak)

    if turn:
        # A perpendicular return guards the exposed edge of the landing.
        def crossbar(l, r, d, y, h, w, color):
            sides = []
            for x in (l, r):
                sides.append(
                    [at(x, d + z, y + k) for z, k in [(-w, 0), (w, 0), (w, h), (-w, h)]]
                )
            for j in range(4):
                quad(
                    out,
                    sides[0][j - 1],
                    sides[0][j],
                    sides[1][j],
                    sides[1][j - 1],
                    color,
                )
            for ring in sides:
                quad(out, *ring, color)

        for x in (-half + 0.06, 0, half - 0.06):
            crossbar(x - 0.027, x + 0.027, back - 0.05, level, 0.816, 0.027, steel)
        for lift in (0.335, 0.585):
            crossbar(-half, half, back - 0.05, level + lift, 0.03, 0.016, steel)
        crossbar(-half, half, back - 0.05, level + 0.815, 0.054, 0.038, oak)


def clip(v, col, shape):
    # Clip every intersecting face against the stair footprint. Vertical
    # kerb faces have zero plan area but also need a physical return.
    corners = np.asarray(shape.exterior.coords)[:4]
    src = np.column_stack((v, col))
    out = []
    for a, b in zip(corners, np.roll(corners, -1, axis=0)):
        dx, dz = b - a
        sign = (src[:, 2] - a[1]) * dx - (src[:, 0] - a[0]) * dz
        if max(sign) < 0.00001:
            return None
        if min(sign) >= 0:
            continue
        inside = []
        outside = []
        for i, s in enumerate(sign):
            t = sign[i - 1]
            if (s < 0) != (t < 0):
                crossing = src[i - 1] + (src[i] - src[i - 1]) * (t / (t - s))
                inside.append(crossing)
                outside.append(crossing)
            (inside if s >= 0 else outside).append(src[i])
        for j in range(2, len(outside)):
            tri = np.array([outside[0], outside[j - 1], outside[j]])
            out.append((tri[:, :3], tri[:, 3:]))
        src = np.array(inside)
    return out


def design(row, parts):
    name = row[0] + "/" + row[1]
    tiles = [
        (key, close_triangles(v, row, 4.5))
        for _, key, ids, v, _, _ in parts
        if key not in ("Stone", "Kerb", "Marking")
    ]
    if not tiles:
        return
    tiles = [(k, t) for k, t in tiles if len(t)]
    if not tiles:
        return
    deck = np.concatenate([t for k, t in tiles])

    def at(d, u=0):
        h = heights(deck, u, d)
        return h.max() if h.size else None

    # Restricted entrances: avoid crossing the opposite kerb or the track.
    compact = {
        "leaf/1590": (8, 3.70, 1.39, 1.74, 0.275),
        "leaf/1557": (6, 3.0, 1.06, 1.69, 0.30),
        "leaf/1858": (16, 5.20, 2.77, 1.69, 0.25),
        "sandpost/11349": (19, 6.14, -3.40, 1.22, 0.26),
        "westbay/11476": (6, 3.12, 1.07, 1.56, 0.28),
        "aurora/2010": (0, 1.96, 0, 1.25, 0.30),
        "cloud/4779": (5, 2.70, 0.83, 1.30, 0.30),
        "aurora/11621": (7, 3.40, 1.15, 1.90, 0.28),
        "oasis/5794": (2, 2.58, 0.253, 1.32, 0.3),
        "qiaotou/2446": (1, 1.16, 0.145, 1.32, 0.3),
        "crane/222": (4, 2.40, 0.68, 2.42, 0.30),
        "indigo/12440": (3, 3.44, 0.44, 1.33, 0.30),
        "oldcity/9030": (1, 0.295, 0.155, 1.25, 0.16),
        "oldcity/9268": (3, 1.16, 0.507, 1.32, 0.25),
        "oldcity/9295": (4, 1.88, 0.627, 1.32, 0.26),
        "oldcity/9303": (3, 1.16, 0.524, 1.32, 0.25),
        "fishnet/11536": (0, 1.04, 0.0, 1.35, 0.30),
        "dukou/11210": (1, 1.36, 0.136, 1.24, 0.30),
        "leaf/1710": (9, 3.39, 1.51, 1.29, 0.25),
        "leaf/1709": (11, 3.54, 2.01, 1.29, 0.235),
        "leaf/17710": (8, 2.91, 1.52, 1.29, 0.245),
        "sheaves/8008": (5, 2.73, 0.797, 1.28, 0.30),
        "sheaves/8024": (4, 2.43, 0.66, 1.26, 0.30),
        "westbay/2006": (10, 3.97, 1.724, 1.26, 0.28),
        "bamboo/13006": (3, 2.41, 0.518, 1.26, 0.34),
        "cloud/8337": (11, 4.43, 1.84, 1.3, 0.30),
    }
    if name in compact:
        n, end, level, width, depth = compact[name]
        wall = [(-0.09, level + 0.045), (end, level + 0.045)]
        if row[1] in SIDE_FLIGHTS:
            wall.insert(1, (1.32, level + 0.045))
        if level < 0:
            wall = [(-0.09, 0.045), (end - n * depth, 0.045), (end, level + 0.045)]
        return end, level, width, n, level / max(n, 1), wall, depth
    y = at(1.1)
    if y is None:
        y = at(0.68)
    if y is None or not 0.14 < y < 1.9:
        return
    n = max(1, round(y / 0.164))
    options = []
    for j in range(max(n - 3, 1), min(n + 4, 13)):
        for landing in (1.2, 0.92, 0.82, 0.72, 0.62, 0.52, 0.42):
            if landing < 0.82 and j > 2:
                continue
            end = landing + j * 0.30
            level = at(end)
            if level is None:
                continue
            rise = level / j
            if not 0.115 < rise < 0.19:
                continue
            options.append((abs(rise - 0.162) + 0.013 * (1.2 - landing), j, end, level))
    if not options:
        return
    _, n, end, level = min(options)
    width = max(1.25, min(row[8] + 0.19, 1.66))
    rise = level / n
    wall = []
    for d in np.linspace(-0.09, end, 1 + math.ceil((end + 0.09) / 0.35)):
        h = at(d)
        if h is None:
            h = level
        wall.append((d, max(level, min(h, level + 0.16)) + 0.045))
    return end, level, width, n, rise, wall, 0.30


def foundation(row, design, soil):
    end, level, width, n, rise, _wall, depth = design
    x, y, z, a, b = row[3:8]
    xx, zz = round(x), round(z)
    for i in range(xx - 7, xx + 8):
        for j in range(zz - 7, zz + 8):
            u = (i - x) * a + (j - z) * b
            d = (j - z) * a - (i - x) * b
            if abs(u) > width * 0.5 + 1.12 or d < -1.16 or d > end + 1.05:
                continue
            h = max(0, min(level, (d - 1.19 - end + n * depth) / depth * rise))
            if row[1] in ("8008", "8024", "2446", "757", "5794", "13006"):
                # Soil immediately beyond a stand-alone stair is the final
                # tread, so it must not be punched down below the landing.
                h = max(0, min(level, (d - end + n * depth) * rise / depth))
            soil[i, j] = min(soil.get((i, j), 9999.0), y + h - 0.11)


def write_soil(soil):
    atlas = core.ROOT / "terrain/atlas"
    from scipy.ndimage import map_coordinates

    with (atlas / "full.bin").open("rb") as f:
        dem = core.read(f).reshape(2934, 4668)
    bypage = defaultdict(dict)
    for (x, z), y in sorted(soil.items()):
        i, j = x - 3, z - 3
        for a in {i // 768, (i - 1) // 768}:
            for b in {j // 768, (j - 1) // 768}:
                fn = f"{a}_{b}.bin"
                if not (atlas / fn).is_file():
                    continue
                idx = (j - b * 768) * 769 + i - a * 768
                bypage[fn][idx] = (x, z, y)
    extra = defaultdict(dict)
    for name in (
        "rooms/soil",
        "rooms/thresholds",
        "rooms/crossing56",
        "outland/grade",
        "terraces/soil",
    ):
        src = core.ROOT / ("terrain/" + name + ".bin")
        if not src.is_file():
            continue
        bank = src.read_bytes()
        cur = 0
        while cur < len(bank):
            path, length = struct.unpack_from("<16sI", bank, cur)
            cur += 20
            page = path.split(b"\0")[0].decode()
            if page in bypage:
                extra[page].update(
                    (k, h)
                    for k, h in struct.iter_unpack("<If", bank[cur : cur + length * 8])
                    if k in bypage[page]
                )
            cur += length * 8
    data = bytearray()
    for page, values in bypage.items():
        with (atlas / page).open("rb") as f:
            lift = core.read(f)
        x, z, y = np.array(list(values.values())).T
        offset = y - map_coordinates(dem, ((z - 3) / 6, (x - 3) / 6), order=1)
        keep = [
            (idx, h)
            for idx, h in zip(values, offset)
            if h < extra[page].get(idx, lift[idx])
        ]
        if keep:
            data.extend(struct.pack("<16sI", page.encode(), len(keep)))
            for record in keep:
                data.extend(struct.pack("<If", *record))
    (core.ROOT / "terrain/rooms/sill_grade.bin").write_bytes(data)


def build(rows):
    soil = {}
    records = defaultdict(dict)
    bank = bytearray()
    for slug, gates in identify(rows).items():
        areas = defaultdict(list)
        patches = defaultdict(dict)
        added = defaultdict(list)
        for row, tag, key, ids, v, n, c in candidates(gates):
            areas[tuple(row)].append((tag, key, ids, v, n, c))
        for row in gates:
            parts = areas[tuple(row)]
            fit = design(row, parts)
            if not fit:
                print(slug, row[1], "skip")
                continue
            end, level, width, n, rise, wall, depth = fit
            if row[1] in SIDE_FLIGHTS:
                # Side flights along narrow pavements keep the kerb intact.
                row = list(row)
                a, b = row[6:8]
                row[3:6] = world(row, -0.65, 0.70 if row[1] == "11476" else 0.75, 0)
                row[6:8] = b, -a
            shape = sh.Polygon(
                [
                    np.array(world(row, u, d, 0))[[0, 2]]
                    for u, d in (
                        (
                            -width * 0.5,
                            (-0.09 if row[1] in SIDE_FLIGHTS else -1.1),
                        ),
                        (
                            width * 0.5,
                            (-0.09 if row[1] in SIDE_FLIGHTS else -1.1),
                        ),
                        (width * 0.5, end),
                        (-width * 0.5, end),
                    )
                ]
            )
            targets = []
            for tag, key, ids, v, normals, col in parts:
                if key == "Stone" or (key == "station" and slug != "crane"):
                    continue
                t = close_triangles(v, row, 5.0)
                if not len(t):
                    continue
                lo = v[:, :, 1].min(1)
                hi = v[:, :, 1].max(1)
                good = (hi > row[4] + min(level, 0) - 0.3) & (
                    lo < row[4] + max(2.0, level + 0.7)
                )
                if not good.any():
                    continue
                selection = np.flatnonzero(good)
                selected = selection[
                    sh.intersects(
                        sh.envelope(sh.polygons(v[good][:, :, [0, 2]])), shape
                    )
                ]
                for i in selected:
                    j = ids[i]
                    old = patches[tag].get(j, [(v[i], col[i])])
                    revised = []
                    for tri, c in old:
                        cut = clip(tri, c, shape)
                        if cut is None:
                            revised.append((tri, c))
                        else:
                            revised.extend(cut)
                            targets.append(tag)
                    patches[tag][j] = revised
            if not targets:
                continue
            foundation(row, fit, soil)
            stairs(row, end, level, width, n, rise, added[targets[0]], wall, depth)
            print(slug, row[1], n, round(end, 3), round(level, 3), round(rise, 3))
        for tag, patch in patches.items():
            name, pos, total = tag
            # Retain original runs. Append cut tile faces plus step geometry.
            runs = []
            head = 0
            for i in sorted(patch):
                if i > head:
                    runs.append([int(head), int(i)])
                head = i + 1
            if head < total:
                runs.append([int(head), int(total)])
            faces = added[tag] + [p for tri in patch.values() for p in tri]
            if not faces:
                verts = normals = col = np.array([], dtype="<f4")
            else:
                verts = np.asarray([f[0] for f in faces], dtype="<f4")
                col = np.asarray([f[1] for f in faces], dtype="<f4")
                normal = np.cross(verts[:, 2] - verts[:, 0], verts[:, 1] - verts[:, 0])
                good = np.linalg.norm(normal, axis=1) > 1e-6
                normal = normal[good]
                verts = verts[good]
                col = col[good]
                normal /= np.linalg.norm(normal, axis=1)[:, None]
                normals = np.repeat(normal, 3, axis=0)
            records[name][pos] = [int(total), len(bank), len(verts), runs]
            for a in (verts, normals, col):
                bank.extend(a.tobytes())
    raw = json.dumps(records, separators=(",", ":")).encode()
    DEST.write_bytes(struct.pack("<I", len(raw)) + raw + bank)
    write_soil(soil)


if __name__ == "__main__":
    build(json.loads(DIR.joinpath("street_reveals.json").read_bytes()))
