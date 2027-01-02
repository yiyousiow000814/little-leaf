"""Rerun measured cases using game collisions in a fresh output directory."""
import json
from pathlib import Path
import argparse
from concurrent.futures import ThreadPoolExecutor
from through_batches import run


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("cases", type=Path)
    ap.add_argument("target", type=Path)
    ap.add_argument("godot")
    ap.add_argument("--workers", type=int, choices=range(1, 7), default=3)
    args = ap.parse_args()
    cases = json.loads(args.cases.read_bytes())
    assert len({(c["slug"],c["id"]) for c in cases}) == len(cases)
    work = []
    for offset in range(0, len(cases), 14):
        part = cases[offset:offset+14]
        folder = args.target / f"{offset//14:04d}-{part[0]['slug']}"
        folder.mkdir(parents=True, exist_ok=False)
        (folder/"routes.json").write_bytes(json.dumps(part, separators=(',',':')).encode())
        work.append((folder,len(part)))
    with ThreadPoolExecutor(args.workers) as pool:
        list(pool.map(lambda task: run(task, args.godot), work))


if __name__ == "__main__":
    main()
