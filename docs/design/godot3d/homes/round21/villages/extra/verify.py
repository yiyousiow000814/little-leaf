"""Replay extra routes and apply all of the prior village checks unchanged."""
import argparse
import csv
import gzip
import json
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
checks = runpy.run_path(str(HERE.parent / "verify.py"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--godot")
    parser.add_argument("--work", type=Path)
    args = parser.parse_args()
    walk = checks["walk"]
    walk.REV = checks["REVISION"]
    routes = json.loads((HERE / "routes.json").read_bytes())
    base = json.loads((HERE.parents[2] / "round20/approach/input.json").read_bytes())
    original = {(r["slug"],r["id"]): r for r in base}
    assert sorted(int(r["id"]) for r in routes) == [401,2484,8019,16624]
    db = walk.Source()
    try:
        for r in routes:
            checks["check_origin"](r,original[r["slug"],r["id"]],db)
    finally:
        db.close()
    if args.godot:
        assert args.work and not args.work.exists()
        root = checks["match"].execute(args.work.resolve(),routes,args.godot)[0][0]
        paths = (root / "paths.jsonl").read_bytes()
    else:
        root = HERE
        paths = gzip.decompress((HERE / "paths.jsonl.gz").read_bytes())
    with (root / "walk.csv").open(encoding="utf-8-sig") as fp:
        for r,row,raw in zip(routes,csv.DictReader(fp),paths.splitlines(),strict=True):
            checks["check_trace"](r,row,json.loads(raw))
    print("Verified",len(routes),"additional round trips")


if __name__ == "__main__":
    main()
