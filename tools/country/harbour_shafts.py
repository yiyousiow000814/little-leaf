"""Restore the 14 surveyed landings inside Beacon Brick warehouses.

From the repository root with #740 objects present: python tools/country/harbour_shafts.py
Both sides of the old solid plinth were baked into the exterior. Cut only
their shared horizontal surface. Keep both materials and the original winding.
"""

import json

import numpy as np
import shapely as sh
from entry_corridor import GAME, PLACES, corrected, decode, dw, encode
from through_walk import Source


def surfaces(plans):
    folder = GAME / "town/fogport"
    doors = decode(PLACES / "entries/fogport.bin", True)[1]
    streams = json.loads((folder / "houses.json").read_bytes())["streams"]
    for j, rows in enumerate(streams):
        path = folder / f"houses{j:02d}.bin"
        with path.open("rb") as f:
            for mat, owner in rows:
                addr = path.relative_to(GAME).as_posix(), f.tell()
                if owner not in plans or mat not in ("Stone", "BeaconBrick"):
                    for _ in range(4):
                        f.seek(int.from_bytes(f.read(8)[4:], "little"), 1)
                    continue
                data = np.concatenate(
                    [np.frombuffer(dw.packet(f), "<f4").reshape(-1, 3, m) for m in (3, 3, 4)], axis=2
                )
                assert not dw.packet(f)
                if addr in doors:
                    data = corrected(data, doors[addr])
                yield owner, addr, data


def shaft(h):
    p = h["位置"]
    first, second = h["里面"][:2]

    def world(rect):
        corners = np.asarray(sh.box(*rect).exterior.coords)
        return sh.Polygon(corners @ np.array([p["往右"], p["往屋里"]]) + p["门面正中"])

    up = sh.union_all([world(q["范围"]) for q in first["楼梯"] if q["往上"]])
    down = sh.union_all([world(q["范围"]) for q in second["楼梯"] if q["从下面上来"]])
    return p["一楼地板海拔"] + second["地板高"] - 0.03, up.intersection(down)


def build():
    db = Source()
    try:
        houses = db.read("灯河港/房子设计/大房子/大房子.json")
    finally:
        db.close()
    plans = {h["编号"]: shaft(h) for h in houses if 185 <= h["编号"] <= 198}
    patches = {}
    for owner, addr, data in surfaces(plans):
        level, cut = plans[owner]
        mask = np.zeros(len(data), bool)
        result = []
        lost = 0
        flat = (np.abs(data[:, :, 1] - level) < 0.001).all(1) & (abs(data[:, 0, 4]) > 0.99)
        for j in np.flatnonzero(flat):
            tri = data[j]
            poly = sh.Polygon(tri[:, [0, 2]])
            keep = poly.difference(cut)
            if poly.area - keep.area < 1e-7:
                continue
            mask[j] = True
            lost += poly.area - keep.area
            sliced = 0
            for t in sh.constrained_delaunay_triangles(keep).geoms:
                vertices = tri.copy()
                face = sh.orient_polygons(t, exterior_cw=not poly.exterior.is_ccw)
                vertices[:, [0, 2]] = np.asarray(face.exterior.coords)[:3]
                area = sh.Polygon(vertices[:, [0, 2]]).area
                if area > 1e-7:
                    result.append(vertices)
                    sliced += area
            assert abs(sliced - keep.area) < 0.04
        assert abs(lost - cut.area) < 0.01 and lost > 0, owner
        spans = np.flatnonzero(np.diff(np.r_[0, mask, 0])).tolist()
        patches[addr] = spans, [(-1, np.array(result, dtype="<f4"))]
    assert len(patches) == 28
    return encode([], patches)


if __name__ == "__main__":
    (PLACES / "harbour_shafts.bin").write_bytes(build())
