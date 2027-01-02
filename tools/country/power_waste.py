"""Rebuild 1 m terrain edits from #740's absolute finished waste-yard survey."""
import json
from pathlib import Path
import struct
import zlib

import numpy as np

ROOT = Path(__file__).resolve().parents[2] / "game" / "terrain"
SITE = ROOT / "power" / "waste"


def chunk(f):
    raw, size = struct.unpack("<II", f.read(8))
    data = zlib.decompress(f.read(size))
    assert len(data) == raw
    return data


def prepare():
    with (ROOT / "atlas" / "full.bin").open("rb") as source:
        dem = np.frombuffer(chunk(source), "<f4").reshape(2934, 4668)
    g = json.loads((SITE / "ground.json").read_text())
    final = np.fromfile(SITE / "height.f32", "<f4").reshape(g["h"], g["w"])
    row, col = np.where(np.isfinite(final))
    x, z = col + g["x0"], row + g["y0"]
    i, j = (x - 3) // 6, (z - 3) // 6
    a, b = (x - 3) % 6 / 6, (z - 3) % 6 / 6
    base = (dem[j, i] * (1-a) + dem[j, i+1] * a) * (1-b)
    base += (dem[j+1, i] * (1-a) + dem[j+1, i+1] * a) * b
    delta = final[row, col] - base
    # Duplicate the shared page edges, not the entire rectangle or NaN samples.
    seen = np.zeros(len(x), bool)
    for tx in (17, 18):
        col = x - 3 - tx*768
        row = z - 3 - 8*768
        selected = (col >= 0) & (row >= 0) & (row <= 768) & (col <= 768)
        seen |= selected
        out = np.empty(selected.sum(), dtype=[("sample", "<u4"), ("lift", "<f4")])
        out["sample"] = (row * 769 + col)[selected]
        out["lift"] = delta[selected]
        out.tofile(SITE / f"grade{tx}.bin")
        print(f"{tx}_8.bin: {len(out)} samples")
    assert seen.all()
    print(f"{seen.sum()} unique finished elevations")


if __name__ == "__main__":
    prepare()
