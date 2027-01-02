"""Bake the settled depth and visible coverage of Yukigasa's ground only.
No terrain vertices, doors, houses, roads or existing banks are rebaked.
"""

import json
import subprocess
import zlib

import numpy as np
import shapely as sh
from doorway_walk import entrances
from ground48 import packets
from PIL import Image, ImageDraw
from places import OUT, ROOT, read
from scipy.ndimage import (
    distance_transform_edt,
    gaussian_filter,
    map_coordinates,
    maximum_filter,
)

REV = "f26bba94"
ORIGIN = (21384, 5820)
LIMIT = (22416, 6810)
N = 2  # half-metre cover, metre collision vertices
SIZE = tuple((b - a) * N + 1 for a, b in zip(ORIGIN, LIMIT))
BASE = ROOT / "terrain/atlas"


def source(file):
    return json.loads(
        subprocess.check_output(
            ["git", "-c", "gc.auto=0", "show", REV + ":docs/design/world/codex/" + file]
        )
    )


def features(layer, outside=False):
    name = ("城外/全图/" if outside else "雪笠村/地图/") + layer + ".geojson"
    for k in source(name)["features"]:
        geom = sh.geometry.shape(k["geometry"])
        if outside and not sh.intersects(geom, sh.box(*ORIGIN, *LIMIT)):
            continue
        yield k["properties"], geom if geom.is_valid else sh.make_valid(geom)


def raster(items):
    canvas = Image.new("L", SIZE)
    brush = ImageDraw.Draw(canvas)
    shift = np.array(ORIGIN)

    def flat(xy):
        return np.rint((np.asarray(xy)[:, :2] - shift) * N).astype(int).ravel().tolist()

    def add(g):
        if g.is_empty:
            return
        if g.geom_type == "Polygon":
            brush.polygon(flat(g.exterior.coords), fill=1)
            for ring in g.interiors:
                brush.polygon(flat(ring.coords), fill=0)
        else:
            for piece in sh.get_parts(g):
                if piece.geom_type in ("Polygon", "MultiPolygon"):
                    add(piece)

    for g in items:
        add(g)
    return np.array(canvas, dtype=bool)


def raster_faces(items):
    canvas = Image.new("L", SIZE)
    brush = ImageDraw.Draw(canvas)
    for t in items:
        coords = np.rint((t[:, :, [0, 2]] - ORIGIN) * N).astype(int).reshape(-1, 6)
        for tri in coords.tolist():
            brush.polygon(tri, fill=1)
    return np.array(canvas, dtype=bool)


def grade():
    z, x = np.mgrid[ORIGIN[1] : LIMIT[1] + 1, ORIGIN[0] : LIMIT[0] + 1]
    with (BASE / "full.bin").open("rb") as f:
        relief = read(f).reshape(2934, 4668)
    bed = map_coordinates(relief, [(z - 3) / 6.0, (x - 3) / 6.0], order=1)
    for i in range(27, 30):
        for j in (7, 8):
            path = BASE / f"{i}_{j}.bin"
            if not path.exists():
                continue
            with path.open("rb") as f:
                lift = read(f).reshape(769, 769)
            u = x - 3 - i * 768
            v = z - 3 - j * 768
            ok = (u >= 0) & (u < 768) & (v >= 0) & (v < 768)
            bed[ok] += lift[v[ok], u[ok]]
    return bed


def smooth(a, b, t):
    x = np.clip((t - a) / (b - a), 0.0, 1.0).astype("f")
    return x * x * (3.0 - 2.0 * x)


def distance(mask):
    return distance_transform_edt(~mask).astype("f") / N


