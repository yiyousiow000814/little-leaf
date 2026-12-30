"""After places.py, align both views of crossing 56 to the same built road deck.

Keep the raw district streams and global DEM unchanged. Only lower protruding
nearby lawn samples touching the real road triangles, not the water or the rail.
"""

import hashlib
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


def crossing_bridge(folder):
    # The 56 crossing moved from bridge 96 to bridge 97 in the survey.
    # Match the short span by position, not its release-specific number.
    matches = [r for r in core.read_json(folder/"index.json")["pages"]
               if np.hypot(r[1][0]-23269.3, r[1][2]-14297.3) < 10]
    [row] = matches
    return row


def finish_rails(road, folder=None):
    """Close the two long gaps and withdraw two rails entering the lane.
    Store just the four rail runs with a guard against stale page layouts.
    """
    if folder is None:
        folder = ROOT / "terrain/trainbridges"
    row = crossing_bridge(folder)
    file, offset, size, packed, faces = row[4]
    with (folder/f"train{file}.bin").open("rb") as fp:
        fp.seek(offset)
        raw = zlib.decompress(fp.read(packed))
    assert len(raw) == size and faces == 1536
    verts = np.frombuffer(raw, "<f4", 9*faces).reshape(-1,3,3).astype(float)
    color = np.frombuffer(raw, "<f4", 12*faces, 36*faces).reshape(-1,3,4)
    street = sh.union_all(sh.polygons(road[:,:,[0,2]]))
    parts, paint = [], []
    # Each run uses the original two box rails and their post. The west
    # end has its post nearest the road, the east end nearest the abutment.
    for start, east, length in [(48,True,5.40), (84,False,.40),
                                (120,True,.30), (156,False,5.43)]:
        source = verts[start:start+36]
        arm = source[:24]
        post = source[24:]
        assert np.ptp(post[:,:,1])>1 and np.ptp(arm[:,:,1])<.7
        assert np.all(np.rint(color[start:start+36,:,0]*255)==140)
        right = (arm[:,:,0] > arm[:,:,0].mean()) == east
        a = arm[right].mean(0)
        b = arm[~right].mean(0)
        axis = b-a
        step = axis/np.linalg.norm(axis[[0,2]])
        assert 1.40 < np.linalg.norm(axis[[0,2]]) < 1.45
        end = a+step*length
        arm = arm.copy()
        arm[~right] += end-b
        first = len(parts)
        parts.append(arm)
        paint.append(color[start:start+24])
        n = int(np.ceil(length/1.44))
        for t in np.linspace(0.,length,n+1)[0 if east else 1:]:
            prop = post + (t*step if east else t*step-axis)
            parts.append(prop)
            paint.append(color[start+24:start+36])
        footprint = np.concatenate(parts[first:])[:,:,[0,2]].reshape(-1,2)
        gap = sh.MultiPoint(footprint).convex_hull.distance(street)
        print(row[0], "tip", end.round(3), "minimum edge to asphalt", round(gap,3))
        assert gap > .18
    pts = np.concatenate(parts).astype("<f4")
    colors = np.concatenate(paint)
    package = pts.tobytes()+colors.tobytes()
    assert len(package)==len(pts)*84
    (folder/"crossing56.bin").write_bytes(hashlib.sha256(raw).digest()+struct.pack("<II",len(package),len(pts))+
                                        zlib.compress(package,6))


def reserve_rail_deck():
    """Do not scatter soil grass through the two red walkways of the local span."""
    folder = ROOT / "terrain/trainbridges"
    row = crossing_bridge(folder)
    file, offset, size, packed, faces = row[3]
    with (folder/f"train{file}.bin").open("rb") as fp:
        fp.seek(offset)
        raw = zlib.decompress(fp.read(packed))
    assert len(raw) == size
    vertices = np.frombuffer(raw, "<f4", 9*faces).reshape(-1, 3, 3)
    # Work from the span's surveyed footprint, not a circle around the road.
    colors = np.frombuffer(raw, "<f4", 12*faces, 36*faces).reshape(-1,3,4)
    deck = vertices[np.rint(colors[:,0,0]*255)==140]
    polys = sh.polygons(deck[:,:,[0,2]].astype(float))
    shape = sh.union_all(polys[sh.area(polys)>.005])
    assert 160 < shape.area < 260
    page = ROOT / "terrain/cover/pages" / PAGE
    blob = page.read_bytes()
    scale = struct.unpack_from("<I", blob)[0]
    mask = np.frombuffer(zlib.decompress(blob[4:]), np.uint8).reshape(768*scale,768*scale,4).copy()
    x, z, right, bottom = shape.bounds
    a,b = np.mgrid[int((x-23043)*scale)-2:int((right-23043)*scale)+3,
                   int((z-13827)*scale)-2:int((bottom-13827)*scale)+3]
    selected = sh.contains_xy(shape.buffer(.16),23043+(a+.5)/scale,13827+(b+.5)/scale)
    count = np.count_nonzero(mask[b[selected],a[selected],1])
    if count:
        mask[b[selected], a[selected],1] = 0
        page.write_bytes(blob[:4]+zlib.compress(mask.tobytes(),6))
    print(row[0],"removed grassy cells",count,"over",round(shape.area,1),"m²")


def bake():
    reserve_rail_deck()
    road, refs = deck_and_refs()
    finish_rails(road)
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
