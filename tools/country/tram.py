"""Bake #740 street rails against the shipped street decks. No map extrapolation."""

import csv
import json
import struct
import subprocess
from collections import defaultdict

import numpy as np
import shapely as sh
from places import ROOT, compress, read, read_json
from scipy.ndimage import map_coordinates

REV = "abdefbde"
OUT = ROOT / "terrain/tram"
DOC = ROOT.parent / "docs/design/godot3d/homes/rail38/tram"
TOWNS = {"星川": "star", "灯河港": "fogport"}


def source(name):
    return json.loads(
        subprocess.check_output(
            ["git", "-c", "gc.auto=0", "show", f"{REV}:docs/design/world/codex/{name}"],
            cwd=ROOT.parent,
        )
    )


def routes(town):
    parts = {
        r["线状物序号"]: r
        for r in source("共用/电车/电车轨.json")["段"]
        if r["地方"] == town
    }
    for index, item in enumerate(source(town + "/地图/线状物.geojson")["features"]):
        kind = item["properties"]["kind"]
        if kind not in ("tram", "tram1"):
            continue
        if kind == "tram":
            route = parts.pop(index)
            for key in ("甲轨", "乙轨"):
                yield index, key, sh.LineString(route[key]), route
        else:
            yield (
                index,
                "单轨",
                sh.remove_repeated_points(
                    sh.LineString(item["geometry"]["coordinates"])
                ),
                {},
            )
    assert not parts


class Road:
    def __init__(self, slug, cuts=None):
        if cuts is None:
            cuts = {}
        home = ROOT / "town" / slug
        self.slug = slug
        town = read_json(home / "earth.json")
        self.origin = np.array(town["origin"], int)
        with (home / "ground.bin").open("rb") as f:
            read(f, False)
            self.ground = read(f).copy().reshape(np.add(town["size"][::-1], 1))
        faces = []
        labels = []
        for kind in ("streets", "earth"):
            with (home / (kind + "00.bin")).open("rb") as f:
                for label, _ in read_json(home / (kind + ".json"))["streams"][0]:
                    selected = label in (
                        "Asphalt",
                        "Paving",
                        "SandRoad",
                        "OldPavers",
                        "Sidewalk",
                        "Path",
                        "Stone",
                        "Kerb",
                    )
                    pos = f.tell()
                    v = read(f, selected)
                    if kind == "streets" and pos in cuts:
                        v = cuts[pos]
                    for _ in range(3):
                        read(f, False)
                    if not selected:
                        continue
                    v = v.reshape(-1, 3, 3).astype("f8")
                    a, b, c = v.transpose(1, 0, 2)
                    v = v[np.cross(c - a, b - a)[:, 1] > 1.0e-6]
                    faces.append(v)
                    labels.extend([kind[0] + label] * len(v))
        self.v = np.concatenate(faces)
        self.labels = np.array(labels)
        self.tree = sh.STRtree(sh.polygons(self.v[:, :, [0, 2]]))

    def at(self, p):
        z, select = self.raw(p)
        x, y = p.T
        # At millimetre cracks between the kerb and the road, use the two
        # sides of the joint, not the top of its near-vertical closing face.
        overlap = (
            ((abs(x - 25404) < 8) & (abs(y - 9762) < 12))
            | ((abs(x - 24168) < 32) & (abs(y - 13250) < 37))
            | ((abs(x - 24434) < 6) & (abs(y - 13366) < 8))
        )
        if overlap.any():
            local = p[overlap]
            nearby = np.median(
                [
                    self.raw(local + [u, v])[0]
                    for u, v in (
                        (0.0, 0.032),
                        (0.032, 0.0),
                        (0.0, -0.032),
                        (-0.032, 0.0),
                        (0.023, 0.023),
                        (0.023, -0.023),
                        (-0.023, 0.023),
                        (-0.023, -0.023),
                    )
                ],
                axis=0,
            )
            z[overlap] = np.where(abs(z[overlap] - nearby) > 0.015, nearby, z[overlap])
        return z, select

    def raw(self, p):
        z = map_coordinates(
            self.ground, (p - self.origin).T[::-1], order=1, mode="nearest"
        ).astype("f8")
        select = np.full(len(p), "terrain", dtype="<U12")
        i, j = self.tree.query(sh.points(p), predicate="intersects")
        a, b, c = self.v[j].transpose(1, 0, 2)
        n = np.cross(c - a, b - a)
        h = (
            a[:, 1]
            - ((p[i, 0] - a[:, 0]) * n[:, 0] + (p[i, 1] - a[:, 2]) * n[:, 2]) / n[:, 1]
        )
        np.maximum.at(z, i, h)
        take = h >= z[i]
        select[i[take]] = self.labels[j[take]]
        x, s = p.T
        # A couple of centimetre-scale gaps between the roundabout curb and
        # paving expose the ground below. Continue the adjacent paved grade.
        hole = np.flatnonzero(
            (select == "terrain")
            & (x > 24130)
            & (x < 24202)
            & (s > 13215)
            & (s < 13293)
        )
        if len(hole):
            z[hole] = self.approach(x[hole], s[hole])
        if self.slug == "star":
            floor = (x <= 25373.0) & (x >= 25332.0) & (s >= 9715.5) & (s <= 9744.5)
            z[floor] = 11.5
            approach = (x > 25373.0) & (x < 25374.0) & (s >= 9715.0) & (s <= 9745.0)
            z[approach] += 0.025 * (25374.0 - x[approach])
        else:
            floor = (s >= 13403.0) & (s <= 13435.6) & (x >= 24423.9) & (x <= 24449.9)
            z[floor] = 13.0
            approach = (s < 13403.0) & (s > 13402.0) & (x >= 24423.9) & (x <= 24449.9)
            z[approach] += 0.025 * (s[approach] - 13402.0)
        select[floor] = "slab"
        return z, select


