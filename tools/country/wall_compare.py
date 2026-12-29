"""Compare identically sampled Godot wall_motion.gd shots. Count adjacent
bright-dark-bright (or inverse) events, not the magnitude of camera motion.
Usage: python tools/country/wall_compare.py <before> <after> <report.csv>
"""

import csv
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from concurrent.futures import ThreadPoolExecutor


def stats(tag):
    folder = Path(tag)

    def one(f):
        id = f.stem[:-2]
        if not (folder / (id + "-5.png")).is_file():
            return id, None
        frames = np.asarray(
            [
                np.asarray(Image.open(folder / (id + f"-{i}.png")).convert("L"))
                for i in range(6)
            ],
            dtype="int16",
        )
        diff = np.diff(frames, axis=0)
        flip = (diff[:-1] * np.sign(diff[1:]) < -12) & (abs(diff[1:]) > 12)
        return id, [
            int(flip.sum()),
            int((flip.sum(axis=0) >= 2).sum()),
            round(float(abs(diff).mean()), 3),
        ]

    with ThreadPoolExecutor(max_workers=8) as pool:
        return {k: v for k, v in pool.map(one, folder.glob("*-0.png")) if v}


def main():
    a, b = map(stats, sys.argv[1:3])
    assert a.keys() == b.keys() and a
    with open(sys.argv[3], "w", encoding="utf-8", newline="") as fp:
        out = csv.writer(fp, lineterminator="\n")
        out.writerow(
            [
                "view",
                "events_before",
                "events_after",
                "repeat_pixels_before",
                "repeat_pixels_after",
                "mean_delta_before",
                "mean_delta_after",
            ]
        )
        for k in sorted(a):
            out.writerow([k, *(n for pair in zip(a[k], b[k]) for n in pair)])
    print(len(a), sum(row[0] for row in a.values()), sum(row[0] for row in b.values()))


if __name__ == "__main__":
    main()
