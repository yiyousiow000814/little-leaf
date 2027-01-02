"""Flag broad flashes and obstructions during the two outdoor tracking shots.

This screen-space check deliberately includes moving occluders. It cannot
disprove fine texture shimmer. Use check_wall_motion.py for individual pixels.
"""
import argparse
import csv
from pathlib import Path

import numpy as np
from PIL import Image


def inspect(folder):
    first = 0
    for label in ("North", "South"):
        markers = [int(p.stem[len(label):]) for p in folder.glob(label + "*.jpg")
                   if p.stem[len(label):].isdigit()]
        if not markers:
            raise ValueError(f"Missing {label} walk. Use --walk-all without --stills.")
        last = first + max(markers)
        prior = delta = None
        for index in range(first, last + 1):
            with Image.open(folder / f"{index:04d}.jpg") as frame:
                frame.draft("L", (320, 180))
                luma = np.asarray(frame.convert("L").resize((320, 180)), dtype=np.int16)
            if prior is not None:
                step = luma - prior
                if delta is not None:
                    flips = ((step > 24) & (delta < -24)) | ((step < -24) & (delta > 24))
                    yield label, index - 1, int(flips.sum()), round(abs(float((step - delta).mean())) * .5, 3)
                delta = step
            prior = luma
        first = last + 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("report", type=Path)
    args = parser.parse_args()
    rows = list(inspect(args.folder))
    if not rows:
        raise ValueError("No three-frame sequences")
    # These are review triggers, not a visual acceptance threshold.
    warnings = [row for row in rows if row[2] >= 320 * 180 * .05 or row[3] >= 10]
    with args.report.open("w", newline="", encoding="utf8") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(["shot", "frame", "reversed_samples", "mean_luma_departure"])
        writer.writerows(rows)
    print(len(rows), "triplets,", len(warnings), "for review")
    for i in (2, 3):
        print(max(rows, key=lambda r: r[i]))
    return int(bool(warnings))


if __name__ == "__main__":
    raise SystemExit(main())
