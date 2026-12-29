"""After places.py, align both views of crossing 56 to the same built road deck.

Keep the raw district streams and global DEM unchanged. Only lower protruding
nearby lawn samples touching the real road triangles, not the water or the rail.
"""

import json
import struct
import zlib

import numpy as np
import places as core
import shapely as sh
from scipy.ndimage import map_coordinates

ROOT = core.ROOT
TOWN = ROOT / "town/sheaves"
ATLAS = ROOT / "terrain/atlas"
PAGE = "30_18.bin"
CORNER = (23043, 13827)


def deck_and_refs():
    paths, regions = json.loads(
        zlib.decompress((core.OUT / "index.bin").read_bytes()[8:])
    )
    records = set()
    with (core.OUT / "atlas.bin").open("rb") as atlas:
        for r in regions["sheaves"][4]:
            if r[6] == 3:
                continue
            atlas.seek(r[7] + r[8])
            records.update(
                (paths[k][0], offset)
                for k, offset, _, _ in struct.iter_unpack("<4i", atlas.read(r[9] * 16))
            )
    # A retained triangle is identified by its exact horizontal positions.
    # The common overlay only changes heights or removes redundant symbols.
    src = {}
    for layer, path, items, _ in core.sources(TOWN / "earth.json", {}):
        if layer not in ("town_traffic", "fixtures", "streets"):
            continue
        with path.open("rb") as fp:
            for k, _ in items:
                pos = fp.tell()
                need = (
                    path.relative_to(ROOT).as_posix(),
                    pos,
                ) not in records and k in (
                    "Asphalt",
                    "Marking",
                    "Stone",
                    "Timber",
                    "traffic",
                )
                data = core.read(fp, need)
                for _ in range(3):
                    core.read(fp, False)
                if not need:
                    continue
                v = data.reshape(-1, 3, 3)
                src[(path.stem, str(pos), k)] = {
                    tri.tobytes() for tri in v[:, :, [0, 2]]
                }
    refs = {}
    road = []
    with (core.OUT / "junctions.bin").open("rb") as fp:
        for path, pos in sorted(records):
            if path != "terrain/places/junctions.bin":
                continue
            fp.seek(pos)
            v = core.read(fp).reshape(-1, 3, 3)
            near = (abs(v[:, :, 0] - 23269.3).min(1) < 19) & (
                abs(v[:, :, 2] - 14297.3).min(1) < 19
            )
            if not near.any():
                continue
            pts = {tri.tobytes() for tri in v[:, :, [0, 2]]}
            [(layer, addr, key)] = [
                tag for tag, source in src.items() if pts.issubset(source)
            ]
            refs.setdefault(layer, {})[addr] = pos
            if key == "Asphalt":
                road.append(v[near].astype(float))
    assert sum(map(len, refs.values())) == 5 and road
    return np.concatenate(road), refs


def road_lid(road):
    # Every rendered cell touching a road face gets all four corners below
    # that face. This also catches the sliver at the shoulder on a skew road.
    lid = {}
    for tri in road:
        poly = sh.Polygon(tri[:, [0, 2]])
        x, z, u, v = poly.bounds
        if poly.area < 1.0e-5:
            continue
        a, b = np.mgrid[int(x) : int(u) + 1, int(z) : int(v) + 1]
        cells = sh.box(a, b, a + 1, b + 1)
        for i, j in np.argwhere(sh.intersects(poly, cells)):
            for s in (0, 1):
                for t in (0, 1):
                    pt = (int(a[i, j]) + s, int(b[i, j]) + t)
                    if np.hypot(pt[0] - 23269.3, pt[1] - 14297.3) > 16:
                        continue
                    lid[pt] = min(lid.get(pt, 1.0e6), tri[:, 1].min() - 0.046)
    return lid


def bake():
    road, refs = deck_and_refs()
    lid = road_lid(road)
    with (ATLAS / "full.bin").open("rb") as fp:
        dem = core.read(fp).reshape(2934, 4668)
    with (ATLAS / PAGE).open("rb") as fp:
        lift = core.read(fp).reshape(769, 769)
    with (TOWN / "ground.bin").open("rb") as fp:
        core.read(fp, False)
        ground = core.read(fp)
    desc = json.loads((TOWN / "earth.json").read_bytes())
    left, top = desc["origin"]
    stride = desc["size"][0] + 1
    patch = {}
    local = {}
    highest = []
    for (x, z), y in sorted(lid.items()):
        base = map_coordinates(dem, ([((z - 3) / 6)], [((x - 3) / 6)]), order=1)[0]
        i, j = z - CORNER[1], x - CORNER[0]
        if base + lift[i, j] > y:
            patch[i * 769 + j] = float(y - base)
            highest.append(float(base + lift[i, j] - y))
        index = (z - top) * stride + x - left
        if ground[index] > y:
            local[index] = round(float(y), 5)
    print("samples world/local", len(patch), len(local), "max", max(highest, default=0))
    dest = ROOT / "terrain/rooms/crossing56.bin"
    dest.write_bytes(
        struct.pack("<16sI", PAGE.encode(), len(patch))
        + b"".join(struct.pack("<If", i, y) for i, y in sorted(patch.items()))
    )
    index = json.loads((ROOT / "terrain/crossings/index.json").read_bytes())
    start, count = index["pages"]["90_55"]
    with (ROOT / "terrain/crossings/pages.bin").open("rb") as fp:
        fp.seek(start)
        [pose] = json.loads(fp.read(count))["cross_56"]
    meta = {"refs": refs, "soil": local, "pose": pose}
    (TOWN / "crossing56.json").write_text(
        json.dumps(meta, separators=(",", ":")) + "\n", encoding="utf8", newline="\n"
    )


if __name__ == "__main__":
    bake()
