"""Reproduce #740 station survey. Run inside the checkout with Python 3.11+."""
import csv
import json
import math
from pathlib import Path
import subprocess

BASE = "37e10e89:docs/design/world/codex/海边小镇/"
HERE = Path(__file__).resolve().parent


def read(name):
    return json.loads(subprocess.check_output(["git", "show", BASE + name]))


def table(name, columns, rows):
    with (HERE / name).open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(columns.split())
        for row in rows:
            writer.writerow(round(x, 4) if isinstance(x, float) else x for x in row)


station, = [r for r in read("房子设计/大房子/大房子.json") if r["编号"] == 57]
position = station["位置"]
x, y = position["门面正中"]
c, s = position["往右"]
origin = position["一楼地板海拔"]


def map_point(u, v):
    return x + c*u + s*v, y + s*u - c*v


def local(p):
    a, b, z = p
    d = c*c + s*s
    return ((a-x)*c + (b-y)*s)/d, ((a-x)*s - (b-y)*c)/d, z


levels = station["里面"]
assert station["地图编号"] == [57, 56, 55, 16606]
assert [len(l["家具"]) for l in levels] == [30, 48, 24]
doors = []
for floor, lev in enumerate(levels):
    h = origin + lev["地板高"]
    for opening in lev["门"]:
        if opening.get("大门"):
            assert opening["向"] == "u"
            u, v = opening["中"], opening["在"]
            doors.append([floor, opening["面"], u, v, *map_point(u,v), h, opening["宽"], opening["高"]])
    for flight in lev["楼梯"]:
        if flight["往上"]:
            assert math.isclose(h + flight["升高"], origin + levels[floor+1]["地板高"])
table("doors.csv", "level_from_zero face u v east south sill width height", doors)

parts = station["外面的东西"]
lamp, stair = parts[47], parts[63]
a,b,d,e = stair["范围"]
assert a < lamp["u"] < d and b < lamp["v"] < e
count = math.ceil(stair["升高"]/.18)
step = 1 + math.floor((lamp["u"]-a)*count/(d-a))
top = origin + stair["底"] + stair["升高"]*step/count
print("Lamp at", map_point(lamp["u"], lamp["v"]), "intersects step", step, "of", count)
print("Tread", top, "lamp top", origin + lamp["底"] + 3.7)
print("Roof stay gap to sheet",parts[67]["起点"][2]-parts[64]["底"]-parts[64]["高"])

rails = []
for segment in read("地图/铁路高度.json")["铁路分段"]:
    pts = [local(v) for v in segment["线形"]]
    for p, q in zip(pts,pts[1:]):
        if p[0] <= 0 < q[0] and 15 < p[1] < 38:
            track = min(parts[10:13], key=lambda f:abs(f["v"]-p[1]))
            stop = pts[-1]
            v = p[1]-p[0]*(q[1]-p[1])/(q[0]-p[0])
            h = p[2]-p[0]*(q[2]-p[2])/(q[0]-p[0])
            rails.append([track["v"],origin + track["底"],v,h,track["u"][-1],
                          *stop, *map_point(*stop[:2])])
assert len(rails) == 3
table("rails.csv", "design_v design_h map_v_at_u0 map_h_at_u0 design_end_u segment_end_u segment_end_v segment_end_h end_east end_south", sorted(rails))
