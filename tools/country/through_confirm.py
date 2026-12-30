"""Replay the measured round 18 cases, using their actual street/door choices.
Usage: python tools/country/through_confirm.py <empty-folder> [--godot <path>] [--workers 4]
The selected street and surveyed entrance do not replace any collision samples.
"""

import argparse
import csv
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from through_batches import ROOT, run

HERE = Path(__file__).resolve().parent
REPORT = ROOT / "docs/design/godot3d/homes/round18"


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("folder", type=Path)
    ap.add_argument("--godot")
    ap.add_argument("--workers", type=int, choices=range(1, 5), default=1)
    ap.add_argument("--pending", action="store_true",
                    help="Only retest cases not yet passed in round 18.")
    args = ap.parse_args()
    target = args.folder.resolve()
    target.mkdir(parents=True, exist_ok=True)
    with (REPORT / "walk.csv").open(encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    if args.pending:
        rows = [r for r in rows if r["result"] != "pass"]
    routes = {}
    for area in ["", "oasis", "fogport"]:
        bank = target / (area or "default")
        extra = []
        if area:
            keys = [r["id"] for r in rows if r["category"] == "additional" and r["area"] == area]
            if not keys:
                continue
            extra = [area, "--only", *keys]
        if not (bank / "routes.json").exists():
            subprocess.run(
                [sys.executable, str(HERE / "through_walk.py"), str(bank), *extra], check=True
            )
        for r in json.loads((bank / "routes.json").read_bytes()):
            routes[r["slug"], r["id"]] = r
    groups = []
    for row in rows:
        item = routes[row["area"], row["id"]]
        g = int(row["gate"])
        s = int(row["street"])
        if g or s:
            gate, starts = item["gates"][g]
            item = dict(item, gates=[[gate, [starts[s]]]], alt=[g, s])
        groups.append(item)

    def order(item):
        if not item["gates"]:
            return item["slug"], 0, 0, item["id"]
        g = item["gates"][0][0]
        return item["slug"], int(g[0] // 100), int(g[2] // 100), item["id"]

    groups.sort(key=order)
    work = []
    for i in range(0, len(groups), 24):
        part = groups[i : i + 24]
        f = target / f"{i // 24:04d}-{part[0]['slug']}"
        f.mkdir(exist_ok=True)
        data = json.dumps(part, ensure_ascii=False, separators=(",", ":")).encode()
        dest = f / "routes.json"
        if dest.exists() and dest.read_bytes() != data:
            raise ValueError("New route inputs, use a fresh folder")
        dest.write_bytes(data)
        work.append((f, len(part)))
    print("Prepared", len(groups), "in", len(work), "batches", flush=True)
    if args.godot:
        with ThreadPoolExecutor(args.workers) as pool:
            list(pool.map(lambda task: run(task, args.godot), work))


if __name__ == "__main__":
    main()
