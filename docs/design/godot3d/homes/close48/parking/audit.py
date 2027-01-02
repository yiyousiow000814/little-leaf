"""Source and pre-patch check, run from the #765 repository root with NumPy."""
from pathlib import Path
import csv
import json
import math
import struct
import subprocess
import zlib

import numpy as np

out = Path(__file__).resolve().parent
cross = Path("game/terrain/crossings")
pages = json.loads((cross / "index.json").read_bytes())["pages"]


def old_tyres(folder, meta):
    for n, parts in enumerate(meta["streams"]):
        with (folder / f"town_traffic{n:02}.bin").open("rb") as f:
            for kind, _ in parts:
                blocks = []
                for j in range(4):
                    size, packed = struct.unpack("<II", f.read(8))
                    if kind == "traffic" and j in (0, 2):
                        blocks.append(np.frombuffer(zlib.decompress(f.read(packed)), "<f4"))
                    else:
                        f.seek(packed, 1)
                if not blocks:
                    continue
                rgb = np.rint(255 * blocks[1].reshape(-1, 4)[:, :3])
                keep = (rgb == [48, 49, 50]).all(1) | (rgb == [48, 50, 60]).all(1)
                if keep.any():
                    yield blocks[0].reshape(-1, 3)[keep][:, [0, 2]]


def other(x, z):
    with (cross / "pages.bin").open("rb") as f:
        for i in range(int((x - 4) // 256), int((x + 4) // 256) + 1):
            for j in range(int((z - 4) // 256), int((z + 4) // 256) + 1):
                idx = pages.get(f"{i}_{j}")
                if idx:
                    f.seek(idx[0])
                    data = json.loads(f.read(idx[1]))
                    for k, rows in data.items():
                        if not k.startswith(("car", "van", "lorry", "bus")):
                            continue
                        for r in rows:
                            if math.hypot(x - r[0], z - r[2]) < 4:
                                yield k, r


def audit():
    config = json.loads((out / "sites.json").read_bytes())
    for i, (slug, model, x, z, angle, scale) in enumerate(config):
        folder = Path("game/town") / slug
        city = json.loads((folder / "earth.json").read_bytes())["place"]
        meta = json.loads((folder / "town_traffic.json").read_bytes())
        match = next(
            r for r in meta["withheld_vehicles"] if math.hypot(r["x"] - x, r["y"] - z) < 2
        )
        mapfile = f"f26bba94:docs/design/world/codex/{city}/地图/小物件.geojson"
        items = json.loads(subprocess.check_output(["git", "-c", "gc.auto=0", "show", mapfile]))
        assert any(
            r["properties"].get("kind") == model
            and r["geometry"]["coordinates"] == [x, z]
            and r["properties"]["angle"] == angle
            and r["properties"].get("scale", 1) == scale
            for r in items["features"]
        )
        points = np.vstack([np.zeros((0, 2)), *old_tyres(folder, meta)])
        nearby = np.linalg.norm(points - [x, z], axis=1)
        others = list(other(x, z))
        assert len(others) == int(slug == "breeze")
        assert not np.any(nearby < (3.3 if model == "van" else 2.0))
        yield [
            i, slug, match["kind"], match["x"], match["y"], model,
            x, z, angle, scale, round(float(nearby.min()), 3) if len(points) else "",
            len(others), others[0][0] if others else "",
        ]


if __name__ == "__main__":
    rows = list(audit())
    with (out / "before.csv").open("w", encoding="utf8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow("id,area,held_kind,old_x,old_z,map_kind,map_x,map_z,radians,scale,nearest_tyre_m,country_count,country_kind".split(","))
        writer.writerows(rows)