def seam_cuts(slug, axes, records, body):
    # Drop the sidewalk only where a streetcar crosses it. A smooth shoulder
    # replaces the vertical reveal over 1.85 m either side of a 2.7 m throat.
    selected = (1740,) if slug == "star" else (549, 550, 559, 555)
    fragments = []
    for i, _, line, _ in axes:
        if i in selected:
            if i == 555:
                from shapely.ops import substring

                line = substring(line, 0, 12)
            fragments.append(line)
    strip = sh.MultiLineString(fragments)
    home = ROOT / "town" / slug
    path = "town/" + slug + "/streets00.bin"
    cuts = {}
    from scipy.interpolate import LinearNDInterpolator

    prior = Road(slug)
    surf = prior.v[np.isin(prior.labels, ["sAsphalt", "sOldPavers"])].reshape(-1, 3)
    if slug == "star":
        surf = surf[(abs(surf[:, 0] - 25404) < 32) & (abs(surf[:, 2] - 9760) < 48)]
    else:
        surf = surf[(abs(surf[:, 0] - 24290) < 216) & (abs(surf[:, 2] - 13300) < 150)]
    field = LinearNDInterpolator(surf[:, [0, 2]], surf[:, 1])
    with (ROOT / path).open("rb") as fp:
        for label, ref in read_json(home / "streets.json")["streams"][0]:
            pos = fp.tell()
            take = label in ("Sidewalk", "Kerb", "Marking", "Drain")
            v = read(fp, take)
            for j in range(3):
                read(fp, False)
            if not take:
                continue
            old = v.reshape(-1, 3, 3)
            p = old.reshape(-1, 3)
            ids = np.flatnonzero(
                (
                    (p[:, 0] > 25394)
                    & (p[:, 0] < 25412)
                    & (p[:, 2] > 9745)
                    & (p[:, 2] < 9778)
                )
                if slug == "star"
                else (
                    (
                        (p[:, 0] > 24136)
                        & (p[:, 0] < 24200)
                        & (p[:, 2] > 13212)
                        & (p[:, 2] < 13292)
                    )
                    | (
                        (p[:, 0] > 24420)
                        & (p[:, 0] < 24446)
                        & (p[:, 2] > 13352)
                        & (p[:, 2] < 13382)
                    )
                )
            )
            if not len(ids):
                continue
            fit = p.copy()
            d = sh.distance(sh.points(p[ids][:, [0, 2]]), strip)
            w = np.clip((3.4 - d) / 1.85, 0.0, 1.0)
            w = w * w * (3.0 - 2.0 * w)
            # The imported raised footway is 12 cm above carriageway level.
            x, y, z = p[ids].T
            h = field(x, z)
            if slug == "star":
                h.fill(12.0)
            else:
                # Eastern tracks end just outside the apron; continue the
                # longitudinal pitch to the far edge of the crossing.
                apron = x > 24420
                h[apron] = np.clip(
                    11.629 + 0.018 * (x[apron] - 24436) - 0.002 * (z[apron] - 13364),
                    11.46,
                    11.656,
                )
                h = np.where(np.isnan(h), y - 0.12, h)
            target = (
                h
                + {"Drain": 0.002, "Marking": 0.015, "Kerb": 0.005, "Sidewalk": 0.001}[
                    label
                ]
            )
            if label in ("Drain", "Marking"):
                # Keep ordinary paint on the street, only lower the dots.
                target = np.minimum(target, y)
            fit[ids, 1] += w * np.clip(target - y, -0.15, 0.13)
            fit = fit.reshape(old.shape)
            which = np.flatnonzero(np.any(old != fit, axis=(1, 2)))
            if not len(which):
                continue
            cuts[pos] = fit
            records[path][str(pos)] = [len(body), len(which), old.nbytes]
            body.extend(which.astype("<u4").tobytes())
            body.extend(fit[which].astype("<f4").tobytes())
    return cuts, field


