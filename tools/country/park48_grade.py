"""Bake the small drop on the oasis side of the H4 town boundary.

Run from repo root. Absolute local offsets, never compound earlier grades.
"""
from pathlib import Path
import struct
import math
import zlib

import numpy as np


def ground(arr, x, z):
    i, a = divmod(x - 3, 6)
    j, b = divmod(z - 3, 6)
    weights = np.outer([6 - b, b], [6 - a, a]) / 36
    return float((weights * arr[j : j + 2, i : i + 2]).sum())


def build():
    root = Path("game/terrain")
    with (root / "atlas/full.bin").open("rb") as f:
        n, m = struct.unpack("<II", f.read(8))
        dem = np.frombuffer(zlib.decompress(f.read(m)), "<f4").reshape(2934, 4668)
        assert n == dem.nbytes
    c, s = math.cos(2.66), math.sin(2.66)
    pts = []
    for z in range(7255, 7268):
        for x in range(14287, 14299):
            u = (x - 14292.94) * c + (z - 7261.1) * s
            v = (z - 7261.1) * c - (x - 14292.94) * s
            if not (-3.05 <= u <= 2.62 and -3.15 <= v <= 1.93):
                continue
            # Stay below the swept paving. End before the public sidewalk.
            alt = 88.75 - 0.040 * u - 0.008 * v - 0.08 * max(u - 1.7, 0)
            i, tx = divmod(x - 3, 768)
            j, tz = divmod(z - 3, 768)
            assert (i, j) == (18, 9) and tx and tz
            pts.append((tz * 769 + tx, alt - ground(dem, x, z)))
    with (root / "places/park48_grade.bin").open("wb") as f:
        f.write(struct.pack("<16sI", b"18_9.bin", len(pts)))
        for ix, h in pts:
            f.write(struct.pack("<If", ix, h))
    print("H4", len(pts))


if __name__ == "__main__":
    build()
