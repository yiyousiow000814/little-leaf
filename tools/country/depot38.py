"""Rebuild four independent workshop shells, doors, connected interiors and props.

Run at the repository root. See rail38/depots for the matching #740 revision.
"""
import copy
import csv
import json
import struct
import subprocess
from math import atan2
from pathlib import Path

import numpy as np
import shapely as sh
import outland as shell
import outland_marks
import outland_rooms as rooms
from shell_rebates import write_region

DOC = Path("docs/design/godot3d/homes/rail38/depots")
OUTPUT = Path("game/terrain/depots")
HOUSES = ("城外/房子/散屋/大房子.json", "白鹤城/房子设计/大房子/大房子.json")
IDS = (1966, 1972, 1975, 1978)


def read(path, rev="3a768287"):
    data = subprocess.check_output(
        ["git", "-c", "gc.auto=0", "show", f"{rev}:docs/design/world/codex/{path}"])
    return json.loads(data)


def plans(rev="3a768287"):
    return {r["编号"]: r for name in HOUSES for r in read(name, rev) if r["编号"] in IDS}


def output(name, headers, rows):
    with (DOC / name).open("w", encoding="utf-8-sig", newline="") as fp:
        writer = csv.writer(fp, lineterminator="\n")
        writer.writerow(headers.split())
        writer.writerows(rows)


def fit_header(h):
    # Keep every post and the service wing in plan. Lift the two Crane headers
    # and the taller Leaf track's header to clear the surveyed rail elevations.
    level = h["里面"][0]
    for door in level["门"]:
        if not door.get("大门") or door["宽"] < 4:
            continue
        if h["编号"] == 1978:
            height = 5.55
        elif h["编号"] == 1966 and door["中"] > 7:
            height = 6.08
        else:
            continue
        along = door["向"] == "u"
        axis, mid, half = door["在"], door["中"], door["宽"] / 2
        opening = (mid-half, axis-1, mid+half, axis+1)
        if not along:
            opening = tuple(opening[i] for i in (1, 0, 3, 2))
        new = []
        for band in level["墙"]:
            if band["底"] < height < band["顶"]:
                top = dict(band, 底=height)
                band = copy.deepcopy(dict(band, 顶=height))
                new.extend([band, top])
            else:
                new.append(band)
            if band["底"] < door["高"] or band["顶"] > height:
                continue
            for piece in band["块"]:
                area = rooms.large_plan.polygon(piece["形"]) - sh.box(*opening)
                piece["形"] = [[list(p.exterior.coords)] + [list(r.coords) for r in p.interiors]
                               for p in sh.get_parts(area) if p.area > 1.e-7]
        level["墙"] = new
        door["高"] = height


def crane(h, topo):
    # This workshop uses curved blue tiles and a suspended square paper lamp.
    h["颜色"]["石线和框"] = "#39405a"
    h["颜色"]["铁件"] = "#384054"
    # The 500 mm west return originally covered the last 20 mm of the cut.
    for window in h['里面'][0]['窗']:
        if window['面'] == 'W':
            window['墙厚'] = .47
    spec = h["体量"][0]
    roof = spec["屋顶"]
    lamp, = [p for p in h["外面的东西"] if p["东西"] == "方纸灯"]
    h["外面的东西"].remove(lamp)
    spec["屋顶"] = None
    shell.build(h, topo)
    spec["屋顶"] = roof
    pose = h["位置"]
    f = shell.Local(*pose["门面正中"], pose["一楼地板海拔"], atan2(*pose["往右"][::-1]), "Roofs")
    q = f.sub(lamp["u"], lamp["v"], lamp["底"], key="Timber")
    q.b(0, .24, .68, .079, .55, .088, "39405a")
    q.rod((0, 0, .43), (0, 0, .68), .02, "39405a")
    q.sub(key="PorchLight").b(0, 0, .22, .29, .29, .4, "f7d9a3")
    for x in (-.145, .145):
        for y in (-.145, .145):
            q.b(x, y, .22, .025, .025, .42, "39405a")
    for dz in (.02, .42):
        q.b(0, 0, dz, .34, .34, .046, "39405a")
    a, _, c, end = spec["范围"]
    rim = c + roof["出檐"]
    col = shell.color(roof["料"])
    top = spec["顶"]
    # Curve the gable and roof on identical rows. Ease up only at the four tips.
    def pt(x, y):
        t = abs(x) / c
        lift = max(0, 1. - min(y+.9, end+.9-y) / 4.5)
        z = top + roof["升高"] * (1.-t) * (1.-.22*t) + roof["檐角扬起"] * t*t * lift*lift
        return x, y, z

    for side in (-1, 1):
        ys = [-.9, 0, 1, 2.2, 3.6, end-3.6, end-2.2, end-1, end, end+.9]
        xs = [side*c*i/12 for i in range(13)] + [side*rim]
        for i, (x, u) in enumerate(zip(xs, xs[1:])):
            for y, v in zip(ys, ys[1:]):
                quad = [pt(x, y), pt(u, y), pt(u, v), pt(x, v)]
                if side < 0:
                    quad.reverse()
                underside = [(r, s, z-.105) for r, s, z in quad]
                f.q(*quad, col)
                f.q(*underside[::-1], "b3a99a")
                for j in range(4):
                    edge = [quad[j-1], quad[j]]
                    if any(all(abs(p[axis]-limit) < .001 for p in edge)
                           for axis, limit in ((1, ys[0]), (1, ys[-1]), (0, side*rim))):
                        f.q(*edge, underside[j], underside[j-1], "39405a")
            if i < 12:
                for y in (0, end):
                    p, q = pt(x, y), pt(u, y)
                    f.q((x, y, top-.02), (u, y, top-.02), q, p, "ebe6da")
            if x or side > 0:
                for y, v in zip(ys, ys[1:]):
                    f.rod(pt(x, y), pt(x, v), .08 if not x else .023, "424d6a", n=6)


