"""Rebuild only the yard shoulders in review 48. Run from the repository root."""
import csv
from functools import lru_cache
from pathlib import Path
import re
import struct
import zlib

import numpy as np

T = Path("game/terrain")
SURVEY = Path("docs/design/godot3d/homes/round17/grade/points.csv")
with SURVEY.open(encoding="utf-8-sig") as fh:
    rows = {int(r[0]): r for r in list(csv.reader(fh))[1:]}


def dem(name, shape):
    with (T / "atlas" / name).open("rb") as f:
        raw, length = struct.unpack("<II", f.read(8))
        data = zlib.decompress(f.read(length))
        assert len(data) == raw
        return np.frombuffer(data, "<f4").reshape(shape).copy()


atlas = dem("full.bin", (2934, 4668))


@lru_cache(None)
def page(px, pz):
    name = f"{px}_{pz}.bin"
    b = dem(name, (769, 769))
    taken = np.zeros(b.shape, dtype=bool)
    world = (T / "world.gd").read_text(encoding="utf8")
    layers = next(s for s in world.splitlines() if 'for path in ["rooms/soil"' in s)
    for file in re.findall('"(.*?)"', layers):
        if file == "places/yard48":
            continue
        path = T / (file + ".bin")
        if not path.exists():
            continue
        with path.open("rb") as f:
            while s := f.read(16):
                size = struct.unpack("<I", f.read(4))[0]
                if s.rstrip(b"\0").decode("ascii") != name:
                    f.seek(size * 8, 1)
                    continue
                for ix, y in struct.iter_unpack("<If", f.read(size * 8)):
                    b.ravel()[ix] = y
                    taken.ravel()[ix] = True
    return b, taken


def sample(i, r=12):
    """Survey datum, existing offsets and protection mask in a local 1 m grid."""
    x, z = map(int, rows[i][2:4])
    px, pz = (x - 3) // 768, (z - 3) // 768
    b, t = page(px, pz)
    X, Z = np.meshgrid(np.arange(x-r, x+r+1), np.arange(z-r, z+r+1))
    u, v = (X-3) / 6, (Z-3) / 6
    j, k = u.astype(int), v.astype(int)
    f, g = u-j, v-k
    a = ((1-f)*(1-g)*atlas[k, j] + (1-f)*g*atlas[k+1, j] +
         f*(1-g)*atlas[k, j+1] + f*g*atlas[k+1, j+1])
    ix = (Z-3-768*pz, X-3-768*px)
    assert ix[0].max() <= 768 and ix[1].min() > 0 and ix[1].max() < 768
    offset, taken = b[ix], t[ix]
    # 13745/13746 span a north/south page joint. Read both copies of the edge.
    if (ix[0] < 0).any():
        mask = ix[0] <= 0
        other, occupied = page(px, pz-1)
        prev = (ix[0][mask]+768, ix[1][mask])
        joint = ix[1][ix[0] == 0]
        assert np.allclose(other[768, joint], b[0, joint])
        offset[mask] = other[prev]
        taken[mask] |= occupied[prev]
    return X, Z, a, offset, taken


# Survey interval anchored at the first parcel sample and any same-grade neighbour.
# Bounds include the untouched perimeter. Limits apply to the bank, not a walkway.
plots = [
    ((7,),    (-4, 5, -5, 2),    0.73),  # court behind 16679
    ((27,),   (-1, 8, -3, 5),    0.68),  # bakery corner inside street kerb
    ((1,),    (-7, 10, -5, 8),   1.03),  # west slope of inn 245
    ((6, 2),  (-6, 12, -5, 10),  1.20),  # shared shoulder of 252
    ((16, 4), (-4, 9, -9, 8),    1.24),  # upper garden of 16958
    ((12, 5), (-6, 12, -11, 8),  0.85),  # court spanning 13745 and 13746
    ((18,),   (-7, 7, -4, 7),    0.62),  # windmill cottage
    ((21,),   (-8, 7, -3, 8),    0.68),  # piste, south of snow road
    ((23,),   (-6, 8, -7, 5),    0.56),  # house 16, above the paved walk
]


