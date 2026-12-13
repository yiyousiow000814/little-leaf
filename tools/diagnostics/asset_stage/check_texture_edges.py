"""52-actor flat-wall coverage test. This is not a visual approval."""
import argparse
from pathlib import Path

import numpy as np
from PIL import Image

from paired import signature
from verify_frames import read


def interiors(original, trial):
    if original.shape != trial.shape or original.shape != (880, 1360, 3):
        raise ValueError("Wrong capture shape")
    delta = np.abs(trial.astype(int)-original).max(axis=2)
    counts = []
    for rgb in ((207, 219, 194), (224, 231, 208)):
        same = (original == rgb).all(axis=2)
        mask = same.copy()
        for x in (-3, 3):
            for y in (-3, 3):
                mask &= np.roll(same, (y, x), axis=(0, 1))
        mask[:3] = mask[-3:] = False
        mask[:, :3] = mask[:, -3:] = False
        if mask.sum() < 10000:
            raise ValueError("Missing solid wall witnesses")
        counts.append(int((delta[mask] > 1).sum()))
    return counts


def check(original, trial):
    base, candidate = read(original), read(trial)
    if (base["supervision"]["scenario"] != "watch_WM"
            or candidate["supervision"]["scenario"] not in
            {"watch_sheets_native_planes_WM", "watch_apron_sharp_WEk", "watch_pan_apron_sharp_JEi"}
            or base["supervision"]["source"] != candidate["supervision"]["source"]
            or signature(base) != signature(candidate)):
        raise ValueError("Unmatched wall replay")
    images = []
    for folder in (original, trial):
        with Image.open(folder / "122.png") as image:
            images.append(np.asarray(image.convert("RGB")))
    failures = interiors(*images)
    if any(failures):
        raise ValueError(f"Flat wall coverage gaps {failures}")
    # One missing column in either wall must fail the detector.
    mutation = images[0].copy()
    mutation[:, 384] = mutation[:, 1036] = 0
    if not all(interiors(images[0], mutation)):
        raise ValueError("Missed injected seam")
    print("Flat wall interiors pass and both injected seams detected")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original", type=Path)
    parser.add_argument("trial", type=Path)
    args = parser.parse_args()
    check(args.original, args.trial)
