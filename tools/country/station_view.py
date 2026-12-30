"""Validate intact station takes and summarize their wall-clock frame intervals.

Run with one or both adapter passes in the same output directory.
The profiler's viewport GPU times are asynchronous, not matched frame IDs.
"""
import argparse
import csv
import json
from collections import defaultdict
from math import ceil, isclose
from pathlib import Path

SHOPS = "17655 17654 17653 17652 17651 17452 17451 17450 17449 17448 17656 17657".split()
EXTRA = {"street": ["17655", "17452"], "across": ["17652", "17449"]}
FRAME_COUNTS = {"street": 301, "across": 121, "entrance": 211}


def scene_keys(mode):
    if mode == "warm":
        return {"17652-entrance"}
    if mode == "audit":
        items = {f"{id_}-door" for id_ in SHOPS}
        items.update("17655-" + name for name in ("plaster", "timber", "corner", "foot", "kerb", "evening"))
        items.update(("17655-near", "17449-near", "17451-near", "17654-glazing"))
        return items
    expected = EXTRA.copy()
    if mode == "frames":
        expected["entrance"] = SHOPS
    else:
        for key in ("front", "stone", "goods", "counter"):
            expected[key] = SHOPS
        for key in ("stairs", "up", "rear"):
            expected[key] = ["17655", "17451"]
    return {f"{id_}-{key}" for key, ids in expected.items() for id_ in ids}


def describe(tag, data):
    costs = [int(row["wall_us"]) for row in data]
    ordered = sorted(costs)
    gpu = sorted(float(row["viewport_gpu_ms"]) for row in data)
    draws = [int(row["draws"]) for row in data]
    n = len(costs)
    assert n > 0 and min(costs) > 0
    return dict(take=tag, n=n, fps=round(n * 1e6 / sum(costs), 2),
                p95_ms=ordered[ceil(n*.95)-1] / 1000, p99_ms=ordered[ceil(n*.99)-1] / 1000,
                worst_ms=max(costs) / 1000, worst_frame=costs.index(max(costs)),
                over_60=sum(us * 60 > 1_000_000 for us in costs),
                over_30=sum(us * 30 > 1_000_000 for us in costs),
                over_50ms=sum(us > 50000 for us in costs),
                unfocused=sum(row["focused"] == "0" for row in data),
                gpu_p95_ms=round(gpu[ceil(n*.95)-1], 3) if max(gpu) > 0 else None,
                gpu_missing=sum(t <= 0 for t in gpu), max_draws=max(draws),
                max_primitives=max(int(row["primitives"]) for row in data))


def verify(folder):
    samples = json.loads((folder / "samples.json").read_bytes())
    mode = samples["mode"]
    assert not samples["failures"] and set(samples["scenes"]) == scene_keys(mode), folder
    assert samples["viewport"] == "(1920, 1080)" and samples["renderer"] == "forward_plus"
    assert samples["preset"] == folder.parent.name and samples["hour"] == 14
    print(samples["gpu"], samples["preset"], mode, len(samples["scenes"]))
    if mode in ("views", "audit"):
        for tag, item in samples["scenes"].items():
            assert item["settled"] and item["saved"] and item["size"] == samples["viewport"], tag
            assert isclose(item.get("hour", 14), 18.22 if tag.endswith("-evening") else 14, abs_tol=.001), tag
            jpg = (folder / (tag + ".jpg")).read_bytes()
            assert jpg[:2] == b"\xff\xd8" and jpg[-2:] == b"\xff\xd9", tag
        return samples["source"], {}
    takes = defaultdict(list)
    with (folder / "frames.csv").open(encoding="utf-8") as source:
        frames = list(csv.DictReader(source))
    for row in frames:
        assert int(row["frame"]) == len(takes[row["take"]]), row
        takes[row["take"]].append(row)
    assert set(takes) == set(samples["scenes"])
    details = []
    for tag, rows in takes.items():
        m = samples["scenes"][tag]
        stats = describe(tag, rows)
        assert stats["n"] == FRAME_COUNTS[tag.split("-")[1]] == m["n"] and m["settled"], tag
        assert isclose(stats["fps"], m["fps"], abs_tol=.006), tag
        details.append(stats)
    total = describe("all", frames)
    with (folder / "summary.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=total.keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(details + [total])
    print(total)
    return samples["source"], {tag: [(r["eye_x"], r["eye_y"], r["eye_z"]) for r in rows]
                               for tag, rows in takes.items()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    args = parser.parse_args()
    results = [verify(p.parent) for p in args.root.glob("*/*/*/samples.json")]
    assert results and len({r[0] for r in results}) == 1, "No results or inconsistent street.json"
    paths = [r[1] for r in results if r[1]]
    full = [p for p in paths if len(p) == 16]
    if full:
        assert all(r == full[0][k] for p in paths for k, r in p.items()), "Camera routes differ across adapters"


if __name__ == "__main__":
    main()
