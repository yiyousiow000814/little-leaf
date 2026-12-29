"""Bake absolute heights of the river gate approaches from #740 f6179e47.
Run after streets/fixtures are baked. Leave the source vertex buffers intact.
"""

import hashlib
import struct
import json
import numpy as np
import places


# Old geometry is required only to *generate* the overlay. Repeated reads
# always replace complete triangles, never add relative offsets. A new
# source bake needs a fresh inspection before any correction can be reused.
SOURCES = {
    2370501: "3b229b012ae1a57c",
    2405581: "0861026bc44f5439",
    5045486: "ae0c8c807cb17de8",
    6103678: "97774224f95f7121",
    1030231: "2c79ae07e3de027c",
    3139871: "c45f058a257368f5",
    3233489: "cdd95a5f00439b07",
}


def project(x, z):
    # Work in the east path's local coordinates.
    return (
        (x - 25494.1) * 0.975 + (z - 11610.7) * 0.2225,
        (z - 11610.7) * 0.975 - (x - 25494.1) * 0.2225,
    )


def grade(mat, x, y, z):
    # The bridge approach is level at 16.70. Reconcile this with the path's
    # 16.60 over its first 4m, keeping the 16.65 and 16.70 controls intact.
    u, v = project(x, z)
    if mat == "traffic":
        s = (z - 11611.1) * 0.9794 - (x - 25494) * 0.2023
        # Measured frame elevations from the underside of the deck + 47mm.
        rise = np.interp(
            s, [-5.82, -4.36, -2.91, -1.453, 0], [0, 0.002, 0.0935, 0.3979, 0.59]
        )
        return y + rise * np.clip((y - 13.4) / 1.0, 0, 1)
    if mat in ("Pebble", "Paving"):
        target = np.interp(u, [1.65, 4.5, 9.44, 18.87], [16.70, 16.624, 16.65, 16.70])
        target += np.maximum(v - 2, 0) * 0.008 * np.clip(u / 4, 0, 1)
        w = np.clip((8 - v) / 2, 0, 1) * np.clip((20.7 - u) / 2, 0, 1)
        # Hold the last few cm of the tiling below the wooden deck.
        s = (z - 11611.1) * 0.9794 - (x - 25494) * 0.2023
        target -= np.clip(-s / 2, 0, 1) * 0.015
        return y + w * np.maximum(0, target - y)
    # Move the rail assembly with its foundations, keyed by post positions.
    # Keep buried parts down at the stream bed.
    rise = np.interp(
        x,
        [
            25501.7,
            25502.37,
            25503.675,
            25505,
            25506.3,
            25507.6,
            25508.9,
            25510.2,
            25511.5,
            25512.82,
            25514.1,
        ],
        [0.59, 0.54, 0.45, 0.38, 0.31, 0.24, 0.18, 0.12, 0.06, 0, 0],
    )
    return y + rise * np.clip((y - 14.3) / 1.3, 0, 1) * np.clip((0.15 - v) / 0.8, 0, 1)


def bake():
    root = places.ROOT / "town/crane"
    idx = {}
    verified = set()
    data = bytearray()
    for layer, path, names, head in places.sources(root / "earth.json", {}):
        if layer not in ("streets", "earth", "fixtures", "town_traffic"):
            continue
        with path.open("rb") as f:
            assert not head
            for mat, owner in names:
                offset = f.tell()
                take = (layer, mat) in {
                    ("streets", "Paving"),
                    ("streets", "Pebble"),
                    ("earth", "Timber"),
                    ("earth", "Stone"),
                    ("fixtures", "Timber"),
                    ("fixtures", "Stone"),
                    ("town_traffic", "traffic"),
                } and not owner
                raw = places.read(f, take)
                for _ in range(3):
                    places.read(f, False)
                if not take:
                    continue
                verts = raw.reshape(-1, 3)
                x, y, z = verts.T
                mask = (x > 25487) & (x < 25516) & (z > 11603) & (z < 11621)
                if mat == "traffic":
                    mask &= (x < 25499) & (z < 11613)
                elif mat not in ("Pebble", "Paving"):
                    mask &= x > 25501.6
                if not mask.any():
                    continue
                if hashlib.sha256(raw).hexdigest()[:16] != SOURCES.get(offset):
                    raise ValueError("Re-check gate height before applying f6179e47")
                verified.add(offset)
                local = verts[mask].astype(float)
                h = grade(mat, *local.T)
                assert np.max(abs(h - local[:, 1])) < 1.1
                new = verts.copy()
                new[mask, 1] = h
                ix = np.flatnonzero((new[:, 1] != y).reshape(-1, 3).any(axis=1)).astype(
                    "<i4"
                )
                if len(ix):
                    idx.setdefault(path.relative_to(places.ROOT).as_posix(), {})[
                        offset
                    ] = [len(data), len(ix), verts.nbytes]
                    data.extend(ix.tobytes())
                    data.extend(new.reshape(-1, 3, 3)[ix].tobytes())
                    print(path.name, mat, len(ix), np.max(h - local[:, 1]))
    if verified != SOURCES.keys():
        raise ValueError("Gate source records no longer match")
    header = json.dumps(idx, separators=(",", ":")).encode()
    (places.OUT / "crane_fix.bin").write_bytes(
        struct.pack("<I", len(header)) + header + data
    )


if __name__ == "__main__":
    bake()
