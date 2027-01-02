"""Recheck completed routes against original street geometry and exact through_walk traces."""
import argparse
import csv
import gzip
import json
import math
from pathlib import Path
import sys
import shapely as sh

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[5]
sys.path.insert(0, str(ROOT / "tools/country"))
import through_walk as walk
import through_match as match

REVISION = "29ae677d"


def check_origin(route, original, db):
    area, kind, index, offset, shift, which_gate = route["street_source"]
    gate, streets = route["gates"][0]
    given = original["gates"][which_gate][0]
    assert route["flights"] == original["flights"] and route["storeys"] == original["storeys"]
    assert gate[1] == given[1] and gate[3:] == given[3:] and abs(shift) + .185 < gate[5] / 2
    for j in (0, 2):
        assert abs(gate[j] - given[j] - shift * given[3 + j // 2]) < .00001
    data = db.read(f"{area}/地图/{kind}.geojson")["features"][index]
    line = sh.geometry.shape(data["geometry"])
    assert kind in ("道路", "路面")
    assert len(streets) == 1 and line.distance(sh.Point(streets[0])) < .001
    return data["properties"]


def check_trace(route, record, path):
    slug, uid, floors, reason, steps = path
    assert (slug,uid) == (route["slug"],route["id"]) == (record["area"],record["id"])
    assert not reason and record["result"] == "pass" and record["stage"] == "return"
    assert len(floors) == int(record["reached"]) == int(route["storeys"])
    assert floors == sorted(set(floors)) and floors[-1] < len(steps)-1
    assert len(steps) == int(record["steps"]) + 1
    gate, street = route["gates"][0]
    assert math.dist(steps[0][::2],street[0]) < .005
    horizontal = max(math.dist(a[::2], b[::2]) for a,b in zip(steps,steps[1:]))
    rise = max(abs(a[1]-b[1]) for a,b in zip(steps,steps[1:]))
    gap = math.dist(steps[0], steps[-1])
    assert horizontal <= .053 and rise <= .29701 and gap <= .0101
    if len(floors) == 1:
        x, _, z = steps[floors[0]]
        assert (x-gate[0])*gate[4]-(z-gate[2])*gate[3] >= 2.34
    return horizontal, rise, gap


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--godot", help="Replay with Godot 4.6.3 and a fresh --work folder")
    parser.add_argument("--work", type=Path)
    args = parser.parse_args()
    walk.REV = REVISION
    db = walk.Source()
    routes = json.loads((HERE / "routes.json").read_bytes())
    base = json.loads((HERE.parents[1] / "round20/approach/input.json").read_bytes())
    original = {(r["slug"],r["id"]):r for r in base}
    confirmed = set()
    try:
        for r in routes:
            key = r["slug"],r["id"]
            assert key not in confirmed
            check_origin(r, original[key], db)
            confirmed.add(key)
    finally:
        db.close()
    if args.godot:
        assert args.work and not args.work.exists()
        folder = match.execute(args.work.resolve(), routes, args.godot)[0][0]
        data = (folder/"paths.jsonl").read_text(encoding="utf8")
    else:
        folder = HERE
        data = gzip.decompress((HERE/"paths.jsonl.gz").read_bytes()).decode()
    with (folder/"walk.csv").open(encoding="utf-8-sig") as stream:
        rows = list(csv.DictReader(stream))
    for r,row,raw in zip(routes,rows,data.splitlines(),strict=True):
        check_trace(r,row,json.loads(raw))
    print("Verified", len(rows), "round trips from #740", REVISION)


if __name__ == "__main__":
    main()
