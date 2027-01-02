"""Check the measured three-dimensional shop assets against #740 second block."""
import csv
import json
from pathlib import Path
from subprocess import check_output
import sys
import zlib


def source(path):
    return check_output(["git", "-c", "gc.auto=0", "show", path])


def bank(raw):
    size = int.from_bytes(raw[:4], "little")
    rows = json.loads(raw[4:4 + size])
    data = memoryview(raw)[4 + size:]
    return {r[0]: (r, data[r[8]:r[8] + r[9]]) for r in rows}


def payload(chunk):
    raw = zlib.decompress(chunk)
    size = int.from_bytes(raw[:4], "little")
    config = json.loads(raw[4:4 + size])
    data = raw[4 + size:]
    assert len(data) == 80 * sum(config[0])
    return config, data


def furniture(k):
    file = Path("game/town/furnish/leaf.bin")
    offset, size, *_ = json.loads(file.with_suffix(".json").read_bytes())[k]
    with file.open("rb") as stream:
        stream.seek(offset)
        return json.loads(zlib.decompress(stream.read(size)))[0]


document = "9942b0b0347f2687b0dffb395f4325738e0d4482:docs/design/world/codex/小叶镇/站前街第二段/"
designs = json.loads(source(document + "程序/twelve.json"))
street = json.loads(source(document + "station/street.json"))
heights = {str(h["编号"]): h["地板海拔"] for h in street["房子"]}
original = bank(source("7add7302e93e87b2f9890472e2ef7b6207e4b7fd:game/town/interior_data/leaf.bin"))
revised = bank(Path("game/town/interior_data/leaf.bin").read_bytes())
survey = json.loads((Path(sys.argv[1]) / "results.json").read_bytes())
assert len(survey) == len(designs) == 27
changed = {str(h["编号"]) for h in designs[12:]}
assert {k for k in original if original[k][1] != revised[k][1]} == changed
rows = []
for h, (key, back, x, half, boxes, meshes, rear) in zip(designs, survey, strict=True):
    assert key == str(h["编号"])
    floor = h["里面"][0]
    door = floor["内门"][0]
    room = floor["房间"][0]
    assert abs(room["范围"][3] - .10 - back) < .0001
    assert abs(room["范围"][2] - half) < .0001
    assert abs(door["中"] - x) < .0001
    meta, chunk = revised[key]
    assert meta[2] == heights[key]
    before, _ = payload(original[key][1])
    after, _ = payload(chunk)
    assert before[3] == after[3] and len(before[1]) == len(after[1])
    assert abs(after[3][0][0] - x) < .0001 and abs(after[3][0][2] + door["在"]) < .0001
    items = furniture(key)
    suppressed = sum(row[2] < 3.03 and -row[3] < back + .145 for row in items)
    if key in changed:
        assert suppressed == len(room["家具"])
    rows.append([key, h["层数"], meta[2], round(back, 2), round(x, 2), len(after[3]),
                 sum(before[0])-sum(after[0]), suppressed, len(items)-suppressed,
                 boxes, *meshes, round((rear - back) * 1000)])
with (Path(sys.argv[1]) / "rooms.csv").open("w", encoding="utf-8", newline="") as out:
    report = csv.writer(out, lineterminator="\n")
    report.writerow(["id", "storeys", "floor_m", "rear_m", "door_x_m", "retained_doors",
                     "geometry_rows_removed", "old_shop_items_hidden", "retained_item_rows",
                     "colliders", "goods_tris", "glass_tris", "door_glass_tris", "tile_overhang_mm"])
    report.writerows(rows)
print("Second segment totals", [sum(row[k] for row in rows[12:]) for k in (1, 5, 6, 7, 8, 10)])
