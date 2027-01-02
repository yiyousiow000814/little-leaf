"""Reproject Maiqiu's surveyed wheat into streamed terrain. Run from any cwd."""
import json
import re
import struct
import zlib
from pathlib import Path

import numpy as np

GAME = Path(__file__).resolve().parents[2] / "game"
LAND = GAME / "terrain"
FIELD = LAND / "meadows"


def block(f):
    raw, packed = struct.unpack("<II", f.read(8))
    data = zlib.decompress(f.read(packed))
    assert len(data) == raw
    return data


def parcels(xz, size):
    cells = (xz // size).astype(int)
    for key in np.unique(cells, axis=0):
        yield tuple(key), np.flatnonzero((cells == key).all(axis=1))


def interpolate(image, xz):
    u, v = xz.T
    x, y = u.astype(int), v.astype(int)
    a, b = u - x, v - y
    return ((1-b)*((1-a)*image[y,x]+a*image[y,x+1])
            + b*((1-a)*image[y+1,x]+a*image[y+1,x+1]))


def grades(skip=()):
    # The load order in world.gd determines which pad wins.
    source = (LAND / "world.gd").read_text(encoding="utf8").split("func load_foundations():")[1]
    order = json.loads(re.search(r"for path in (\[.*?\]):", source).group(1))
    for name in order:
        if name in skip:
            continue
        path = LAND / (name + ".bin")
        if not path.exists():
            continue
        with path.open("rb") as f:
            while label := f.read(16):
                count, = struct.unpack("<I", f.read(4))
                yield label.rstrip(b"\0").decode(), f.read(count*8)


def fit(points):
    xz = points[:, [0,2]].astype(float) - 3
    with (LAND/"atlas/full.bin").open("rb") as f:
        dem = np.frombuffer(block(f), "<f4").reshape(2934,4668)
    ground = interpolate(dem, xz/6)
    tiles = {}
    for (x,y), ids in parcels(xz, 768):
        name = f"{x}_{y}.bin"
        src = LAND/"atlas"/name
        if src.exists():
            with src.open("rb") as f:
                lift = np.frombuffer(block(f), "<f4").copy()
                tiles[name] = (ids, lift)
    for name, data in grades():
        if name in tiles:
            for i, level in struct.iter_unpack("<If", data):
                tiles[name][1][i] = level
    for ids, lift in tiles.values():
        ground[ids] += interpolate(lift.reshape(769,769), xz[ids] % 768)
    assert np.isfinite(ground).all()
    print("height corrections >5cm", (abs(points[:,1]-ground)>.05).sum())
    points[:,1] = ground


def unoccupied(points):
    # Do not double up on crops that are already emitted by plots.gdshader.
    info = json.loads((FIELD/"index.json").read_bytes())
    crops = [i+1 for i,p in enumerate(info["palette"]) if p[1] in (1,3,4,5,6)]
    xz = points[:,[0,2]]
    keep = np.ones(len(points), dtype=bool)
    for (x,y), ids in parcels(xz, 96):
        page = info["pages"].get(f"{x},{y}")
        if page is None or not page[4]:
            continue
        with (FIELD/f"land{page[0]}.bin").open("rb") as f:
            f.seek(page[1])
            data = zlib.decompress(f.read(page[2]))
        n, = struct.unpack_from("<I",data)
        if n:
            mask = np.frombuffer(data[4:4+n],np.uint8).reshape(384,384,2)
            u,v = ((xz[ids]%96)*4).astype(int).T
            keep[ids] = ~np.isin(mask[v,u,0],crops)
    return points[keep]


def main():
    with (GAME/"wheat/village.bin").open("rb") as f:
        for _ in range(2):
            _, n = struct.unpack("<II", f.read(8))
            f.seek(n,1)
        original = np.frombuffer(block(f),"<f4").reshape(-1,3)
    points = unoccupied(original)
    fit(points)
    # Align with crops.gd's 20 m batches, not the terrain tile borders.
    with (FIELD/"maiqiu.bin").open("wb") as f:
        for (x,z), ids in parcels(points[:,[0,2]],100):
            raw = points[ids].tobytes()
            packed = zlib.compress(raw)
            f.write(struct.pack("<HHII",x,z,len(raw),len(packed)))
            f.write(packed)
    print("survey",len(original),"existing",len(original)-len(points),"new",len(points))


if __name__ == "__main__":
    main()
