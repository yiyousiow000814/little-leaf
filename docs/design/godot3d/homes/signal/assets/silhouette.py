"""Measure how much of the GLB outline survives in the runtime LOD.
Project at a deliberately high resolution (100 samples per metre), with
no lighting or halo. These masks do not stand in for live screenshots.
"""

import csv
import json
import struct
import zlib
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw


def geometry(record, payload):
    offset, length, size, labels = record
    blob = zlib.decompress(payload[offset : offset + length])
    assert len(blob) == size
    i = 0
    result = []
    for name, n, faces in labels:
        coords = np.frombuffer(blob, dtype="<f4", offset=i, count=n * 3).reshape(n, 3)
        i += 40 * n
        indices = np.frombuffer(blob, dtype="<i4", offset=i, count=faces * 3).reshape(
            faces, 3
        )
        i += faces * 12
        assert np.all(indices >= 0) and np.all(indices < n), name
        result.append(coords[indices])
    assert i == size
    return np.concatenate(result)


def mask(p, size):
    image = Image.new("1", tuple(np.ceil(size).astype(int) + 5))
    draw = ImageDraw.Draw(image)
    for tri in np.rint(p).astype(int):
        draw.polygon(tri.ravel().tolist(), fill=1)
    return np.asarray(image)


def intersection(a, b):
    for angle in (0, np.pi / 4, np.pi / 2):
        mat = np.array([[np.cos(angle), 0.0, np.sin(angle)], [0.0, 1.0, 0.0]]).T * 100
        x = a @ mat
        y = b @ mat
        origin = x.min((0, 1)) - 2
        size = x.max((0, 1)) - origin
        src = mask(x - origin, size)
        dst = mask(y - origin, size)
        yield round(float((src & dst).sum() / (src | dst).sum()), 4)


def main():
    raw = Path("game/terrain/signals/models.bin").read_bytes()
    end = 4 + struct.unpack_from("<I", raw)[0]
    index = json.loads(raw[4:end])
    assert len(index) == 22
    lines = []
    for entry in index:
        if not entry.endswith("/near"):
            continue
        name = entry[:-5]
        near = geometry(index[entry], raw[end:])
        far = geometry(index[name + "/far"], raw[end:])
        overlap = list(intersection(near, far))
        assert len(far) <= 1996 and min(overlap) > 0.90
        lines.append([name, len(near), len(far), *overlap])
    with (
        Path(__file__)
        .with_name("silhouette.csv")
        .open("w", encoding="utf8", newline="") as f
    ):
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["style", "near", "far", "front", "diagonal", "side"])
        w.writerows(lines)


if __name__ == "__main__":
    main()
