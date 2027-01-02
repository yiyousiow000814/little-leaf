"""Keep one measured point per 6 m square of an authored local water mesh.

Central streams use the game's live hydrographic image instead. This sparse
table avoids reading triangle buffers from the GPU when the camera moves.
"""

import json
import struct
from collections import defaultdict

import numpy as np
from places import ROOT, compress, read
from scipy.ndimage import map_coordinates


def points(path, mask):
    meta = json.loads(path.read_bytes())
    village = path.stem == "village"
    source = path.with_suffix(".bin") if village else path.with_name("earth00.bin")
    groups = meta["village"] if village else meta["streams"][0]
    with source.open("rb") as fp:
        if village:
            for _ in range(5):
                read(fp, False)
        for name, _ in groups:
            water = name == "Water"
            data = read(fp, water)
            for _ in range(2 if village else 3):
                read(fp, False)
            if not water:
                continue
            v = data.reshape(-1, 3, 3)
            centres = v.mean(1)
            # Retain real samples of the original surfaces, never a
            # bounding-box centre that might lie on a road or river bank.
            grid = centres[:, [2, 0]].T / 6 - 0.5
            outside = map_coordinates(mask, grid, order=1, mode="nearest") < 110
            yield centres[outside]


def bake():
    output = ROOT / "terrain/reflection/ponds.bin"
    with (ROOT / "terrain/atlas/full.bin").open("rb") as f:
        for _ in range(3):
            read(f, False)
        mask = read(f).view("u1").reshape(2934, 4668)
    groups = sorted((ROOT / "wheat").rglob("village.json")) + sorted(
        (ROOT / "town").glob("*/earth.json")
    )
    positions = np.concatenate(
        [block for path in groups for block in points(path, mask)]
    )
    _, take = np.unique(np.floor(positions[:, [0, 2]] / 6), axis=0, return_index=True)
    blocks = defaultdict(list)
    for point in positions[take]:
        x, z = np.floor(point[[0, 2]] / 96).astype(int)
        blocks[x, z].append(point)
    raw = bytearray()
    for (x, z), group in blocks.items():
        raw.extend(struct.pack("<HHH", x, z, len(group)))
        raw.extend(np.array(group, dtype="<f4").tobytes())
    output.write_bytes(compress(raw))
    print(
        "local water samples",
        len(take),
        "pages",
        len(blocks),
        "bytes",
        output.stat().st_size,
    )


if __name__ == "__main__":
    bake()
