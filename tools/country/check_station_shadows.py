"""Compare station_shadows.gd captures on an equally sampled facade plane."""
import argparse
import csv
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates


def aligned(folder, key):
    # Equally sample the door plane at 25 mm. Projecting onto this plane
    # compensates for dolly motion but does not remove parallax from props.
    yy, xx = np.mgrid[-3.6:1.5:.025, -3.0:3.0:.025]
    seq = []
    for i in range(55):
        with Image.open(folder / f"{key}-{i:02d}.png") as image:
            frame = np.asarray(image.convert("L"), dtype=np.float32)
        height, width = frame.shape
        pixels = height / (2. * np.tan(np.radians(36.)) * (10. - .06 * i))
        if (height, width) != (432, 768):
            raise ValueError("Use --resolution 768x432 for both runs")
        q = [height * .5 - .5 + yy * pixels, width * .5 - .5 + xx * pixels]
        seq.append(map_coordinates(frame, q, order=1))
    return np.stack(seq)


def measure(seq):
    delta = np.diff(seq, axis=0)
    diff = np.abs(delta)
    bounce = (diff[:-1] > 12.) & (delta[1:] * np.sign(delta[:-1]) < -12.)
    jumps = (diff > 12.).sum(axis=(1, 2))
    return jumps, int(bounce.sum()), int((bounce.sum(axis=0) >= 2).sum())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("before", "after", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    with args.output.open("w", newline="", encoding="utf8") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(("shop", "from_frame", "to_frame", "from_m", "to_m",
                         "jumps_before", "jumps_after"))
        for key in ("17655", "17452", "17652", "17449"):
            old = measure(aligned(args.before, key))
            new = measure(aligned(args.after, key))
            for i, (a, b) in enumerate(zip(old[0], new[0])):
                writer.writerow((key, i, i + 1, round(10. - .06 * i, 2),
                                 round(10. - .06 * (i + 1), 2), a, b))
            # At 152 m reach, 0.047 m near and a 0.055 split, the plane
            # crosses the first cascade between 8.44 m and 8.38 m.
            print(key, "split / full walk / reversals / repeat locations")
            for label, values in (("before", old), ("after", new)):
                print(label, values[0][26], values[0].sum(), *values[1:])


if __name__ == "__main__":
    main()