def soil(slug, road, axes, pages, dem):
    # Carry each dropped crossing to the existing yard. Preserve the last
    # centimetres under the building, where the hall slab covers the soil.
    if slug == "star":
        x, z = np.mgrid[25358:25412, 9711:9769].reshape(2, -1)
    else:
        x, z = np.mgrid[24420:24455, 13358:13416].reshape(2, -1)
    mask = [
        g
        for i, k, g, _ in axes
        if i in (1740, 1741, 1742, 1743, 559, 555, 560, 561, 562)
    ]
    d = sh.distance(sh.points(x, z), sh.MultiLineString(mask))
    w = np.clip((3.3 - d) / 1.9, 0.0, 1.0)
    h = road.ground[z - road.origin[1], x - road.origin[0]]
    if slug == "star":
        adjust = np.where(
            (x > 25396) & (x < 25405),
            np.clip((x - 25396) / 5.5, 0.0, 1.0) * (11.998 - h),
            0.0,
        )
        # Approach slab, converging to 11.50 m at the doorway.
        apron = np.maximum.reduce([25364 - x, x - 25373, 9715 - z, z - 9745])
        factor = np.clip((3.0 - apron) / 3.0, 0.0, 1.0) * (x >= 25364)
        h1 = np.where(apron <= 0, 11.475, 11.492)
        adjust = np.where(factor > 0.0, (h1 - h) * factor, adjust)
        w = np.maximum(w, (factor > 0.0).astype(float))
    else:
        adjust = np.where(
            (z < 13378) & (x > 24432),
            np.clip((13378 - z) / 5.0, 0.0, 1.0)
            * (
                np.clip(
                    11.625 + 0.018 * (x - 24436) - 0.002 * (z - 13364), 11.46, 11.652
                )
                - h
            ),
            0.0,
        )
        apron = np.maximum.reduce([24423.9 - x, x - 24449.9, 13403 - z, z - 13412])
        factor = np.clip((2.6 - apron) / 2.6, 0.0, 1.0) * (z <= 13412)
        h1 = np.where(apron <= 0, 12.975, 12.992)
        adjust = np.where(factor > 0.0, (h1 - h) * factor, adjust)
        w = np.maximum(w, (factor > 0.0).astype(float))
        # Existing ground dips by 0.5 m at the yard fan. Grade all the
        # branching spurs together from the footway to the new forecourt.
        fan = (z >= 13372) & (z < 13403) & (x >= 24434)
        t = np.clip((z - 13372.0) / 31.0, 0.0, 1.0)
        target = 11.605 + 1.386 * t
        adjust = np.where(fan, target - h, adjust)
    k = abs(adjust * w) > 0.0005
    x, z, val = x[k], z[k], (h + adjust * w)[k]
    road.ground[z - road.origin[1], x - road.origin[0]] = val
    base = map_coordinates(dem, [(z - 3) / 6.0, (x - 3) / 6.0], order=1)
    for i, j, height in zip(x, z, val - base):
        key = f"{(i - 3) // 768}_{(j - 3) // 768}.bin"
        assert min((i - 3) % 768, (j - 3) % 768) > 0
        pages[key] += struct.pack("<If", ((j - 3) % 768) * 769 + (i - 3) % 768, height)


