"""Exclude #740's old map water-tower proxies from Star River's designed buildings.

The current flat-roof inventory, including the smaller roof tanks, stays
in houses*.bin. Only the original 459-triangle transport.watertank proxy is
removed. The renderer builds physics from the same patched mesh.
"""
from collections import Counter
import csv
from functools import lru_cache
import io
import json
import struct
import subprocess
import zipfile

import numpy as np
from doorway_walk import GAME, PLACES, apply, header, packet

SOURCE = "83ed1729:docs/design/world/codex/星川"
FIXTURES = "town/star/fixtures00.bin"
DOC = GAME.parent / "docs/design/godot3d/homes/round19/fence"
# Four crossed iron legs, cylindrical vessel, three reinforcing rings,
# conical cover and pipe. See tools/wheat/transport.py, watertank.
PROFILE = Counter({(56, 68, 64): 330, (148, 171, 168): 54,
                   (119, 125, 120): 54, (121, 150, 148): 21})


@lru_cache(None)
def index():
    fp = (PLACES / "star_roof_tanks.bin").open("rb")
    _, tables = header(fp)
    return fp, fp.tell(), {name: dict(zip(v[::2], v[1::2])) for name, v in tables.items()}


def patch(path, offset, vertices):
    return apply(vertices, index(), path, offset)


def roof_inventory():
    import shapely as sh

    raw = subprocess.check_output(["git", "archive", "--format=zip", SOURCE,
                                   "房子设计/房子", "地图/房子.geojson", "地图/小物件.geojson"],
                                  cwd=GAME.parent)
    with zipfile.ZipFile(io.BytesIO(raw)) as src:
        plans = {h["编号"]: h for name in src.namelist() if name.endswith(".json")
                 for h in json.loads(src.read(name))}
        plots = json.loads(src.read("地图/房子.geojson"))["features"]
        props = json.loads(src.read("地图/小物件.geojson"))["features"]
    polys = [sh.from_geojson(json.dumps(r["geometry"])) for r in plots]
    tree = sh.STRtree(polys)
    built = json.loads((GAME / "town/star/houses.json").read_bytes())["anchors"]
    result = []
    for item in props:
        if item["properties"]["kind"] != "watertank":
            continue
        x, z = item["geometry"]["coordinates"]
        size = item["properties"]["scale"]
        point = sh.Point(x, z)
        index, = tree.query(point, predicate="within")
        key = plots[index]["properties"]["id"]
        roof = plans[key]["外观"]["屋顶"]
        dist = polys[index].boundary.distance(point)
        assert str(key) in built and roof["种"].startswith("平屋顶") and dist > 1.706 * size
        count = sum(o["东西"] == "水箱" for o in roof["东西"])
        result.append([key, x, z, size, round(dist, 3), count, len(roof["东西"])])
    assert len(result) == 70
    return result


def check_designed_tanks(records):
    # star_front.roofline emits a 20-sided tank body and two fittings.
    # Audit the actual houses bank as well as the design manifest.
    required = {key: count for key, _, _, _, _, count, _ in records}
    streams = json.loads((GAME / "town/star/houses.json").read_bytes())["streams"]
    observed = Counter()
    for i, bank in enumerate(streams):
        with (GAME / f"town/star/houses{i:02d}.bin").open("rb") as f:
            for _, owner in bank:
                for channel in range(4):
                    if channel == 2 and owner in required:
                        colors = np.frombuffer(packet(f), "<f4").reshape(-1, 3, 4)
                        observed[owner] += int((abs(colors[:, 0, :3] * 255 - [160, 185, 195]) < .1).all(axis=1).sum())
                    else:
                        _, n = struct.unpack("<II", f.read(8))
                        f.seek(n, 1)
    assert len(required) == 70
    assert all(observed[key] == 60 * count for key, count in required.items())


def slices():
    from entry_audit import decode

    streams, = json.loads((GAME / "town/star/fixtures.json").read_bytes())["streams"]
    # Corridors run after passages. Respect prior splices on shared batches.
    prior = decode(PLACES / "passage.bin", True)[1]
    with (GAME / FIXTURES).open("rb") as stream:
        for _ in streams:
            token = FIXTURES, stream.tell()
            v = np.frombuffer(packet(stream), "<f4").reshape(-1, 3, 3)
            packet(stream)
            tint = np.frombuffer(packet(stream), "<f4").reshape(-1, 3, 4)
            assert not packet(stream)
            if token in prior:
                spans, append = prior[token]
                keep = np.ones(len(v), bool)
                for start, end in zip(spans[::2], spans[1::2]):
                    keep[start:end] = False
                assert all(i == -1 for i, _ in append)
                v = np.concatenate([v[keep]] + [a[:, :, :3] for _, a in append])
                tint = np.concatenate([tint[keep]] + [a[:, :, 6:] for _, a in append])
            yield token, v, np.rint(tint[:, 0, :3] * 255).astype(int)


def build():
    from entry_finish import encode

    records = roof_inventory()
    check_designed_tanks(records)
    centers = np.array([r[1:3] for r in records])
    tree = sh.STRtree(sh.points(centers))
    colors = [Counter() for _ in records]
    bounds = [[] for _ in records]
    overlay = {}
    for token, v, rgb in slices():
        select = np.zeros(len(v), bool)
        for i in tree.query(sh.box(*(v[:, :, [0, 2]].min(axis=(0, 1)) - 2),
                                   *(v[:, :, [0, 2]].max(axis=(0, 1)) + 2))):
            radius = records[i][3] * 1.706
            mask = (abs(v[:, :, [0, 2]] - centers[i]) < radius + .004).all(axis=(1, 2))
            if not mask.any():
                continue
            within = np.flatnonzero(mask)
            take = [j for j in within if tuple(rgb[j]) in PROFILE]
            if not take:
                continue
            assert not select[take].any()
            select[take] = True
            colors[i].update(map(tuple, rgb[take]))
            bounds[i].append(v[take])
        if select.any():
            overlay[token] = (np.flatnonzero(np.diff(np.r_[0, select, 0])).tolist(), [])
    for record, match, boxes in zip(records, colors, bounds):
        assert match == PROFILE, (record, match)
        points = np.concatenate(boxes).reshape(-1, 3)
        center = (points.min(0) + points.max(0)) * .5
        assert np.max(abs(center[[0, 2]] - record[1:3])) < .006
        assert abs(np.ptp(points[:, 1]) / record[3] - 7.202) < .002
        record.extend([round(float(points[:, 1].min()), 3), round(float(points[:, 1].max()), 3)])
    target = PLACES / "star_roof_tanks.bin"
    target.write_bytes(encode([], overlay))
    with (DOC / "roof.csv").open("w", newline="", encoding="utf8") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(["building", "map_x", "map_z", "map_scale", "boundary_m", "designed_roof_tanks",
                         "designed_roof_items", "proxy_base_h", "proxy_top_h"])
        writer.writerows(records)
    print(len(records), "legacy proxies,", len(overlay), "batches,", sum(c.total() for c in colors), "triangles")


if __name__ == "__main__":
    build()
