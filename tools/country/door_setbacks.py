"""Compare door_centres.gd JSON against the design map, from the repo root.

python tools/country/door_setbacks.py doors.json origin/audit740 > setbacks.csv
Coordinates test only. A close door cannot prove clearance, land grading or collision.
"""
import csv
import json
import math
from pathlib import Path
import subprocess
import sys


def main(centres, revision, steps):
    ref = subprocess.check_output(["git", "rev-parse", "--verify", revision + "^{commit}"]).decode().strip()

    def design(name):
        return subprocess.check_output(["git", "show", f"{ref}:docs/design/world/codex/{name}"])

    doors = json.loads(Path(centres).read_bytes())
    rows = list(csv.reader(design("共用/往后退的住家.csv").decode("utf-8-sig").splitlines()))[1:]
    lookup = {}
    for area in sorted({row[0] for row in rows}):
        for feature in json.loads(design(area + "/地图/房子.geojson"))["features"]:
            prop = feature["properties"]
            lookup[area, str(prop["id"])] = prop.get("door")
    if steps:
        output = csv.writer(sys.stdout, lineterminator="\n")
        output.writerow("地方 编号 做法 门底初筛 距地图门中心米 游戏门底米 目标门槛米 设计高差米 设计进深米".split())
        output.writerows(stair_screen(design, lookup, doors))
        return
    output = csv.writer(sys.stdout, lineterminator="\n")
    output.writerow("地方 编号 门中心初筛 游戏X 游戏Z 旧X 旧Z 新X 新Z 距新位置米 距旧位置米 设计退距米".split())
    for area, key, ox, oz, x, z, _, gap in rows:
        new, old = (float(x), float(z)), (float(ox), float(oz))
        matches = [(math.dist(new, (a, b)), math.dist(old, (a, b)), a, b)
                   for _, a, b, _ in doors.get(key, [])]
        if not matches:
            output.writerow([area, key, "缺门数据", "", "", ox, oz, x, z, "", "", gap])
            continue
        dist, prev, a, b = min(matches)
        state = "接近新位" if dist <= .15 else "接近旧位" if prev <= .15 else "需复核"
        if list(new) != lookup.get((area, key)):
            state = "地图与清单不同"
        output.writerow([area, key, state, round(a, 3), round(b, 3), ox, oz, x, z,
                         round(dist, 3), round(prev, 3), gap])


def stair_screen(design, lookup, doors):
    stairs = list(csv.reader(design("共用/台阶压到人行道的房子.csv").decode("utf-8-sig").splitlines()))[1:]
    levels = {}
    for area in sorted({row[0] for row in stairs}):
        for row in json.loads(design(area + "/地图/房子高度.json"))["房子"]:
            levels[area, str(row[0])] = float(row[1])
        if not any(name == area for name, _ in lookup):
            for feature in json.loads(design(area + "/地图/房子.geojson"))["features"]:
                prop = feature["properties"]
                lookup[area, str(prop["id"])] = prop.get("door")
    for area, key, _, _, _, count, _, method, drop, depth in stairs:
        level = levels.get((area, key))
        point = lookup.get((area, key))
        if level is None or not point or not doors.get(key):
            yield [area, key, method, "缺数据", "", "", "", drop, depth]
            continue
        dist, height = min((math.dist(point, (a, b)), h) for _, a, b, h in doors[key])
        threshold = level - float(drop)
        state = ("门位偏差" if dist > .3 else "接近目标" if abs(height-threshold) <= .05
                 else "接近一楼" if abs(height-level) <= .05 else "其他高度")
        yield [area, key, method, state, round(dist, 3), round(height, 3), round(threshold, 3), drop, depth]


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("centres")
    parser.add_argument("revision")
    parser.add_argument("--stairs", action="store_true")
    sys.stdout.reconfigure(encoding="utf-8", newline="")
    args = parser.parse_args()
    main(args.centres, args.revision, args.stairs)
