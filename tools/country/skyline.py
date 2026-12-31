"""Rebuild distance-only facades after running skyline_dump.gd with SKYLINE_RAW set."""
import json
import os
from pathlib import Path
import struct
import zlib

import numpy as np

ROOT = Path("game/terrain/places")


def block(data):
    packed = zlib.compress(data, 5)
    return struct.pack("<II", len(data), len(packed)) + packed


def read_cell(fp):
    live = False
    parts = []
    while True:
        mat, count = struct.unpack("<II", fp.read(8))
        if mat == 0xffffffff:
            live = True
            continue
        if count == 0:
            break
        if live or count % 3:
            live = True
            fp.seek(28*count, 1)
            continue
        v = np.frombuffer(fp.read(12*count), "<f4").reshape(-1, 3, 3)
        c = np.frombuffer(fp.read(16*count), "<f4").reshape(-1, 3, 4)
        assert np.isfinite(v).all() and np.isfinite(c).all()
        parts.append((v, c, mat))
    return [] if live else parts


def bake(parts, city):
    # Keep actual planar faces, including pitched roofs, gables, window
    # apertures and door leaves. Drop hardware smaller than a distant pixel.
    xyz, paint = [], []
    for v, c, mat in parts:
        cross = np.cross(v[:, 1]-v[:, 0], v[:, 2]-v[:, 0])
        large = np.einsum("ij,ij->i", cross, cross) > (.32 if city else .12)**2
        if not large.any():
            continue
        xyz.append(v[large])
        color = c[large, :, :3]
        if mat in (1, 7):
            # Distant panes cannot sort against individual interiors.
            color = color * .55 + [.075, .12, .16]
        paint.append(color)
    if not xyz:
        return None, 0
    vertices = np.concatenate(xyz).reshape(-1, 3)
    colors = np.concatenate(paint).reshape(-1, 3)
    # Preserve world space precision, pack sRGB in a normalized byte attribute.
    rgba = np.full((len(vertices), 4), 255, dtype=np.uint8)
    rgba[:, :3] = np.rint(colors.clip(0, 1)*255)
    return block(vertices.tobytes()) + block(rgba.tobytes()), len(vertices)//3


def main():
    raw = Path(os.environ["SKYLINE_RAW"])
    dest = ROOT / "skyline"
    dest.mkdir(exist_ok=True)
    _, regions = json.loads(zlib.decompress((ROOT / "index.bin").read_bytes()[8:]))
    for name, area in regions.items():
        if name in {"dongcha", "dukou", "huwei", "luoyu", "nanmai", "qiaotou", "wheat", "shell"}:
            continue
        offsets, data, triangles = {}, bytearray(), 0
        with (raw / (name+".raw")).open("rb") as fp:
            for cell in area[4]:
                if cell[6] or not cell[8]:
                    continue
                at, = struct.unpack("<I", fp.read(4))
                assert cell[7] == at
                parts = read_cell(fp)
                buf, count = bake(parts, name == "star")
                offsets[at] = -1 if buf is None else len(data)
                if buf:
                    data.extend(buf)
                    triangles += count
            assert not fp.read(1)
        header = json.dumps(offsets, separators=(",", ":")).encode()
        (dest/(name+".bin")).write_bytes(block(header)+data)
        print(name, len(offsets), list(offsets.values()).count(-1), triangles, len(data), flush=True)


if __name__ == "__main__":
    main()