def rail_pair(g):
    # Interpolate the supplied controls, never re-offset the street axis.
    # Extra straight knots keep a short street bend from warping a long tangent.
    from scipy.interpolate import CubicHermiteSpline
    from scipy.ndimage import gaussian_filter1d

    p = np.asarray(g.coords)
    if len(p) == 2:
        return [sh.offset_curve(g, 0.718 * j) for j in (-1, 1)]
    d = np.linalg.norm(np.diff(p, axis=0), axis=1)
    s = np.r_[0, np.cumsum(d)]
    long = d > 20.0
    knots = np.sort(np.r_[s, s[:-1][long] + 5.0, s[1:][long] - 5.0])
    base = sh.get_coordinates(sh.line_interpolate_point(g, knots))
    # At 555 three knots are only 15 cm + 6 cm apart and span a 70° kink.
    # Estimate tangents over a finite chord, not a single noisy centimetre.
    ahead = sh.get_coordinates(sh.line_interpolate_point(g, knots + 0.82))
    back = sh.get_coordinates(
        sh.line_interpolate_point(g, np.maximum(knots - 0.82, 0.0))
    )
    tangent = ahead - back
    tangent /= np.linalg.norm(tangent, axis=1, keepdims=True)
    curve = CubicHermiteSpline(knots, base, tangent)
    assert np.max(abs(curve(s) - p)) < 1e-6
    # A short, symmetric normal filter avoids folding the wheel groove back
    # on itself at tiny survey chords. Both rails have exactly the same bias.
    chain = np.linspace(0, s[-1], int(np.ceil(s[-1] / 0.04)) + 1)
    normal = gaussian_filter1d(
        curve(chain, 1), sigma=0.48 / (chain[1] - chain[0]), axis=0, mode="nearest"
    )
    sample = np.unique(np.r_[chain[::5], s])
    smooth = np.column_stack(
        [
            -np.interp(sample, chain, normal[:, 1]),
            np.interp(sample, chain, normal[:, 0]),
        ]
    )
    smooth /= np.linalg.norm(smooth, axis=1, keepdims=True)
    # Keep the central guide exact. On the physical rail faces only, average
    # the steel foot over a short chord at sub-20cm clusters of control points.
    centre = curve(sample)
    if min(d) < 0.2:
        soft = gaussian_filter1d(
            curve(chain), sigma=0.31 / (chain[1] - chain[0]), axis=0
        )
        zone = np.minimum.reduce([abs(sample - s[i]) for i in np.flatnonzero(d < 0.2)])
        use = np.clip(1.0 - zone / 1.2, 0.0, 1.0)[:, None]
        average = np.column_stack(
            [np.interp(sample, chain, soft[:, i]) for i in range(2)]
        )
        centre += (average - centre) * use
    return [
        sh.LineString(centre + 0.718 * j * smooth).simplify(0.0012) for j in (-1, 1)
    ]


