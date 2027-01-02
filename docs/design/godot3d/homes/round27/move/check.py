"""Check all station, lamp and village IDs against actual Godot surface bounds."""

import csv
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np

src = Path(sys.argv[1])
old = {
    int(k): v for k, v in json.loads((src / "Lamps/moved.json").read_bytes()).items()
}
folder = Path("game/terrain/places")
catalog = json.loads((folder / "world_lamps.json").read_bytes())
targets = {r[-1]: r for r in catalog["old"]}
spans = json.loads((folder / "lamp_shifts.json").read_bytes())
deletions = set(json.loads((src / "Lamps/removed.json").read_bytes())) | {
    int(i) for i in catalog["wall"] if int(i) in old
}
cuts = {13258, 13357}
hold = (set(catalog["skip"]) & set(old)) - cuts
assert 10016 in hold and hold.isdisjoint(deletions)
deletions.update(hold)
assert {i for i in old if i in catalog["missing"]} == cuts
summary = Counter()
index = {}
for batches in spans.values():
    for _, rows in batches.values():
        for _, n, uid, delta in rows:
            summary[uid] += n
            if uid in index:
                assert delta == index[uid]
            index[uid] = delta
assert {k for k in summary if k > 0} == set(old) - cuts
assert len(old) == 1264 and len(summary) == len(old) - len(cuts) + 28
observed = np.loadtxt(sys.argv[2] + ".csv", delimiter=",")
assert len(observed) == len(index) and {int(i) for i in observed[:, 0]} == set(index)
print("Surveyed spans", len(summary), "in", len(spans), "files")
counts = Counter()
peak = 0.0
for row in observed:
    uid = int(row[0])
    r = old[abs(uid)]
    box = row[1:].reshape(2, 3)
    size = box[1] - box[0]
    err = np.linalg.norm((box.mean(axis=0) - r[:3])[[0, 2]])
    assert (
        err < 0.7
        and size[1] > 1.0
        and np.max(size[[0, 2]]) < (2.12 if uid == 12699 else 2.1)
    ), (uid, box, err)
    if uid < 0 or uid in deletions:
        assert index[uid] == []
        counts["duplicate" if uid < 0 else "delete"] += 1
        continue
    q = targets[uid]
    for sl in (slice(0, 3), slice(7, 10)):
        peak = max(peak, np.linalg.norm(np.subtract(q[sl], r[sl]) - index[uid]))
    counts["move"] += 1
assert counts == {
    "move": len(old) - len(cuts) - len(deletions),
    "duplicate": 28,
    "delete": len(deletions),
}
assert peak < 0.0002, peak
print(counts, "offset roundtrip max m", peak)
with Path(__file__).with_name("moves.csv").open("w", encoding="utf8", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(
        [
            "id",
            "area",
            "source_x",
            "source_z",
            "target_x",
            "target_z",
            "action",
            "faces",
            "duplicate_faces",
        ]
    )
    for i, r in sorted(old.items()):
        q = targets.get(i)
        action = (
            "tunnel"
            if i in cuts
            else "hold"
            if i in hold
            else "wall"
            if str(i) in catalog["wall"]
            else "remove"
            if i in deletions
            else "move"
        )
        w.writerow(
            [
                i,
                r[6],
                r[0],
                r[2],
                q[0] if q else "",
                q[2] if q else "",
                action,
                summary[i],
                summary[-i],
            ]
        )
