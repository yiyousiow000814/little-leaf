"""Export close light pairs for the map owner. Does not change the game."""

import csv
import json
import math
import sys
from pathlib import Path

from scipy.spatial import cKDTree

sys.path.insert(0, "tools/country")
import world_lamps as w

pl = Path("game/terrain/places")
dest = Path(__file__).parent

d = json.loads((pl / "world_lamps.json").read_bytes())
coords = [r for r in d["old"] + d["new"] if r[-1] not in d["skip"]]
m = {r[-1]: r for r in coords}
pts = [r[0:3:2] for r in coords]
tree = cKDTree(pts)
towns = {v: k for k, v in w.towns().items()}
nearby = sorted((coords[i][-1], coords[j][-1]) for i, j in tree.query_pairs(5.0))
old_, fresh, moved_, removed_, wall_ids = w.records()
archive0 = dict(enumerate(w.unique(old_), 10001))


def lookup(i):
    if i < 10001:
        return fresh[i - 1]
    r = archive0[i].copy()
    if i in moved_ and i not in removed_:
        r[2:4] = map(float, [moved_[i]["新 x"], moved_[i]["新 y"]])
    return r


def point(row):
    return lookup(row[-1])[2:4] if row[-1] != 15001 else row[0:3:2]


db = [point(r) for r in coords]
orig = {(coords[i][-1], coords[j][-1]) for i, j in cKDTree(db).query_pairs(5)}


def reason(i, j, a, b):
    if {i, j} in ({12662, 12746}, {12680, 12752}, {12678, 12751}):
        return (
            "普通街灯及斑马线配灯（推断）",
            "两者均为 lamp，过街处灯与盲道同向。建议优先保留过街处灯，核对另一盏的照明范围",
        )
    if a[6] == "antler":
        return (
            "三盏成组灯笼（推断）",
            "地图中连续三条灯笼记录，前一项鸟居。间距小但不判重复",
        )
    if a[3] != b[3]:
        return "不同类型", "灯笼与街灯并置，若视觉拥挤可检查装饰和道路照明分工"
    if a[3] == 1:
        return "同类灯笼", "核对是否成组装饰，不按纯距离删灯"
    if a[6] == "coconut":
        return "同类灯", "与救生圈及梯子相邻，核对是否沿码头布置"
    return "同类灯", "核对是否各照一段路，保留正式图纸位置"


written = []
for i, j in nearby:
    a, b = m[i], m[j]
    assert 15001 not in (i, j)
    source = math.dist(point(a), point(b))
    final = math.dist(a[0:3:2], b[0:3:2])
    pair = []
    for row in (a, b):
        region, kind, x, z, angle, scale = lookup(row[-1])
        assert kind == w.KINDS[row[3]]
        pair.extend([row[-1], region, kind, x, z, scale, angle, row[0], row[2]])
    written.append([round(final, 3), round(source, 3), *pair, *reason(i, j, a, b)])
assert orig <= set(nearby) and len(nearby) == 34 and len(orig) == 33
with (dest / "nearby.csv").open("w", encoding="utf-8-sig", newline="") as f:
    writer = csv.writer(f, lineterminator="\n")
    keys = [
        "编号",
        "地区",
        "类型",
        "地图X",
        "地图Y",
        "比例",
        "朝向弧度",
        "游戏X",
        "游戏Z",
    ]
    writer.writerow(
        [
            "游戏间距m",
            "地图间距m",
            *[label + k for label in ["A", "B"] for k in keys],
            "判断",
            "请地图作者核对",
        ]
    )
    writer.writerows(sorted(written))
print("active", len(coords), "map <=5m", len(orig), "game <=5m", len(nearby))
