"""Retry remaining round 18 cases with measured entrances and alternate stair lines.
No hand-placed spawn points, collision or walking overrides. Choose an empty output folder.
Run through_confirm.py --pending first, then pass its root, the destination and Godot.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from through_aisle import aisle, reader
from through_batches import run
from pathlib import Path


def options(case, failure):
    if not case["gates"] or (case["slug"]=="outland" and case["id"] in {"13566","13617","5813","16689","16692"}):
        return
    if failure["stage"].startswith("floor"):
        for gap in [.16, -.16, .26, -.26]:
            shifted = aisle(case, gap)
            if shifted:
                yield dict(shifted, lateral=gap)
    if failure["stage"] in ("street", "entry", "inside", "return"):
        for i, (door, starts) in enumerate(case["gates"][1:], 1):
            if case["slug"] == "star" and case["id"] == "4109":
                continue
            yield dict(case, gates=[[door, starts[:1]]], alt=[i, 0])
        if failure["stage"] in ("street", "return"):
            door, starts = case["gates"][0]
            for j, point in enumerate(starts[1:], 1):
                if (point[0]-door[0])**2+(point[1]-door[2])**2 > 200**2:
                    continue
                yield dict(case, gates=[[door, [point]]], alt=[0, j])


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("source", type=Path)
    ap.add_argument("target", type=Path)
    ap.add_argument("godot")
    ap.add_argument("--workers", type=int, choices=range(1, 7), default=2)
    args = ap.parse_args()
    todo = {}
    for p in sorted(args.source.glob("0*/metrics.json")):
        cases = json.loads(p.with_name("routes.json").read_bytes())
        for case, row in zip(cases, reader(p.with_name("walk.csv")), strict=True):
            key = row["area"], row["id"]
            assert key == (case["slug"],case["id"])
            if row["result"] != "pass":
                todo[key] = options(case,row)
    n = 0
    while todo:
        cases = [c for it in todo.values() if (c := next(it, None))]
        if not cases:
            break
        tasks = []
        for off in range(0,len(cases),7):
            folder = args.target / f"{n:04d}-{off}"
            folder.mkdir(parents=True,exist_ok=False)
            chunk = cases[off:off+7]
            (folder/"routes.json").write_bytes(json.dumps(chunk).encode())
            tasks.append((folder,len(chunk)))
        with ThreadPoolExecutor(args.workers) as pool:
            list(pool.map(lambda job: run(job,args.godot),tasks))
        for folder,_ in tasks:
            for row in reader(folder/"walk.csv"):
                if row["result"] == "pass":
                    del todo[row["area"],row["id"]]
        n += 1


if __name__ == "__main__":
    main()
