"""B19 reproducible placement. Run from repo root, with CAFE_OUT set.

python tools/country/lamp_moves.py plan
godot --headless --path game --script ../tools/country/lamp_sites.gd -- sites
python tools/country/lamp_moves.py apply sites.csv [retry.csv ...]
godot --headless --path game --script ../tools/country/lamp_sites.gd -- sample walk

Heights come from the live pedestrian surfaces. Retry files may contain
subsets of sites.json. The last measurement for each ID takes precedence.
For an exact replay from BASE pass the absolute path of the committed
docs/design/godot3d/maiqiu/B19Floors.csv to apply. -999 marks a ray miss.
The station-owned 12315 has a matching station instance; only its fallback moves.
"""
import csv
import io
import json
import math
import os
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

OUT = Path(os.environ["CAFE_OUT"])
PLACES = Path("game/terrain/places")
BASE = "f03665b313a60b467b10089c845ec9cf3c7c0c94"
SOURCE = "0a472aee3a9f7d7542da5e9f0a60f07edb79ddee"
SAMPLE = [10534, 1713, 81, 12023, 10987, 13365, 1152, 1875, 13544, 10021, 10447, 494, 2378, 13143]
# The complete stations own the active fixtures and filter these IDs.
HELD = {11996, 12007, 13220}  # 13220 would step off the landing into a stairwell.
# Secondary rays through all overlapping surfaces, including the terrain itself.
# At the two raised sites use the upper deck instead of the road beneath it.
SURFACES = {10224: 15.550, 13223: 284.746, 10254: 26.251, 13048: 33.313, 13188: 256.219}


def original(name):
    path = PLACES / (name + ".json")
    return json.loads(subprocess.check_output(["git", "show", f"{BASE}:{path.as_posix()}"]))


def source(path):
    return subprocess.check_output(["git", "show", f"{SOURCE}:docs/design/world/codex/{path}"])


def table(name):
    data = source("共用/路灯/" + name + ".csv")
    return list(csv.DictReader(io.StringIO(data.decode("utf-8-sig"))))


@lru_cache(None)
def fixtures(region):
    return json.loads(source(region + "/地图/小物件.geojson"))["features"]


def facing(record, target):
    angles = {item["properties"]["face"] for region in record["地方"].split("、")
              for item in fixtures(region) if "face" in item["properties"]
              and item["geometry"]["type"] == "Point"
              and math.dist(item["geometry"]["coordinates"], target) < .03}
    assert len(angles) == 1, record
    return angles.pop()


def plan(rows, styles):
    change = table("2027-01-02_再挪的路灯")
    reset = table("765里放偏的路灯")
    assert (len(change), len(reset)) == (514, 11)
    moves = {}
    turns = {}
    for records, prefix in [(change, "新"), (reset, "资料")]:
        for record in records:
            if not record["765编号"]:
                continue  # No live binding. Never revive a removed or station-owned post.
            uid = int(record["765编号"])
            pos = tuple(float(record[prefix + axis]) for axis in "xy")
            assert moves.setdefault(uid, pos) == pos, record
            if record.get("换了朝向") == "是":
                turns[uid] = facing(record, pos)
    assert len(moves) == 509 and len(turns) == 5
    tasks = [[uid, *rows[uid][:3], *pos, turns.get(uid, styles[str(uid)][1])]
             for uid, pos in moves.items()]
    tasks.sort(key=lambda row: (row[4] // 120, row[5]))
    return tasks, turns


def apply(tasks, turns, rows, banks, reports):
    hits = {}
    for name in reports:
        with (OUT / name).open(encoding="utf8") as file:
            for record in csv.DictReader(file):
                hits[int(record["id"])] = record
    changed = []
    for uid, x, y, z, u, v, angle in tasks:
        if uid in HELD or (x, z) == (u, v):
            continue
        hit = hits[uid]
        floor = SURFACES.get(uid, float(hit["new_floor"]))
        assert abs(float(hit["y"]) - y) < .002
        assert abs(floor - y) < 1.2 and (uid in SURFACES or float(hit["normal"]) > .6), uid
        row = rows[uid]
        row[7:10] = [round(a + b - c, 4) for a, b, c in zip(row[7:10], (u, floor, v), (x, y, z))]
        row[:3] = [u, floor, v]
        if uid in turns:
            owners = [bank for bank in banks.values() if str(uid) in bank]
            assert len(owners) == 1
            owners[0][str(uid)][1] = angle
        changed.append([uid, u, floor, v, u, v, angle])
    (OUT / "sample.json").write_text(json.dumps([r for r in changed if r[0] in SAMPLE]))
    print("Moved", len(changed), "survey records. Held", sorted(HELD))


def main():
    lamps = original("world_lamps")
    rows = {row[10]: row for row in lamps["new"] + lamps["old"]}
    banks = {key: original(key) for key in ["lamp_styles", "district_styles"]}
    styles = {**banks["district_styles"], **banks["lamp_styles"]}
    for place in "dongcha huwei dukou nanmai wheat luoyu qiaotou".split():
        styles.update(original(place + "_survey")["styles"])
    tasks, turns = plan(rows, styles)
    assert not {row[0] for row in tasks}.intersection(lamps["skip"])
    if sys.argv[1] == "plan":
        (OUT / "sites.json").write_text(json.dumps(tasks))
        return
    assert sys.argv[1] == "apply"
    apply(tasks, turns, rows, banks, sys.argv[2:])
    outputs = {}
    for name, content in dict(banks, world_lamps=lamps).items():
        path = PLACES / (name + ".json")
        # Do not overwrite subsequent edits to these shared files.
        assert json.loads(path.read_bytes()) in (original(name), content), name
        fmt = {"indent": 1} if name == "lamp_styles" else {"separators": (",", ":")}
        outputs[path] = (json.dumps(content, ensure_ascii=False, **fmt) + "\n").encode()
    for path, result in outputs.items():
        if path.read_bytes() != result:
            path.write_bytes(result)


if __name__ == "__main__":
    main()
