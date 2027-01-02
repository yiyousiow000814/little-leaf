"""Check the game's measured walks against #740's public decking and the existing wooden returns."""
import csv
import hashlib
import json
import re
import sys
from pathlib import Path

import numpy as np
import shapely as sh

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent / "breeze"))
from shore import layers


def wood(rows, key, gate, feet):
    """Test unmatched feet against the three kinds of local collision slabs in pier.gd."""
    if key not in rows:
        return np.zeros(len(feet), dtype=bool)
    x, y, z, a, b, *_ = gate
    local = (feet[:, [0, 2]] - [x, z]) @ np.array([[a, -b], [b, a]]) / np.hypot(a, b)
    offset, depth, *elbow = rows[key]
    side = np.sign(offset)
    u, v = local.T
    # Allow two millimetres for float32 coordinates at map (7000, 15000).
    def between(coords, lo, hi):
        return (lo - .002 <= coords) & (coords <= hi + .002)

    inside = between(u * side, -.8, abs(offset) + 1.60) & between(v, .61, 2.21)
    inside |= between(u * side, abs(offset), abs(offset) + 1.60) & between(v, -depth, .61)
    if elbow:
        inside |= between(u, elbow[0], offset) & between(v, -min(6.35, depth), .61)
    return inside & (np.abs(feet[:, 1] - y) < .002)


def check_treads(x, heights):
    profile = {6966: [2.819 - .159 * i for i in range(8)] + [1.55],
               7222: [2.003, 1.852, 1.701, 1.55]}[int(x)]
    for level in profile:
        indices = np.flatnonzero(abs(heights - level) < .002)
        assert indices.size, (x, level)
        heights = heights[indices[0] + 1:]


def audit(run):
    src = json.loads((here / "routes.json").read_bytes())
    routes = json.loads((run / "routes.json").read_bytes())
    traces = [json.loads(line) for line in (run / "paths.jsonl").read_bytes().splitlines()]
    with (run / "walk.csv").open(encoding="utf-8-sig") as fp:
        checks = list(csv.DictReader(fp))
    keys = {r["id"] for r in src}
    assert len(keys) == len(src) == len(routes) == len(checks) == len(traces) == 17
    with (here.parent / "breeze/measurements.csv").open(encoding="utf-8-sig") as fp:
        assert not keys.intersection(row["id"] for row in csv.DictReader(fp))
    houses = {str(p["id"]): (p, g) for p, g in layers("房子") if str(p["id"]) in keys}
    plots = layers("地块")
    piers = [g for p, g in plots if p["kind"] == "pier"][:35]
    decks = [g for p, g in plots if p["kind"] == "deck"]
    paths = [g.buffer(p["width"] / 2) for p, g in layers("道路") if g.intersects(piers[0])]
    assert len(paths) == 3
    area = sh.union_all(piers + paths + decks)
    pier_gd = Path("game/terrain/places/pier.gd").read_text(encoding="utf-8")
    slabs = {k: json.loads(d) for k, d in re.findall(r"^\s*(\d+): (\[.*?\])", pier_gd, re.M)}
    summary = []
    for original, route, row, (slug, key, visits, reason, trace) in zip(src, routes, checks, traces):
        assert slug == route["slug"] == row["area"] == "breeze"
        assert key == original["id"] == route["id"] == row["id"]
        assert row["stage"] == "return" and row["result"] == "pass" and not reason
        assert len(trace) == int(row["steps"]) + 1
        assert len(visits) == int(row["storeys"]) == 1
        old_gate, old_street = original["gates"][0]
        gate, street = route["gates"][0]
        assert gate == old_gate
        x, y, z, a, b, *_ = gate
        meta, house = houses[key]
        feet = np.asarray(trace)
        first = feet[0]
        assert np.linalg.norm(first[[0, 2]] - street[0]) < .002
        inside = feet[visits[0]]
        assert house.contains(sh.Point(inside[[0, 2]]))
        depth = (inside[0] - x)*b - (inside[2] - z)*a
        assert depth > 2.34 and abs(inside[1] - y) < .01
        check_treads(first[0], feet[:visits[0], 1])
        check_treads(first[0], feet[:visits[0]:-1, 1])
        delta = np.diff(feet, axis=0)
        step = np.linalg.norm(delta[:, [0, 2]], axis=1).max()
        vertical = abs(delta[:, 1]).max()
        gap = np.linalg.norm(feet[-1] - first)
        assert step < .054 and vertical < .17 and gap < .01
        geom = area.union(house)
        sh.prepare(geom)
        extra = feet[~sh.intersects_xy(geom, feet[:, 0], feet[:, 2])]
        assert wood(slabs, key, gate, extra).all(), (key, extra[:1])
        summary.append([key, meta["use"], *old_street[0], row["start_x"], row["start_z"],
                        x, z, y, *inside.round(4), round(depth, 4), len(delta), row["metres"],
                        round(gap, 6), round(step, 6), round(vertical, 6), row["result"],
                        len(extra), round(sh.Point(x, z).distance(sh.Point(meta["door"])), 4)])
    with (here / "measurements.csv").open("w", encoding="utf-8-sig", newline="") as fp:
        w = csv.writer(fp, lineterminator="\n")
        w.writerow("id,use,previous_x,previous_z,start_x,start_z,door_x,door_z,door_h,inside_x,inside_h,inside_z,depth,steps,metres,return_gap,max_step,max_rise,result,return_board_samples,door_map_offset".split(","))
        w.writerows(summary)
    print("routes", hashlib.sha256((run / "routes.json").read_bytes()).hexdigest())
    print("n steps metres gap step rise", len(summary), sum(r[13] for r in summary),
          round(sum(float(r[14]) for r in summary), 3), *(float(max(r[i] for r in summary)) for i in (15, 16, 17)))


if __name__ == "__main__":
    audit(Path(sys.argv[1]))