def tracks(axes):
    # Keep the survey exactly, adding only short welds where two sources
    # rounded shared endpoints differently (1 cm versus 10 cm).
    lines = {(i, k): line for i, k, line, _ in axes}
    joints = []
    for (i, k), g in lines.items():
        joints.extend(rail_pair(g))
    # Join corresponding tips only. Do not snap adjacent points of a turnout.
    tips = np.array([line.coords[v] for line in joints for v in (0, -1)])
    a, b = sh.STRtree(sh.points(tips)).query(
        sh.points(tips), predicate="dwithin", distance=0.21
    )
    for i, j in zip(a, b):
        dist = np.linalg.norm(tips[i] - tips[j])
        if i < j and dist > 0.0001:
            joints.append(sh.LineString([tips[i], tips[j]]))
    return joints


def faces(lines):
    # A single continuous top surface for the diamonds and turnouts. Use one
    # float32 ULP at x=25km for the precision grid so no edge can re-cross.
    grid = 1.0 / 512.0

    def band(width):
        polys = sh.buffer(lines, width, cap_style="flat", join_style="mitre")
        return sh.union_all(sh.set_precision(polys, grid), grid_size=grid)

    steel = band(0.037)
    groove = sh.difference(band(0.093), steel, grid_size=grid)
    for surface in (groove, steel):
        # Split first. Ear clipping a kilometre-long collinear siding
        # can otherwise emit near-zero-width triangles hundreds of metres long.
        pieces = sh.get_parts(surface)
        for interval in (32.0, 4.0, 0.625):
            geom = sh.segmentize(pieces, interval * 0.36)
            p, i = sh.get_coordinates(geom, return_index=True)
            ids = np.unique(
                np.column_stack([i, np.floor(p / interval).astype(int)]), axis=0
            )
            # Include tiny corner crossings even if no sample falls inside.
            p1 = sh.get_coordinates(geom)
            cur = np.floor(p1 / interval).astype(int)
            both = (
                (cur[1:, 0] != cur[:-1, 0])
                & (cur[1:, 1] != cur[:-1, 1])
                & (i[1:] == i[:-1])
            )
            ids = np.unique(
                np.vstack(
                    [
                        ids,
                        np.column_stack(
                            [i[:-1][both], cur[:-1, 0][both], cur[1:, 1][both]]
                        ),
                        np.column_stack(
                            [i[:-1][both], cur[1:, 0][both], cur[:-1, 1][both]]
                        ),
                    ]
                ),
                axis=0,
            )
            x, y = ids[:, 1:].T * interval
            boxes = sh.box(x, y, x + interval, y + interval)
            pieces = sh.get_parts(
                sh.intersection(pieces[ids[:, 0]], boxes, grid_size=grid)
            )
            pieces = pieces[sh.area(pieces) > 0]
        tri = sh.get_parts(sh.constrained_delaunay_triangles(pieces))
        points = sh.get_coordinates(tri).reshape(-1, 4, 2)[:, :3, :]
        a, b, c = points.transpose(1, 0, 2)
        cross = (b - a)[:, 0] * (c - a)[:, 1] - (c - a)[:, 0] * (b - a)[:, 1]
        points[cross < 0] = points[cross < 0, ::-1]
        yield points[cross != 0]


