"""Matched RGBA diagnostics, never a perceptual acceptance threshold.

Use two result directories (Z and V variants). Web captures may be inline.
The optional signed tails identify candidates for edge inspection. Interiors,
missing art and occlusions also contribute, so never call these halo counts.
"""
import argparse
import base64
import io
import json
from pathlib import Path

import numpy as np
from PIL import Image


def receipt(path):
    data = json.loads((path / "result.json").read_text(encoding="utf-8"))
    if data["errors"] or data["info"][1] or (data["info"][3] and not data.get("trace")):
        raise ValueError(f"invalid sample {path}")
    return data


def rgba(path, data, tick):
    inline = data.get("captures", {}).get(str(tick))
    source = io.BytesIO(base64.b64decode(inline, validate=True)) if inline else path / f"{tick}.png"
    with Image.open(source) as image:
        return np.asarray(image.convert("RGBA"), dtype=np.int16)


def compare(reference, candidate):
    left, right = map(receipt, (reference, candidate))
    for key in ("size", "display", "adapter", "renderer", "driver", "cameras"):
        if left[key] != right[key]:
            raise ValueError(f"incompatible {key}")
    if "browser" in right and (len(right.get("trace", [])) != 198 or right["trace"] != left.get("trace")):
        raise ValueError("same-browser poses differ or are missing")
    if right["info"][3]:
        print("Desktop pose reference mismatches retained", right["info"][3])
    for state in ("before", "after"):
        for key in ("clock", "staff", "guests", "phases", "pairs", "open", "served", "pan", "tile", "save_calls"):
            if left[state][key] != right[state][key]:
                raise ValueError(f"incompatible {state}.{key}")
    if [row[0] for row in left["cameras"]] != [48, 122, 197]:
        raise ValueError("missing frame")
    rows = []
    for tick, zoom, _ in left["cameras"]:
        a, b = rgba(reference, left, tick), rgba(candidate, right, tick)
        if a.shape != b.shape or a.shape != (880, 1360, 4):
            raise ValueError("unmatched viewport")
        change = b - a
        largest = np.abs(change).max(axis=2)
        rgb = change[:, :, :3]
        rows.append(dict(tick=tick, zoom=zoom, changed=int(np.count_nonzero(largest)),
                         percent=round(float(np.mean(largest > 0))*100, 5),
                         darker16=int(np.count_nonzero(rgb.max(axis=2) < -16)),
                         brighter16=int(np.count_nonzero(rgb.min(axis=2) > 16)),
                         mean_max=float(largest.mean()), exact=bool(not largest.any())))
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", type=Path)
    parser.add_argument("candidate", type=Path)
    args = parser.parse_args()
    result = compare(args.reference, args.candidate)
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if all(row["exact"] for row in result) else 1)