def emit_rooms(raw, ct, index, bank, props, entries, marks, refs):
    h = rooms.adapt(raw)
    key = str(h["编号"])
    inside, curtains = rooms.furnish.items(h)
    yard = [rooms.furnish.placement(q, q["底"], 3.2) for q in h["外面的东西"] if q["东西"]=="家具"]
    volumes = rooms.register(h, inside, ct)
    assert len(inside) == sum(len(f["家具"]) for f in h["里面"])
    home = rooms.Interior(h, rooms.AREA)
    home.doors = rooms.Hinges(h["编号"], volumes)
    home.mark_obstacles = volumes
    home.mark_layout = inside
    outland_marks.add(home, marks)
    home.z = 0
    # The two red stops on the floor drawing are solid, not painted stripes.
    for item in h["里面的东西"]:
        if item["东西"] == "方块" and item["高"] == .9:
            home.board(item["范围"], item["底"], item["高"], "d8432f", rooms.large_plan.COPPER, solid=True)
    h["里面的东西"] = [q for q in h["里面的东西"] if q.get("高") != .9]
    payload, metrics = home.export()
    inner, lights, collision = rooms.verify(payload)
    pos = h["位置"]
    x, z = pos["门面正中"]
    height = h["里面"][0]["层高"]
    span = rooms.add_record(bank, payload)
    entries.append([key,x,pos["一楼地板海拔"],z,*pos["往右"],h["深"],h["宽"],
                    *span,*metrics,*h["体量"][0]["范围"],height])
    index[key] = rooms.add_record(props, rooms.data([inside, curtains]))
    if yard:
        index[key+"_yard"] = rooms.add_record(props, rooms.data([yard, []]))
    refs.update(row[0] for row in inside + yard)
    return [inner, lights, collision, len(inside), len(yard)]


def seat_guides(topo):
    # The shared shutter template centres each 76 mm guide on the cut edge.
    # Recess into both jambs, keeping the surveyed clear width and the lift.
    guides = shell.mesh.groups["Iron"]
    lifts = [d.pose for d in topo.doors if d.pose[6] == "lift"]
    assert len(guides) == 420 * len(lifts)
    for n, (x, _, z, yaw, width, *_) in enumerate(lifts):
        axis = np.array([np.cos(yaw), np.sin(yaw)])
        for side in range(2):
            begin = 420 * n + 210 * side
            for j in range(begin, begin + 210):
                *points, tint = guides[j]
                tri = np.array(points)
                distance = (tri[:, :2] - [x,z]) @ axis
                assert np.max(np.abs(np.abs(distance) - width / 2)) < .04
                tri[:, :2] += np.sign(distance[0]) * axis * .043
                guides[j] = (*map(tuple, tri), tint)


def bake():
    DOC.mkdir(parents=True, exist_ok=True)
    OUTPUT.mkdir(parents=True, exist_ok=True)
    stock = plans()
    previous = plans("59d6836d")
    rooms.large_plan.PAVING.update(earth=("a98f68", rooms.DIRT), pale=("d2ae7c", rooms.WOOD))
    cat = json.loads((rooms.STORE / "catalog.json").read_bytes())
    ct = rooms.Contacts(cat)
    index, bank, props, entries, marks, refs = {}, bytearray(), bytearray(), [], [], set()
    meta = dict(streams={}, anchors={}, doors={}, faces=0)
    report = []
    with (OUTPUT / "shells.bin").open("wb") as fp:
        for k in IDS:
            h = stock[k]
            key = str(k)
            fit_header(h)
            shell.mesh.groups.clear()
            shell.mesh.collision.clear()
            topo = shell.Topo.__new__(shell.Topo)
            topo.doors = []
            if k == 1978:
                crane(h, topo)
            else:
                shell.build(h, topo)
            seat_guides(topo)
            shell.outland_hardware.apply(h, topo)
            offset = fp.tell()
            parts, bounds = shell.emit(fp, shell.mesh.groups)
            doors = [door.encode(fp) for door in topo.doors]
            meta["anchors"][key] = shell.anchor("large", h)
            meta["streams"][key] = [offset, parts, bounds]
            meta["doors"][key] = doors
            meta["faces"] += sum(n for _,n in parts) + sum(n for d in doors for leaf in d[7] for _,n in leaf[3])
            result = emit_rooms(h, ct, index, bank, props, entries, marks, refs)
            gates = [row for row in doors if row[4] >= 4]
            assert [d[4] for d in gates] == ([5.2] if k == 1975 else [4.7, 4.7])
            report.append([k, h["名字"], *previous[k]["位置"]["门面正中"],
                           *h["位置"]["门面正中"], h["位置"]["一楼地板海拔"],
                           len(doors), len(gates), *result])
    (OUTPUT / "index.json").write_bytes(rooms.data(meta))
    write_region("outland", OUTPUT)
    head = rooms.data(entries)
    (rooms.OUT / "depots.bin").write_bytes(struct.pack("<I", len(head)) + head + bank)
    (rooms.STORE / "depots.bin").write_bytes(props)
    (rooms.STORE / "depots.json").write_bytes(rooms.data(index))
    regions = rooms.STORE / "regions.json"
    palette = json.loads(regions.read_bytes())
    palette["depots"] = sorted({s for key in refs for s in cat[key][6]})
    regions.write_bytes(rooms.data(palette))
    output("depots.csv", "编号 名称 原X 原Y 新X 新Y 地板 外门 铁路门 内门 灯 室内碰撞件 家具 外摆", report)


if __name__ == "__main__":
    bake()
