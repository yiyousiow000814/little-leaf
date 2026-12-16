"""Diagnose the 104-actor wall fixture. Never grants visual acceptance."""
import argparse
import json
from pathlib import Path

import numpy as np

from seams import read_image


def compare(original, sprites, patched):
    paths = original, sprites, patched
    rows = [json.loads((path / "result.json").read_bytes()) for path in paths]
    for row, scenario in zip(rows, ("W104Z", "W104Vk", "apron_W104Vk"), strict=True):
        if row["supervision"]["scenario"] != scenario or row["errors"] or row["info"][1]:
            raise ValueError("Missing resources or wrong wall scenario")
        for key in ("engine", "adapter", "driver", "renderer", "size", "camera_digest", "cameras"):
            if row[key] != rows[0][key]:
                raise ValueError("Different " + key)
        if row["supervision"]["source"] != rows[0]["supervision"]["source"]:
            raise ValueError("Different sources")
        for event in ("before", "after"):
            if (row[event]["guests"], row[event]["staff"]) != (30, 74):
                raise ValueError("Not the 104 workload")
    base, trial = rows[1:]
    if base["supervision"]["assets"] != trial["supervision"]["assets"]:
        raise ValueError("Different wall bundles")
    if base["info"] != trial["info"] or min(base["info"][2], trial["info"][2]) <= 0:
        raise ValueError("Different pose inputs")
    palette = read_image(original, "122")
    # Interior coordinates of the two flat materials in the reference only.
    colors = [palette[y, x, :3] for y, x in ((117, 595), (109, 701))]
    if np.array_equal(*colors):
        raise ValueError("Lost a reference material")
    output = {"pose_disagreements": base["info"][3],
              "same_center_probes": base["pick_samples"] == trial["pick_samples"]}
    for tick in ("48", "122", "197"):
        image, old, new = [read_image(path, tick)[:, :, :3] for path in paths]
        errors = [np.abs(frame - image).max(axis=2) for frame in (old, new)]
        record = {"better": int((errors[1] < errors[0]).sum()),
                  "worse": int((errors[1] > errors[0]).sum()), "interiors": []}
        for ink in colors:
            same = (image == ink).all(axis=2)
            mask = same.copy()
            mask[:3] = mask[-3:] = False
            mask[:, :3] = mask[:, -3:] = False
            for dx in (-3, 3):
                for dy in (-3, 3):
                    mask &= np.roll(same, (dy, dx), (0, 1))
            if mask.sum() < 40:
                raise ValueError("Insufficient interior samples")
            record["interiors"].append(dict(rgb=ink.tolist(), samples=int(mask.sum()),
                                            different=[int(np.count_nonzero(x[mask])) for x in errors],
                                            peak=[int(x[mask].max()) for x in errors]))
        output[tick] = record
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ("original", "sprites", "patched"):
        parser.add_argument(field, type=Path)
    print(json.dumps(compare(**vars(parser.parse_args())), indent=2))
