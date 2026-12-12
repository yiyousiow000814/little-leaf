"""Compile only disjoint exterior rectangles. Never cut a filtered footprint."""
import argparse
import hashlib
import json
from pathlib import Path
from PIL import Image


def rectangles(mask, gutter=2):
    if mask.mode != "L" or gutter < 2:
        raise ValueError("Expected A8 and a two-texel filter apron")
    width, height = mask.size
    result = []

    def visit(bounds):
        image = mask.crop(bounds)
        if not image.getbbox():
            return
        x, y, right, bottom = bounds
        left, top, end, base = image.getbbox()
        x0 = x + max(0, left - gutter)
        y0 = y + max(0, top - gutter)
        x1 = min(right, x + end + gutter)
        y1 = min(bottom, y + base + gutter)
        image = mask.crop((x0, y0, x1, y1))
        for axis in (0, 1):
            start = None
            for i, used in enumerate(image.getprojection()[axis]):
                if not used:
                    if start is None:
                        start = i
                else:
                    if start is not None and start >= gutter and i-start >= 8:
                        middle = (start+i)//2
                        if axis == 0:
                            visit((x0, y0, x0+middle, y1))
                            visit((x0+middle, y0, x1, y1))
                        else:
                            visit((x0, y0, x1, y0+middle))
                            visit((x0, y0+middle, x1, y1))
                        return
                    start = None
        result.append([x0, y0, x1-x0, y1-y0])

    visit((0, 0, width, height))
    if not 0 < len(result) <= 64:
        raise ValueError("Unbounded or empty exterior")
    proof = Image.new("L", mask.size)
    for x, y, w, h in result:
        proof.paste(mask.crop((x, y, x+w, y+h)), (x, y))
    if mask.tobytes() != proof.tobytes():
        raise ValueError("Lost exterior coverage")
    return result


def compile_layout(directory):
    meta = json.loads((directory / "calibration.json").read_bytes())
    layer, = [row for row in meta["layers"] if row["tie"] == "exterior"]
    start, width, height = layer["mask"]
    a8 = (directory / "coverage.a8").read_bytes()[start:start+width*height]
    mask = Image.frombytes("L", (width, height), a8)
    parts = rectangles(mask)
    return {"sha256": hashlib.sha256((directory / "arch.bin").read_bytes()).hexdigest(),
            "width": width, "height": height, "transparent": a8.count(0),
            "area": sum(w*h for _, _, w, h in parts), "parts": parts}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bake", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.write_text(json.dumps(compile_layout(args.bake)), encoding="utf-8")
