"""Compare two wall_motion.gd runs. Count luma reversals, not unique defects."""
import argparse
import csv
from pathlib import Path

import numpy as np
from PIL import Image


def scan(path):
    cases = {}
    for frame in sorted(path.glob("*-0.png")):
        key = frame.stem[:-2]
        frames = []
        for index in range(6):
            with Image.open(path / f"{key}-{index}.png") as image:
                frames.append(np.asarray(image.convert("L"), dtype=np.int16))
        delta = np.diff(np.stack(frames), axis=0)
        hits = (delta[:-1] * np.sign(delta[1:]) < -12) & (abs(delta[1:]) > 12)
        cases[key] = (int(hits.sum()), int((hits.sum(axis=0) >= 2).sum()), delta.shape)
    return cases


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("before", "after", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    old, new = scan(args.before), scan(args.after)
    if not old or old.keys() != new.keys() or any(old[k][2] != new[k][2] for k in old):
        raise ValueError("Missing or mismatched captures")
    with args.output.open("w", newline="", encoding="utf-8") as fp:
        table = csv.writer(fp, lineterminator="\n")
        table.writerow(("case", "before", "after", "before_repeated_pixels", "after_repeated_pixels"))
        for k in old:
            table.writerow((k, old[k][0], new[k][0], old[k][1], new[k][1]))
    print(len(old), "views", *(sum(r[0] for r in s.values()) for s in (old, new)))


if __name__ == "__main__":
    main()
