"""Cross-check final pole centers from check.gd against the actual warning tiles.
Run at repository root after writing check.csv with the current game build.
"""
import csv
from pathlib import Path
import sys

import numpy as np
import shapely as sh

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "strip"))
from audit import project


def measure():
    with (HERE / "check.csv").open(encoding="utf8") as f:
        posts = {r["id"]: r for r in csv.DictReader(f)}
    with (HERE.parent / "grade/local.csv").open(encoding="utf-8-sig") as f:
        positions = {r["id"]: r for r in csv.DictReader(f)}
    for uid in ("11846", "13014"):
        row = positions[uid]
        post = posts[uid]
        assert row["area"] == post["place"] and post["action"] == "move"
        faces = np.concatenate(list(project(None, row["area"])))
        pads = faces[np.abs(faces[:, :, 1].mean(1) - float(row["y"])) < 0.45]
        idx = sh.STRtree(sh.polygons(pads[:, :, [0, 2]]))
        for phase, source, keys in (("map", row, ("map_x", "map_z")),
                                    ("active", row, ("x", "z")),
                                    ("mesh", post, ("post_x", "post_z"))):
            origin = sh.Point(*[float(source[key]) for key in keys])
            tile = idx.geometries[idx.nearest(origin)]
            gap = tile.distance(origin) - 0.25
            print(uid, phase, round(gap, 6), sh.shortest_line(origin, tile))
            assert (gap >= 0.30) == (phase != "map")


if __name__ == "__main__":
    measure()