def shoulder(ids, bounds, limit):
    i = ids[0]
    X, Z, a, b, taken = sample(i)
    prior = a+b
    x, z = map(int, rows[i][2:4])
    floor = float(rows[i][11])
    dx, dz = X-x, Z-z
    left, right, north, south = bounds
    edge = np.minimum.reduce([dx-left, right-dx, dz-north, south-dz]).astype(float)
    if i == 6:
        # Street runs diagonally behind the parcel.
        edge = np.minimum(edge, dz+4.86+dx*.45)
    if i == 16:
        # Avoid both planters. Steeper local return into the existing stonework.
        edge = np.minimum(edge, 8-dx+np.clip(.85-dz, -1, 1))
        edge = np.minimum(edge, dx+4+np.clip(2-dz, -1, 0))
        limit = np.where((dx < 0) | (dx > 5), 1.56, limit)
    if i == 12:
        edge = np.minimum(edge, np.maximum(dx+1.85, 2.75-dz))
    width = 4.0
    if i == 7:
        edge = np.minimum(edge, np.minimum(1-dz, dx+1.0))
        width = 1.8
    if i == 27:
        edge = np.minimum(edge, dx+1-np.clip(dz, 0, 1))
        width = 1.52
    weight = np.clip(edge/width, 0., 1.)
    weight = weight*weight*(3-2*weight)
    # Ease legacy offsets back towards the survey surface, keeping the footing.
    if i == 18:
        direction = -1
        target = np.maximum(a, floor-.10)
    else:
        direction = 1
        target = np.minimum(a, floor-.12)
    height = prior + direction*np.maximum(0, direction*(target-prior))*weight
    height[taken] = prior[taken]
    # Propagate local bounds inward. No changes to existing overlays or outer slope.
    neighbours = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, 1), (1, -1), (-1, -1)]
    for _ in range(17):
        prev = height
        for du, dv in neighbours:
            bound = direction*np.roll(prev, (du, dv), axis=(0, 1)) + limit*np.hypot(du, dv)
            height = direction*np.maximum(direction*prior, np.minimum(direction*height, bound))
        if np.allclose(height, prev, rtol=0, atol=1.e-5):
            break
    changed = np.abs(height-prior) > .015
    assert not np.any(changed & taken)
    assert not np.any(changed & (edge <= 0))
    for j in ids:
        xx, zz = map(int, rows[j][2:4])
        ix = (zz-z+12, xx-x+12)
        assert abs(prior[ix]-floor) > 1 and abs(height[ix]-floor) < 1
        print(j, round(prior[ix], 2), round(height[ix], 2), round(floor-height[ix], 2))
    return zip(X[changed], Z[changed], (height-a)[changed])


# Edges of the existing stair bed, waterfront plinth and low garden stone.
# Work from exposed survey corners, never up to the nearby floor level.
footings = {
    3: ((-1.12, -2.44), (1.90, -3.50), 53.82, 2.5),
    17: ((-1.20, -1.95), (-1.20, 14.55), 19.891, 1.75),
    51: ((-4.58, 1.50), (10.61, 4.56), 39.67, 1.65),
}


def footing(i):
    X, Z, a, b, taken = sample(i, 18)
    x, z = map(int, rows[i][2:4])
    (u, v), (uu, vv), base, width = footings[i]
    dx, dz = X-x-u, Z-z-v
    du, dv = uu-u, vv-v
    t = np.clip((dx*du+dz*dv) / (du*du+dv*dv), 0, 1)
    r = np.hypot(dx-du*t, dz-dv*t)
    collar = np.clip((width-r)/(width-.8), 0., 1.)
    weight = collar*collar*(3-2*collar)
    prior = a+b
    height = prior+weight*np.maximum(0., base+.065-prior)
    changed = (height-prior > .015) & ~taken
    if i in (17, 51):
        changed &= prior > (19.27 if i == 17 else 39.02)
    if i == 51:
        changed &= X-x < 10
    if i == 17:
        changed &= X-x < 0
    height[~changed] = prior[~changed]
    # Verify both low ends meet the bank using the game's bilinear interpolation.
    result = []
    for x0, z0 in np.linspace([u, v], [uu, vv], num=120):
        j, k = int(18+x0), int(18+z0)
        f, g = 18+x0-j, 18+z0-k
        def at(grid):
            return np.array([1-g, g]) @ grid[k:k+2, j:j+2] @ np.array([1-f, f])
        result.append([at(prior)-base, at(height)-base])
    assert np.min(result, axis=0)[1] > .03
    print(i, np.min(result, axis=0))
    return zip(X[changed], Z[changed], (height-a)[changed])


def build():
    pages = {}
    patches = [shoulder(*args) for args in plots] + [footing(i) for i in footings]
    for patch in patches:
        for x, z, value in patch:
            px, u = divmod(int(x)-3, 768)
            pz, v = divmod(int(z)-3, 768)
            assert u
            if v == 0:
                pages.setdefault(f"{px}_{pz-1}.bin", {})[768*769+u] = value
            page_rows = pages.setdefault(f"{px}_{pz}.bin", {})
            idx = v*769+u
            assert idx not in page_rows
            page_rows[idx] = value
    with (T / "places/yard48.bin").open("wb") as f:
        for name, data in sorted(pages.items()):
            f.write(struct.pack("<16sI", name.encode("ascii"), len(data)))
            for index, value in sorted(data.items()):
                f.write(struct.pack("<If", index, value))
    print(sum(map(len, pages.values())), "records in", len(pages), "pages")


if __name__ == "__main__":
    build()