def build_mesh(axes, road, payload, tiles):
    groups = defaultdict(list)
    for kind, tri in enumerate(faces(tracks(axes))):
        pts, lookup = np.unique(
            tri.reshape(-1, 2).astype("<f4"), axis=0, return_inverse=True
        )
        h, _label = road.at(pts)
        h += 0.020
        arr = np.column_stack((pts[:, 0], h, pts[:, 1])).astype("<f4")
        pos = arr[lookup].reshape(-1, 3, 3)
        page = np.floor(pos.mean(1)[:, [0, 2]] / 96).astype(int)
        cells = page[:, 0] * 1000 + page[:, 1]
        for key in np.unique(cells):
            groups[int(key)].append((kind, pos[cells == key]))
    for key, parts in groups.items():
        data = bytearray()
        for kind, pos in parts:
            colour = ([62, 58, 59, 255], [178, 182, 176, 255])[kind]
            points, index = np.unique(pos.reshape(-1, 3), axis=0, return_inverse=True)
            data += compress(points.tobytes())
            data += compress(index.astype("<i4").tobytes())
            data.extend(bytes(colour))
        tiles.append(
            [key // 1000 * 96 + 48, key % 1000 * 96 + 48, len(payload), len(parts)]
        )
        payload.extend(data)


def report(town, axes, routes_table, bends, entries):
    lines = {(i, key): g for i, key, g, _ in axes}
    for i, key, g, row in axes:
        routes_table.append(
            [
                town,
                i,
                key,
                len(g.coords),
                round(g.length, 3),
                *g.coords[0],
                *g.coords[-1],
            ]
        )
        if i in (1741, 1742, 1743, 560, 561, 562):
            star = i >= 1741
            gate = (
                [9727.75, 9734.65, 9740.45][i - 1741]
                if star
                else [24435.25, 24440.05, 24444.85][i - 560]
            )
            point = (25364.0, gate) if star else (gate, 13412.0)
            assert g.distance(sh.Point(point)) < 1e-7
            entries.append(
                [town, i, 17337 if star else 17336, *point, 11.5 if star else 13.0, 0]
            )
        if not row.get("一次只过一辆"):
            continue
        limits = row["一次只过一辆"][0]
        if i == 552:
            g = sh.LineString(list(g.coords) + list(lines[553, key].coords))
        lo, hi = [g.project(sh.Point(limits[k])) for k in ("从", "到")]
        assert hi > lo
        bends.setdefault(i, []).append(
            [float(np.floor(lo * 1000) / 1000), float(np.ceil(hi * 1000) / 1000)]
        )
        if key == "甲轨":
            print("bend", town, i, limits, flush=True)


def table(name, keys, values):
    with (DOC / (name + ".csv")).open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(keys.split())
        w.writerows(values)


def write(path, index, data):
    header = json.dumps(index, separators=(",", ":")).encode()
    path.write_bytes(struct.pack("<I", len(header)) + header + data)


def bake():
    OUT.mkdir(exist_ok=True)
    DOC.mkdir(exist_ok=True, parents=True)
    with (ROOT / "terrain/atlas/full.bin").open("rb") as fp:
        dem = read(fp).reshape(2934, 4668)
    records = defaultdict(dict)
    patches = bytearray()
    pages = defaultdict(bytearray)
    tiles = []
    payload = bytearray()
    paths, bends, entries = [], {}, []
    for town, slug in TOWNS.items():
        axes = list(routes(town))
        report(town, axes, paths, bends, entries)
        cuts, approach = seam_cuts(slug, axes, records, patches)
        road = Road(slug, cuts)
        road.approach = approach
        soil(slug, road, axes, pages, dem)
        for i, k, g, _ in axes:
            p = sh.get_coordinates(sh.segmentize(g, 0.10))
            h, m = road.at(p)
            j = np.argmax(abs(np.diff(h)))
            if abs(h[j] - h[j + 1]) > 0.024:
                print(i, k, p[j], h[j : j + 2], m[j : j + 2], flush=True)
        build_mesh(axes, road, payload, tiles)
        print(town, len(axes), len(tiles), len(payload), flush=True)
    assert (
        len(paths) == 45
        and len(bends) == 6
        and all(len(v) == 2 for v in bends.values())
    )
    table(
        "tracks", "地区 线状物序号 股道 点数 长度米 起点东 起点南 终点东 终点南", paths
    )
    table("entries", "地区 线状物序号 建筑 门中东 门中南 地坪 轴距门中偏差米", entries)
    (OUT / "bends.json").write_text(
        json.dumps(bends, separators=(",", ":")) + "\n", encoding="utf8"
    )
    write(OUT / "rails.bin", tiles, payload)
    write(ROOT / "terrain/places/tram_grade.bin", records, patches)
    (OUT / "sills.bin").write_bytes(
        b"".join(
            struct.pack("<16sI", k.encode(), len(v) // 8) + v for k, v in pages.items()
        )
    )


if __name__ == "__main__":
    bake()
