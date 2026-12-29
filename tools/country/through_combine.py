"""Run from #765 root with same main and alternate outputs. Retain failed first attempts."""

import collections
import csv
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

root, alt, target = map(Path, sys.argv[1:4])
target.mkdir(exist_ok=True)


def read(path):
    with path.open(encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def write(file, rows):
    with (target / file).open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, list(rows[0]),lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def key(r):
    return r["area"], r["id"]


index = {key(i): i for i in read(root / "index.csv") if i["batch"]}
runner = hashlib.sha256(Path("tools/country/through_walk.gd").read_bytes()).hexdigest()


def gather(base):
    result = {}
    for log in sorted(base.glob("*/metrics.json")):
        folder = log.parent
        m = json.loads(log.read_text())
        assert runner == m["script"]
        rows = read(folder / "walk.csv")
        assert len(rows) == m["total"] and m["passes"] == sum(r["result"] == "pass" for r in rows)
        route = json.loads((folder / "routes.json").read_bytes())
        assert len(route) == len(rows)
        with (folder / "paths.jsonl").open(encoding="utf-8") as paths:
            for r, design, line in zip(rows, route, paths, strict=True):
                k = key(r)
                assert k in index and k not in result and k == (design["slug"], design["id"])
                if base == root:
                    assert index[k]["batch"] == folder.name
                visits = json.loads(line)
                assert tuple(visits[:2]) == k
                seq = visits[4]
                assert max(0, len(seq) - 1) == int(r["steps"])
                passed = r["result"] == "pass"
                assert not passed or len(visits[2]) == int(r["storeys"]) == int(r["reached"]) > 0
                verified = passed
                dx = dy = gap = 0
                if passed:
                    points = np.array(seq)
                    steps = np.diff(points, axis=0)
                    dx = np.max(np.hypot(steps[:, 0], steps[:, 2]))
                    dy = np.max(np.abs(steps[:, 1]))
                    gap = np.linalg.norm(points[0] - points[-1])
                    verified = (
                        dx <= 0.053
                        and dy <= 0.29701
                        and gap <= 0.0101
                        and visits[2] == sorted(set(visits[2]))
                        and max(visits[2]) < len(seq)
                    )
                result[k] = {
                    **r,
                    "category": index[k]["category"],
                    "batch": folder.name,
                    "name": index[k]["name"],
                    "use": index[k]["use"],
                    "verified": int(verified),
                    "max_horizontal": round(float(dx), 6),
                    "max_vertical": round(float(dy), 6),
                    "return_gap": round(float(gap), 6),
                    "gate": design.get("alt", [0, 0])[0],
                    "street": design.get("alt", [0, 0])[1],
                    "detail": visits[3],
                }
    return result


first = gather(root)
second = gather(alt)
assert all(k in first and not first[k]["verified"] for k in second)
final = {**first, **{k: v for k, v in second.items() if v["verified"]}}
for label, scope in [("main", first), ("retry", second), ("total", final)]:
    print(
        label,
        len(scope),
        sum(v["verified"] for v in scope.values()),
        "flags",
        sum(v["result"] == "pass" and not v["verified"] for v in scope.values()),
    )
    if scope:
        write(label + ".csv", list(scope.values()))


def summary(label, subset):
    ok = [v for v in subset if v["verified"]]
    return {
        "scope": label,
        "checked": len(subset),
        "pass": len(ok),
        "extra": sum(key(v) in second for v in ok),
        "open": len(subset) - len(ok),
        "floors": sum(int(v["reached"]) for v in ok),
        "steps": sum(int(v["steps"]) for v in ok),
        "metres": round(sum(float(v["metres"]) for v in ok), 2),
        "max_horizontal": max((v["max_horizontal"] for v in ok), default=0),
        "max_vertical": max((v["max_vertical"] for v in ok), default=0),
    }


totals = [summary("all", list(final.values()))]
for cat in sorted({v["category"] for v in final.values()}):
    totals.append(summary(cat, [r for r in final.values() if r["category"] == cat]))
for r in totals:
    print(r)
write("summary.csv", totals)
write(
    "districts.csv",
    [
        summary(d, [v for v in final.values() if v["area"] == d])
        for d in sorted({r["area"] for r in final.values()})
    ],
)
write("review.csv", [v for v in final.values() if not v["verified"]])
print("queued total", len(index), "tested", len(first))
print(
    "remaining by reason", collections.Counter(v["reason"] for v in final.values() if not v["verified"])
)
