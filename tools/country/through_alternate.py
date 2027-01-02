"""Retry only actual other surveyed doors or street origins with the unchanged #765 walk."""

import csv
import json
import sys
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path.cwd() / "tools/country"))
from through_batches import run


def rows(p):
    with p.open(encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


root = Path(sys.argv[1])
godot = sys.argv[2]
out = Path(sys.argv[3])
out.mkdir(exist_ok=True)
ids = {(r["area"], r["id"]): r for r in rows(root / "index.csv") if r["batch"]}
batchlist = sorted({r["batch"] for r in ids.values()})


def run_alt(origins):
    queue = []
    for base in origins:
        d = root / base
        routes = {(r["slug"], r["id"]): r for r in json.loads((d / "routes.json").read_bytes())}
        for row in rows(d / "walk.csv"):
            if row["result"] == "pass":
                continue
            r = routes[row["area"], row["id"]]
            if not r["gates"]:
                continue
            if len(r["gates"]) > 1:
                k, idx = 1, 0
            elif row["stage"] == "street" and len(r["gates"][0][1]) > 1:
                k, idx = 0, 1
            else:
                continue
            g, s = r["gates"][k]
            queue.append(dict(r, gates=[[g, [s[idx]]]], alt=[k, idx], old=row["reason"]))
    tasks = []
    for i in range(0, len(queue), 18):
        chunk = queue[i : i + 18]
        folder = out / (origins[0] + "-" + str(i))
        folder.mkdir(exist_ok=True)
        text = json.dumps(chunk, ensure_ascii=False, separators=(",", ":")).encode()
        p = folder / "routes.json"
        if p.exists():
            assert p.read_bytes() == text
        else:
            p.write_bytes(text)
        tasks.append((folder, len(chunk)))
    with ThreadPoolExecutor(2) as pool:
        for _ in pool.map(lambda t: run(t, godot), tasks):
            pass
    for folder, n in tasks:
        items = json.loads((folder / "routes.json").read_bytes())
        checks = rows(folder / "walk.csv")
        assert len(items) == len(checks)
        for item, r in zip(items, checks):
            assert (item["slug"], item["id"]) == (r["area"], r["id"])
            r.update(
                first=item["old"],
                gate=item["alt"][0],
                street=item["alt"][1],
                category=ids[r["area"], r["id"]]["category"],
            )
            known.append(r)


known = []
for start, stop in [(0, 34)] + [
    (i, min(i + 16, len(batchlist))) for i in range(34, len(batchlist), 16)
]:
    origins = batchlist[start:stop]
    until = time.time() + 2500
    while not all((root / k / "metrics.json").is_file() for k in origins):
        if time.time() > until:
            raise RuntimeError("Missing main measurements")
        time.sleep(12)
    run_alt(origins)
    with (out / "alternates.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(known[0]))
        w.writeheader()
        w.writerows(known)
    print(
        stop,
        "secondary checks",
        len(known),
        Counter(v["category"] for v in known if v["result"] == "pass"),
        flush=True,
    )
