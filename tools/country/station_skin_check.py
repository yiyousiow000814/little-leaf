"""Verify station_scan + station_skin_check.gd triangle streams against #740."""
import csv
import json
import os
from pathlib import Path
import struct
import subprocess
import sys

import numpy as np

BASE = "29ae677de942b2aff4e288a39dff240b335033b6:docs/design/world/codex/小叶镇/站前街第一段/"
OUT = Path(os.environ["CAFE_OUT"])
SOURCE = "town/leaf/houses01.bin"
KINDS = ("Walls", "Stone", "Timber", "Roofs")


def reference(path):
    return subprocess.check_output(["git", "-c", "gc.auto=0", "show", BASE + path])


def batch(home, offset, kind, after=False):
    path = OUT / f"{offset}-{kind}.raw{'.after' if after else ''}"
    raw = path.read_bytes()
    assert len(raw) % 120 == 0
    count = len(raw) // 40
    v, n, c = [
        np.frombuffer(raw, offset=start * count, dtype="<f4", count=dim * count).reshape(-1, 3, dim)
        for start, dim in [(0, 3), (12, 3), (24, 4)]
    ]
    x, z = home["门面正中"]
    inward = np.array(home["往屋里"])
    inward /= np.linalg.norm(inward)
    right = home["往右"]
    matrix = np.array([[right[0], 0, right[1]], [0, 1, 0], [inward[0], 0, inward[1]]])
    local = (v - [x, home["旧设计的地板"], z]) @ matrix.T
    return local, n, c


def hex_colors(c):
    rgba = np.rint(c * 255).astype(np.uint8)
    assert (rgba == rgba[:, :1]).all(), "partial recolour in triangle"
    return np.array([bytes(value).hex() for value in rgba[:, 0]])


def check(home, source, slots):
    key = home["编号"]
    old_paint = source["外观"]["店面"]["颜色"].lstrip("#")
    old_wall = source["外观"]["墙颜色"].lstrip("#")
    plaster, tile = home["颜色"]["墙"], home["颜色"]["瓦"]
    offset = slots[key, "Walls"]
    v, n, c = batch(home, offset, 0)
    keep = v[:, :, 2].max(1) > .405
    v, n, c = v[keep], n[keep], c[keep]
    points, normals, ink = batch(home, offset, 0, True)
    lift = home["地板海拔"] - home["旧设计的地板"]
    np.testing.assert_allclose(v + [0, lift, 0], points, atol=.00002, rtol=0)
    np.testing.assert_array_equal(n, normals)
    # Independent of source colours, locate the three exterior planes,
    # and surfaces bridging the outer plane to the 40 cm lining.
    x, d = v[:, :, 0], v[:, :, 2]
    half, rear = source["宽"] * .5, source["深"]
    borders = [half + x, half - x, rear - d]
    left, right, back = [np.abs(dist).max(1) < .003 for dist in borders]
    shell = left | right | back
    returns = np.zeros(len(v), dtype=bool)
    for dist in borders:
        returns |= (np.abs(dist.min(1)) < .003) & (np.abs(dist.max(1) - .4) < .003)
    coat = shell | returns
    before, after = hex_colors(c), hex_colors(ink)
    assert (after[coat] == plaster + "ff").all(), key
    np.testing.assert_array_equal(ink[~coat], c[~coat])
    marked = before == old_paint + "47"
    assert np.array_equal(marked, shell & (v[:, :, 1].mean(1) < 3.2)), key
    area = .5 * np.linalg.norm(np.cross(v[:, 1]-v[:, 0], v[:, 2]-v[:, 0]), axis=1)
    # Include hidden corner strips; test all retained surfaces, not only
    # faces visible from any particular street camera.
    for i, kind in enumerate(KINDS):
        p, normal, rgb = batch(home, slots[key, kind], i, True)
        faces = hex_colors(rgb)
        assert not any(value[:6] in (old_paint, old_wall) for value in faces), (key, kind)
    # Two sloping planes and the raised ridge, independently of triangle
    # ordering or the shortened fascia on shop 17652.
    high = p[:, :, 1].max()
    ridge = p[:, :, 1].min(1) > high - .17
    slopes = (normal[:, 0, 1] > .25) & (normal[:, 0, 1] < .99)
    assert slopes.sum() == 4 and ridge.sum() == 12, key
    assert (faces[slopes | ridge] == tile + "ff").all(), key
    assert (p[slopes, :, 2].max() > rear), key
    return (key, old_paint, plaster, tile, int(marked.sum()), round(area[marked].sum(), 3),
            int(left.sum()), int(right.sum()), int(back.sum()), int(returns.sum()),
            int((~coat).sum()), int(slopes.sum()), int(ridge.sum()))


def main():
    survey = json.loads(Path("game/town/station/street.json").read_bytes())
    source = {h["编号"]: h for h in json.loads(reference("程序/twelve.json"))}
    target = {h["编号"]: h for h in json.loads(reference("station/street.json"))["房子"]}
    assert len(source) == len(target) == len(survey["房子"]) == 12
    with Path("game/terrain/places/station_detail.bin").open("rb") as f:
        table = json.loads(f.read(struct.unpack("<I", f.read(4))[0]))[SOURCE]
    slots = {(int(v[1]), v[0]): int(k) for k, v in table.items() if int(v[1]) in source}
    rows = []
    for h in survey["房子"]:
        key = h["编号"]
        assert h["颜色"] == target[key]["颜色"]
        rows.append(check(h, source[key], slots))
    assert len(set(row[0] for row in rows)) == 12
    with Path(sys.argv[1]).open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("编号", "旧漆", "灰泥", "瓦", "撤旧漆三角面", "撤旧漆平方米", "左外墙",
                         "右外墙", "后外墙", "洞口", "原色保留", "两坡瓦", "屋脊"))
        writer.writerows(rows)
    print("Checked", len(rows), "shells. Totals:", np.sum([row[4:] for row in rows], axis=0))


if __name__ == "__main__":
    main()
