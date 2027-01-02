"""Check the actual near/far pole-foot vertices against the streamed sidewalk."""

import csv
import json
import struct
import sys
import zlib
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path("tools/country").resolve()))
import signal_moves as sm
import signal8_moves as extra

game = Path("game")


def models():
    model = (game / "terrain/signals/models.bin").read_bytes()
    m = struct.unpack_from("<I", model)[0]
    idx = json.loads(model[4 : 4 + m])
    for label, (at, num, size, parts) in idx.items():
        data = zlib.decompress(model[4 + m + at : 4 + m + at + num])
        assert len(data) == size
        p = 0
        vertices = []
        for name, n, tri in parts:
            v = np.frombuffer(data, "<f4", n * 3, p).reshape(-1, 3)
            p += n * 40 + 12 * tri
            vertices.append(v)
        yield label, np.concatenate(vertices)


models_by_key = dict(models())
sites = json.loads((sm.pl / "signal_moves.json").read_bytes())["sites"][61:]
rows = sm.read(Path(sys.argv[1]))
corners = {}
heights = {}
for i, (x, y, z, a, style) in enumerate(sites, 62):
    for lod in ("near", "far"):
        v = models_by_key[style + "/" + lod]
        foot = np.unique(v[v[:, 1] < v[:, 1].min() + 0.0001], axis=0)
        assert len(foot) >= 3
        for j, (u, h, w) in enumerate(foot):
            corners[i, lod, j] = (
                x + u * np.cos(a) + w * np.sin(a),
                z + w * np.cos(a) - u * np.sin(a),
            )
            heights[i, lod, j] = y + float(h)

hits = sm.heights(rows, corners, extra.surfaces(Path(sys.argv[1]),rows))
stats = []
for i, (x, y, z, a, style) in enumerate(sites, 62):
    vals = []
    for lod in ("near", "far"):
        levels = []
        depths = []
        for k in corners:
            if k[:2] != (i, lod):
                continue
            sidewalk = [h for h, kind in hits[k] if kind == "Sidewalk"]
            assert sidewalk, (k, hits[k])
            levels.append(max(sidewalk) - y)
            depths.append(max(sidewalk) - heights[k])
        vals.extend(
            [
                len(levels),
                round(min(levels), 5),
                round(max(levels), 5),
                round(min(depths), 5),
            ]
        )
    stats.append([i, style, *vals])
print(
    "sites",
    len(stats),
    "samples",
    len(corners),
    "min embed metres",
    min(min(r[5], r[9]) for r in stats),
)
assert all(min(r[5], r[9]) > 0 for r in stats), [
    r for r in stats if min(r[5], r[9]) <= 0
]
with Path(__file__).with_name("feet.csv").open("w", encoding="utf8", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(
        [
            "id",
            "style",
            *[
                f"{lod}_{k}"
                for lod in ("near", "far")
                for k in ("vertices", "low", "high", "embed")
            ],
        ]
    )
    w.writerows(stats)
