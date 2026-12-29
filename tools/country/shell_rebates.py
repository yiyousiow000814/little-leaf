"""Locate paired wooden jambs with coincident masonry faces in the shell banks."""
import json
import struct
import zlib
from pathlib import Path

import numpy as np


def locate(v):
    # Three consecutive 12-triangle boxes, with bottom and top caps first.
    y = v[:, 1]
    k = np.arange(0, len(y)-107, 3)
    k = k[(y[k+6] > y[k]+1.7) & (y[k] == y[k+36]) &
          (y[k+6] == y[k+42]) & (y[k+6] == y[k+72]) &
          (abs(y[k+78]-y[k+72]-.144) < .001)]
    for index in k:
        group = v[index:index+108].reshape(3, 36, 3).astype(float)
        centres = group.mean(axis=1)
        axis = centres[1]-centres[0]
        length = np.linalg.norm(axis)
        if length < .7 or abs(axis[1]) > .0001:
            continue
        axis /= length
        front = np.cross(axis, [0., 1., 0.])
        if not np.allclose(np.ptp(group @ axis, axis=1), [.104, .104, length+.172], atol=.004):
            continue
        if not np.allclose(np.ptp(group @ front, axis=1), [.194, .194, .226], atol=.004):
            continue
        delta = (centres[0]+centres[1])*.5-centres[2]
        if np.hypot(delta[0], delta[2]) < .003:
            yield int(index)


def write():
    terrain = Path(__file__).resolve().parents[2] / "game/terrain"
    for region in ["cape", "outland"]:
        directory = terrain / region
        data = json.loads((directory / "index.json").read_bytes())
        offsets = {}
        with (directory / "shells.bin").open("rb") as fp:
            for key, (address, groups, _) in data["streams"].items():
                if not groups or groups[0][0] != 0 or not data["doors"][key]:
                    continue
                fp.seek(address)
                size, length = struct.unpack("<II", fp.read(8))
                vertices = np.frombuffer(zlib.decompress(fp.read(length)), "<f4").reshape(-1, 3)
                assert len(vertices)*12 == size
                found = list(locate(vertices))
                if found:
                    offsets[str(address)] = [len(vertices), *found]
        print(region, len(offsets), "shells", sum(len(r)-1 for r in offsets.values()), "joints")
        (directory / "rebates.json").write_bytes((json.dumps(offsets, sort_keys=True)+"\n").encode())


if __name__ == "__main__":
    write()
