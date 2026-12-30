"""Prove each variant's spans remove identical triangles, independent of surrounding lamps."""
import csv
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path("tools/country").resolve()))
import signal8_moves as build
import signal_moves as old


def selected(path, off, start, n, rows):
    raw = rows[path.split("/")[1], path, off, 0]
    canonical, change = build.delta(path, off, len(raw))
    assert 0 <= start + change <= len(raw) - n
    return len(raw), change, raw[start + change:start + change + n]


def run(default, baseline):
    samples = [old.read(folder) for folder in (default, baseline)]
    variants = [build.find_cuts(build.design(), rows) for rows in samples]
    assert variants[0] == variants[1]
    cuts = variants[0][0]
    source = json.loads(build.PLACES.read_bytes())["cuts"]
    results = []
    count = 0
    for path, batches in cuts.items():
        for off, (length, spans) in batches.items():
            assert source[path][str(off)] == [length, spans]
            checked = 0
            for start, n, *_ in spans:
                (a, da, x), (b, db, y) = [
                    selected(path, off, start, n, rows) for rows in samples
                ]
                assert np.array_equal(x, y), (path, off, start)
                count += n
                checked += n
            if a != b:
                results.append([path, off, length, a, da, b, db, checked])
    assert count == 9582 and len(results) == 7
    with Path(__file__).with_name("variants.csv").open("w", encoding="utf8", newline="") as fp:
        w = csv.writer(fp, lineterminator="\n")
        w.writerow(["path", "offset", "canonical", "default", "default_shift",
                    "baseline", "baseline_shift", "matched_triangles"])
        w.writerows(sorted(results))
    print("identical traffic triangles", count, "different batches", len(results))


if __name__ == "__main__":
    run(*(Path(x) for x in sys.argv[1:]))
