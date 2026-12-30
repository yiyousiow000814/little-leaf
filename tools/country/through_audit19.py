"""Reconcile round 18 failures against independent round trips, one identity once."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import re

import numpy as np


def read(path):
    with path.open(encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def save(p, rows):
    with p.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("verify", type=Path)
    ap.add_argument("straight", type=Path)
    ap.add_argument("piers", type=Path)
    ap.add_argument("target", type=Path)
    args = ap.parse_args()
    src = Path("docs/design/godot3d/homes/round18/confirm/test.csv")
    missing = {(r["area"], r["id"]) for r in read(src) if r["result"] != "pass"}
    cases = {}
    routes = []
    digest = hashlib.sha256(Path(__file__).with_name("through_walk.gd").read_bytes()).hexdigest()
    dirs = [f.parent for f in sorted(args.verify.glob("0*/metrics.json"))]
    for folder in dirs + [args.straight, args.piers]:
        records = read(folder / "walk.csv")
        data = json.loads((folder / "routes.json").read_bytes())
        batch = folder in dirs
        if batch:
            metrics = json.loads((folder / "metrics.json").read_bytes())
            assert metrics["total"] == len(records) and metrics["script"] == digest
            assert metrics["passes"] == sum(v["result"] == "pass" for v in records)
            routes.extend(data)
        log = (folder / ("godot.log" if batch else "log.txt")).read_text(encoding="utf8", errors="replace")
        assert not re.search(r"(SCRIPT )?ERROR:", log), folder
        with (folder / "paths.jsonl").open(encoding="utf8") as lines:
            for v, design, line in zip(records, data, lines, strict=True):
                a, k, visited, detail, seq = json.loads(line)
                key = (a, k)
                assert key in missing and key not in cases
                assert key == (v["area"], v["id"]) == (design["slug"], design["id"])
                assert max(0, len(seq)-1) == int(v["steps"])
                diff = rise = end = ""
                if v["result"] == "pass":
                    xyz = np.array(seq)
                    delta = np.diff(xyz, axis=0)
                    diff = float(np.max(np.hypot(delta[:, 0], delta[:, 2])))
                    rise = float(np.max(abs(delta[:, 1])))
                    end = float(np.linalg.norm(xyz[-1] - xyz[0]))
                    assert len(visited) == int(v["storeys"]) == int(v["reached"]) > 0
                    assert sorted(set(visited)) == visited and 0 <= visited[0] <= visited[-1] < len(seq)
                    assert diff <= .053 and rise <= .29701 and end <= .0101, (key, diff, rise, end)
                    diff, rise, end = [round(x, 6) for x in (diff, rise, end)]
                cases[key] = dict(v, batch=folder.name, use=design.get("use"), peak_step=diff,
                                  peak_rise=rise, gap=end, warnings=log.count("WARNING:"))
    assert set(cases) == missing, len(missing - set(cases))
    results = [cases[k] for k in sorted(cases)]
    args.target.mkdir(parents=True, exist_ok=True)
    save(args.target / "test.csv", results)
    save(args.target / "pending.csv", [r for r in results if r["result"] != "pass"])
    (args.target / "routes.json").write_bytes(json.dumps(routes, ensure_ascii=False, separators=(",", ":")).encode())
    print(len(results), sum(r["result"] == "pass" for r in results))


if __name__ == "__main__":
    main()
