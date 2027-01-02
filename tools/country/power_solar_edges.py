"""Two rural parking entrances. Sample the existing road and grass stamps
in map space, then share one distance field between adjacent 96 m pages.
"""

import csv
import io
import json
import struct
import zlib
from pathlib import Path

import numpy as np
from scipy.ndimage import distance_transform_edt, gaussian_filter

PLOTS = Path("game/terrain/meadows")
GROUND = Path("game/terrain/cover/pages")
OUT = Path("game/terrain/power/solar")
REPORT = Path("docs/design/godot3d/homes/power/solar")
pages = json.loads((PLOTS / "index.json").read_bytes())["pages"]


def field(x, z):
    x0 = int(x.min()) // 96
    z0 = int(z.min()) // 96
    patch = np.zeros((384 * 2, 384 * 2), dtype=np.uint8)
    for tx in range(x0, x0 + 2):
        for tz in range(z0, z0 + 2):
            key = f"{tx},{tz}"
            if key not in pages:
                continue
            j, offset, n, _, *_tail = pages[key]
            with (PLOTS / f"land{j}.bin").open("rb") as f:
                f.seek(offset)
                a = io.BytesIO(zlib.decompress(f.read(n)))
                data = a.read(int.from_bytes(a.read(4), "little"))
                if not data:
                    continue
                i = (tz - z0) * 384
                j = (tx - x0) * 384
                patch[i : i + 384, j : j + 384] = np.frombuffer(data, "u1")[
                    ::2
                ].reshape(384, 384)
    return patch[
        np.floor(4 * (z - 96 * z0)).astype(int), np.floor(4 * (x - 96 * x0)).astype(int)
    ]


def raster(cx, cz):
    ix, iz = (cx - 3) // 768, (cz - 3) // 768
    data = (GROUND / f"{ix}_{iz}.bin").read_bytes()
    assert struct.unpack("<I", data[:4])[0] == 1
    source = np.frombuffer(zlib.decompress(data[4:]), "u1").reshape(768, 768, 4)
    u = cx - ix * 768 - 3
    v = cz - iz * 768 - 3
    assert min(u, v, 768 - u, 768 - v) > 56
    sample = source[v - 54 : v + 54, u - 54 : u + 54, 0] > 0
    grid = (np.arange(384) + 0.5) * 0.25 - 48.0
    x, z = np.meshgrid(grid, grid)
    # Compare in the same 25 cm centres used by the source road atlas.
    prior = np.zeros_like(x, dtype=bool)
    for dx, dz in [(0, 0), (0.75, 0), (-0.75, 0), (0, 0.75), (0, -0.75)]:
        prior |= sample[
            np.floor(z + dz + 54).astype(int), np.floor(x + dx + 54).astype(int)
        ]
    pigment = field(x + cx, z + cz)
    street = pigment == 11
    active = np.maximum(abs(x), abs(z)) <= 35
    # A rounded edge from the live 1 m soil mask, using its original
    # visible width as the target. The radius includes no centreline moves.
    scaled = np.repeat(np.repeat(sample, 4, axis=0), 4, axis=1)
    ramp = gaussian_filter(scaled.astype("float64"), sigma=4.25)[24:-24, 24:-24]
    select = street & active
    cutoff = np.quantile(ramp[select], np.mean(~prior[select]))
    edge = ramp >= cutoff
    # Use the same world grid for both sides of x=3456 and z=11040.
    dist = distance_transform_edt(~edge) - distance_transform_edt(edge)
    signed = gaussian_filter(dist, 1.6) * 0.25
    pixels = np.rint(np.clip(0.5 + signed * 0.20, 0, 1) * 255).astype("u1")
    prior_pass = ~prior & select
    final_pass = (pixels >= 128) & select
    row = [
        cx,
        cz,
        round(cutoff, 5),
        np.count_nonzero(prior_pass),
        np.count_nonzero(final_pass),
        np.count_nonzero(prior_pass ^ final_pass),
    ]
    return pixels, row


def build():
    report = []
    combined = []
    for x, z in [(3462, 11032), (14225, 5518)]:
        pixels, row = raster(x, z)
        report.append(row)
        combined.append(pixels)
    (OUT / "entrances.bin").write_bytes(zlib.compress(np.vstack(combined).tobytes(), 9))
    with (REPORT / "entrances.csv").open("w", encoding="utf8", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(["x", "z", "cutoff", "prior_25cm", "final_25cm", "changed_25cm"])
        out.writerows(report)
    print(report)


if __name__ == "__main__":
    build()