def make():
    bounds = source("共用/空地/程序/地区范围.json")["雪笠村"]
    assert bounds == [21534, 5970, 22266, 6660]
    z, x = np.mgrid[: SIZE[1], : SIZE[0]].astype("f") / N
    x += ORIGIN[0]
    z += ORIGIN[1]
    d = np.hypot(
        np.maximum(0, np.abs(x - 21900) - 366), np.maximum(0, np.abs(z - 6315) - 345)
    )
    rng = np.random.default_rng(48179)

    def noise(scale):
        a = gaussian_filter(rng.normal(size=x.shape).astype("f"), scale)
        return np.tanh(a / a.std())

    soft = noise(12)
    grain = noise(2.2)
    feather = 1 - smooth(0, 150, d)
    # Covered ground, isolated clumps and exposed tips out to 150 m.
    islands = smooth(0.03, 0.75, feather + 0.28 * soft + 0.09 * grain)
    fringe = feather * (0.24 + 0.76 * islands)
    coat = smooth(0, 0.32, feather) * islands
    slope = -np.gradient(gaussian_filter(grade(), 1.35), axis=0)
    slope = map_coordinates(slope, [z - ORIGIN[1], x - ORIGIN[0]], order=1)
    south = smooth(0.025, 0.12, slope)
    thickness = 0.35 - 0.1 * south + 0.012 * soft + 0.008 * grain
    roads = [g for _, g in features("路面")]
    pavement = sh.union_all(roads)
    outside = [
        g.buffer(q.get("width", 3) * 0.5 + 0.12) for q, g in features("道路", True)
    ]
    outside.extend(g.buffer(2.4) for _, g in features("铁路", True))
    plots = list(features("地块"))
    fields = [g for q, g in plots if q["kind"].startswith("paddy")]
    reserve = [
        g
        for q, g in plots
        if q["kind"]
        in (
            "walk",
            "parking",
            "pkwalk",
            "dvp",
            "dvg",
            "dvs",
            "deck",
            "stall_a",
            "stall_s",
        )
    ]
    dry = raster(roads + outside + fields + reserve)
    dry |= raster_faces(
        t
        for addr, k, t in packets("kasa", {"earth", "streets", "yards", "fixtures"})
        if k
        in {
            "Paving",
            "Asphalt",
            "Kerb",
            "Sidewalk",
            "TideStone",
            "Pebble",
            "PebbleWide",
            "SandRoad",
            "Field",
            "RiceMirror",
            "Bund",
        }
    )
    # Wet areas include the creek strips and in-world canal quads.
    water = raster(
        [g for _, g in features("水面", True)]
        + [g for _, g in features("水面")]
        + [g for q, g in plots if q["kind"] == "water"]
        + [
            g.buffer(0.48 if q["kind"] == "brook" else 0.24)
            for q, g in features("线状物")
            if q["kind"] in ("brook", "swale")
        ]
    )
    water |= raster_faces(t for _, k, t in packets("kasa", {"earth"}) if k == "Water")
    houses = list(features("房子"))
    assert len(houses) == 75
    cover = raster([g for _, g in houses])
    # The visible thatch outline includes porches and side storage overhangs.
    cover |= raster_faces(t for _, k, t in packets("kasa", {"houses"}) if k == "Thatch")
    windows = raster_faces(
        t for _, k, t in packets("kasa", {"houses"}) if k == "Windows"
    )
    aisles = []
    for q, g in houses:
        if q.get("door"):
            door = sh.Point(q["door"])
            aisles.append(sh.shortest_line(door, pavement).buffer(0.60))
    gates, _ = entrances("kasa")
    for uid, u, _, v, a, b, *rest in gates:
        start = sh.Point(u, v)
        approach = sh.Point(u - 2 * b, v + 2 * a)
        # Ensure a gap in the bank for each actual threshold, even on sheds
        # with no door symbol on the schematic.
        aisles.append(sh.LineString([start, approach]).buffer(0.60))
        link = sh.shortest_line(approach, pavement)
        if link.length <= 14:
            aisles.append(link.buffer(0.60))
        # 294 lacks a map door. Follow its existing successful bend around
        # the side plot, without extending or surfacing a new street.
        if uid == "294":
            aisles.append(
                sh.LineString(
                    [
                        start,
                        (21747.5, 6128.0),
                        (21753.2, 6135.4),
                        (21760.1, 6142.3),
                        (21760.2, 6150.9),
                        (21759.1, 6158.9),
                    ]
                ).buffer(0.60)
            )
        if uid == "302":
            aisles.append(
                sh.LineString(
                    [
                        start,
                        (21708.9, 6209.8),
                        (21707.0, 6212.7),
                        (21699.2, 6212.7),
                        (21697.6, 6207.2),
                    ]
                ).buffer(0.60)
            )
    path = raster(aisles)
    edge = distance(dry)
    eave = distance(cover)
    melt = distance(water)
    lane = distance(path)
    pane = distance(windows)

    # Elevation is sampled on a 1 m diagonal grid. Do not lift a vertex
    # influencing an occupied cell. Colour can wrap closer than a vertex.
    def clear(mask):
        return maximum_filter(mask, size=1 + 2 * N)

    protect = clear(cover | dry | water)
    curb = smooth(1.0, 2.6, edge)
    courtyard = smooth(1.0, 2.4, eave)
    lake = smooth(1.0, 2.0, melt)
    # Keep original roof-slide mounds. Rise into them at the outer eave
    # only in wide gardens, leaving the doors and the window bays clear.
    bank = smooth(1.25, 2.1, eave) * (1 - smooth(2.1, 3.35, eave))
    bank *= smooth(0.9, 2.0, lane) * smooth(1.4, 2.6, pane) * smooth(2.1, 3.7, edge)
    bank *= smooth(1.4, 2.6, melt)
    thick = thickness + (0.78 + 0.11 * soft + 0.08 * grain - thickness) * bank
    thick = 0.03 + (thick - 0.03) * smooth(0.5, 1.8, lane)
    depth = np.where(protect, 0, thick * curb * courtyard * lake * fringe)
    # The corridor is at least 1.20 m wide, including diagonals between samples.
    depth = np.where(clear(path), np.minimum(depth, 0.03), depth)
    # Limit the rise on the last metre before dry strips. Suppress isolated
    # spikes without broadening a drift onto a threshold or a waterway.
    from scipy.ndimage import minimum_filter

    for _ in range(4):
        depth = np.minimum(depth, minimum_filter(depth, size=3) + 0.285)
    # Dry earth at the eaves, a slushy rim where the snow meets a kerb.
    # The already raised road/ice/paddy surfaces still own every hard point.
    tint = (
        coat
        * (0.69 + 0.31 * smooth(0.0, 0.85, edge))
        * smooth(0.15, 1.22, eave)
        * smooth(0, 0.52, melt)
    )
    tint[cover | water] = 0
    packed = np.stack((np.rint(depth * 200), np.rint(tint * 255)), axis=-1).astype("u1")
    # Return the actual camera sample positions used by the runtime check.
    checks = []
    core = (d == 0) & (edge > 5) & (melt > 4) & (eave > 5) & (lane > 3)
    for tag, select in [
        ("open", core & (south == 0) & (np.abs(slope) < 0.02)),
        ("south", core & (south == 1) & (slope < 0.17)),
        ("drift", depth > 0.605),
        (
            "garden",
            raster(g for q, g in plots if q["kind"] in ("yard", "garden", "jgarden"))
            & core,
        ),
        ("outside75", (d == 75) & (edge > 5) & (melt > 4)),
        ("outside150", d == 150),
    ]:
        ids = np.argwhere(select[::N, ::N])
        if not len(ids):
            continue
        t = ids[len(ids) // 2]
        j, i = t
        row = [
            tag,
            int(i + ORIGIN[0]),
            int(j + ORIGIN[1]),
            float(packed[j * N, i * N, 0]) / 200,
        ]
        print(row, len(ids))
        checks.append(row)
    for k, mask in [("dry", dry), ("water", water), ("eave", cover), ("entry", path)]:
        high = maximum_filter(packed[::N, ::N, 0], size=3)
        print(
            k,
            "pixels",
            mask.sum(),
            "nearby vertex mm",
            int(high[mask[::N, ::N]].max()) * 5,
        )
        if k != "entry":
            assert not high[mask[::N, ::N]].any()
        else:
            assert high[mask[::N, ::N]].max() <= 6
    print(
        "doors",
        len(gates),
        "atlas",
        packed.shape,
        "drift m",
        packed[:, :, 0].max() / 200.0,
    )
    return packed, checks


def level_entry():
    """Keep the existing 298 threshold. A 25 mm fill covers its low return."""
    import struct

    name = "28_8.bin"
    with (BASE / name).open("rb") as file:
        lift = read(file).reshape(769, 769)
    content = bytearray(struct.pack("<16sI", name.encode(), 4))
    for z in (6330, 6331):
        for x in (21732, 21733):
            i, j = x - 21507, z - 6147
            new = float(lift[j, i]) + 0.025
            print("298 dry fill", x, z, round(new, 4))
            content.extend(struct.pack("<If", j * 769 + i, new))
    (OUT / "kasa298_grade.bin").write_bytes(content)


if __name__ == "__main__":
    level_entry()
    array, checks = make()
    data = zlib.compress(array.tobytes(), 7)
    print("compressed", len(data))
    (OUT / "kasa_snow.bin").write_bytes(data)
