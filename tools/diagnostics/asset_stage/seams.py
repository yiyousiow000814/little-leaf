"""Compare local, same-camera windows. Never certify seams by aggregate pixel score."""
import argparse
import csv
import json
from pathlib import Path
import numpy as np
from PIL import Image


def load(path):
    data = json.loads((path / "result.json").read_text(encoding="utf-8"))
    if data["errors"] or data["info"][1] or len(data["trace"]) != 198:
        raise ValueError(f"Incomplete motion or missing resources in {path}")
    return data


def read_image(path, frame):
    with Image.open(path / (frame+".png")) as image:
        return np.asarray(image.convert("RGBA"), dtype=np.int16)


def regions(before, after):
    original, trial = load(before), load(after)
    for key in ("size", "display", "driver", "adapter", "camera_digest", "cameras", "trace"):
        if original[key] != trial[key]:
            raise ValueError("Unmatched " + key)
    for frame, zoom, _ in trial["cameras"]:
        frame = str(frame)
        ref, candidate = read_image(before, frame), read_image(after, frame)
        if ref.shape != candidate.shape:
            raise ValueError("Changed resolution")
        delta = candidate-ref
        height, width = delta.shape[:2]
        # The windows are deliberately allowed to overlap. Each is a visible
        # composite, including occluders. They must never be summed as unique pixels.
        for name, owner, cx, cy, unit, state in trial["landmarks"][frame]:
            scale = {"terrain": 6, "furniture": 18, "stove": 64, "wall": 12, "ring": 33, "collar": 14}.get(name, 5)
            radius = min(150, max(3, round(unit*scale)))
            x, y = int(cx), int(cy)
            x0, y0 = max(0, x-radius), max(0, y-radius)
            x1, y1 = min(width, x+radius+1), min(height, y+radius+1)
            crop = delta[y0:y1, x0:x1]
            if not crop.size:
                raise ValueError("Offscreen sample")
            rgb = crop[:, :, :3]
            yield dict(frame=frame, zoom=zoom, region=name, owner=owner,
                       state=json.dumps(state), x=x, y=y, left=x0, top=y0,
                       width=x1-x0, height=y1-y0, pixels=(x1-x0)*(y1-y0),
                       changed=int(np.any(crop != 0, axis=2).sum()),
                       dark=int(np.all(rgb < -16, axis=2).sum()),
                       bright=int(np.all(rgb > 16, axis=2).sum()),
                       alpha=int(np.count_nonzero(crop[:, :, 3])),
                       peak=int(np.abs(crop).max()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("original", "candidate", "output"):
        parser.add_argument(key, type=Path)
    args = parser.parse_args()
    rows = list(regions(args.original, args.candidate))
    if not rows:
        parser.error("No landmarks")
    with args.output.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
