"""Run from the repository root after baking kasa_snow.py."""

import hashlib
import sys
import zlib

import numpy as np

sys.path.insert(0, "tools/country")
from kasa_snow import (
    ORIGIN,
    OUT,
    SIZE,
    N,
    entrances,
    features,
    packets,
    raster,
    raster_faces,
)

data = (OUT / "kasa_snow.bin").read_bytes()
mask = np.frombuffer(zlib.decompress(data), "u1").reshape(SIZE[1], SIZE[0], 2)
heights = mask[::N, ::N, 0].astype(float) * 0.005


def sample(pos):
    xy = np.asarray(pos) - ORIGIN
    i, j = np.floor(xy).astype(int).T
    u, v = (xy - np.column_stack((i, j))).T
    a, b, c, d = (
        heights[j, i],
        heights[j, i + 1],
        heights[j + 1, i],
        heights[j + 1, i + 1],
    )
    return np.where(
        u + v <= 1,
        a * (1 - u - v) + b * u + c * v,
        d * (u + v - 1) + c * (1 - u) + b * (1 - v),
    )


gates, _ = entrances("kasa")
offset = np.arange(-0.6, 0.601, 0.04)
along = np.arange(0, 2.01, 0.04)
u, v = np.meshgrid(offset, along)
peak = 0
for uid, x, _, z, a, b, *rest in gates:
    pts = np.column_stack([(x + u * a - v * b).ravel(), (z + u * b + v * a).ravel()])
    peak = max(peak, float(sample(pts).max()))
    assert sample([[x, z]])[0] == 0
print("sha256", hashlib.sha256(data).hexdigest())
print(
    "thresholds",
    len(gates),
    "door centre maximum 0, apron first 2m and 1.2m wide max",
    peak,
)
assert peak < 0.0301 and len(gates) == 83
houses = list(features("房子"))
for key, mask0 in [
    ("footprints", raster([g for _, g in houses])),
    (
        "roof",
        raster_faces(t for _, k, t in packets("kasa", {"houses"}) if k == "Thatch"),
    ),
    ("road", raster([g for _, g in features("路面")])),
    ("water", raster([g for _, g in features("水面")])),
    (
        "fields",
        raster([g for q, g in features("地块") if q["kind"].startswith("paddy")]),
    ),
]:
    coords = np.argwhere(mask0)[:, ::-1] / N + ORIGIN
    coords = coords[(coords[:, 0] < 22416) & (coords[:, 1] < 6810)]
    high = float(sample(coords).max())
    print(key, len(coords), "max terrain shift", high)
    assert high == 0
    if key in ("footprints", "roof", "water"):
        assert not mask[:, :, 1][mask0].any()
assert len(houses) == 75
print("buildings", len(houses))
print("drift samples >=0.6", int((heights >= 0.6).sum()), "max", heights.max())
for i in range(0, 151, 25):
    # Samples along one clear transect crossing the eastern boundary.
    print("east", i, float(heights[6298 - ORIGIN[1], i + 22266 - ORIGIN[0]].round(3)))
assert not heights[[0, -1]].any() and not heights[:, [0, -1]].any()
