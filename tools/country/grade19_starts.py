"""Prepare independent street-to-door inputs for the existing through_walk.gd.
Inputs from through_confirm.py remain intact. No start height or foot sample is supplied.
"""
import argparse
import csv
import json
import math
from pathlib import Path

import shapely as sh
from through_walk import DOC, GAME, Source, entrances


def read_table(path):
    with path.open(encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream))


def doors(area):
    if area == "outland":
        data = json.loads((GAME / "terrain/outland/index.json").read_bytes())
        for key, items in data["doors"].items():
            for x, y, z, angle, width, height, *_ in items:
                yield key, [x, y, z, math.cos(angle), math.sin(angle), width, height]
    else:
        gates, patches = entrances(area)
        if patches:
            patches[0].close()
        for gate in gates:
            yield gate[0], gate[1:8]


def nearest(gate, roads, shift):
    x, _, z, dx, dz, *_ = gate
    origin = sh.Point(x, z)
    road = roads.geometries[roads.nearest(origin)]
    chain = road.project(origin)
    start = road.interpolate(max(0.0, min(road.length, chain + shift)))
    forward = (x - start.x) * dz - (z - start.y) * dx
    return origin.distance(start), gate, [round(start.x, 4), round(start.y, 4)], forward


def prepare(source, original, shift, index):
    with (DOC / "wheat/traces.csv").open(encoding="utf-8-sig") as stream:
        districts = {r[1]: r[0] for r in list(csv.reader(stream))[1:]}
    districts.update(cape="南角", outland="散屋")
    extras, table, grades = [], [], []
    rows = read_table(DOC / "round18/confirm/test.csv")
    for area in sorted({r["area"] for r in rows}):
        subset = [r for r in rows if r["area"] == area and
                  r["reason"] in ("unresolved_start", "grade")]
        if not subset:
            continue
        gates = list(doors(area))
        roads = source.roads(districts[area])
        for row in subset:
            path = original / row["batch"] / "routes.json"
            key = row["id"]
            item = next(r for r in json.loads(path.read_bytes())
                        if (r["slug"], r["id"]) == (area, key))
            if row["reason"] == "grade":
                # The ticket booth has its door at the opposite end of the shell.
                # The interior spans x=24947.3..24952.7, on the east of x=24947.
                if area == "star" and key == "16575":
                    g = item["gates"][0][0]
                    assert g[0] == 24947.0 and g[4] == -1.0
                    g[3], g[4] = -g[3], -g[4]
                if index:
                    gate, candidates = item["gates"][0]
                    if len(candidates) <= index:
                        continue
                    item["gates"] = [[gate, candidates[index:]]]
                grades.append(item)
                continue
            assert not item["gates"]
            distance, g, p, forward = min(
                (nearest(g, roads, shift) for uid, g in gates if uid == key),
                key=lambda result: result[0])
            extras.append(dict(item, gates=[[g, [p]]]))
            table.append([area, key, item["name"], g[0], g[2], *p, round(distance, 2),
                          round(forward, 2), shift])
    return grades, extras, table


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("confirm", type=Path)
    ap.add_argument("output", type=Path)
    ap.add_argument("--shift", type=float, choices=(-3., 0., 3.), default=0.)
    ap.add_argument("--index", type=int, choices=range(4), default=0)
    args = ap.parse_args()
    source = Source()
    try:
        grades, extras, table = prepare(source, args.confirm, args.shift, args.index)
    finally:
        source.close()
    args.output.mkdir(parents=True, exist_ok=True)
    for name, routes in (("grades", grades), ("streets", extras)):
        folder = args.output / name
        folder.mkdir(exist_ok=True)
        target = folder / "routes.json"
        with target.open("x", encoding="utf8") as fp:
            json.dump(routes, fp, ensure_ascii=False, separators=(",", ":"))
    with (args.output / "starts.csv").open("x", newline="", encoding="utf-8-sig") as fp:
        writer = csv.writer(fp, lineterminator="\n")
        writer.writerow("area id name door_x door_z street_x street_z metres forward shift".split())
        writer.writerows(table)
    print(len(grades), "grade inputs,", len(extras), "supplemental street starts")


if __name__ == "__main__":
    main()
