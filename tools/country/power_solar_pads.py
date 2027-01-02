"""Local rural pads outside the #740 town platform lists.

Keep horizontal positions and signatures. The surface normal for the already
parked vehicle and its marking comes solely from the new pad.
"""

import json
import struct
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.ndimage import map_coordinates


def align(height, dem):
    p = Path("game/terrain/crossings")
    dir = Path("game/terrain/power/solar")
    spans = json.loads((p / "index.json").read_bytes())["pages"]
    banks = defaultdict(dict)
    changes = defaultdict(list)

    def load(name):
        i, n = spans[name][:2]
        with (p / "pages.bin").open("rb") as f:
            f.seek(i)
            return json.loads(f.read(n))

    configs = [
        (
            "13_43",
            3461.63,
            11031.59,
            13.963,
            -0.003,
            -0.039,
            [
                (3462.17, 11031.68),
                (3460.27, 11035.82),
                (3458.36, 11039.96),
                (3475.27, 11032.69),
                (3473.37, 11036.83),
                (3471.46, 11040.97),
                (3469.56, 11045.11),
                (3467.66, 11049.24),
            ],
        ),
        (
            "55_21",
            14225.02,
            5518.18,
            257.91,
            0.037,
            -0.01,
            [
                (14222.25, 5522.02),
                (14225.32, 5518.65),
                (14225.71, 5504.15),
                (14226.02, 5508.69),
            ],
        ),
    ]
    for key, cx, cz, level, dx, dz, subset in configs:
        data = load(key)
        bays = [r for r in data["bayg"] if (r[0], r[2]) in subset]
        assert len(bays) == len(subset)

        def weight(x, z, bays=bays, cx=cx):
            dist = 1e3
            for xx, _, zz, a, *_rest in bays:
                c, s = np.cos(a), np.sin(a)
                u = abs((x - xx) * c + (z - zz) * s)
                v = abs((z - zz) * c - (x - xx) * s)
                dist = min(dist, np.hypot(max(u - 2.235, 0), max(v - 3.085, 0)))
            t = np.clip((dist - 1.22) / (4.5 if cx < 4000 else 6.5), 0.0, 1.0)
            return 1 - t * t * (3 - 2 * t)

        def h(x, z, level=level, cx=cx, cz=cz, dx=dx, dz=dz):
            return level + (x - cx) * dx + (z - cz) * dz

        # Stay away from the neighbouring lanes, also keep the closest
        # lamp and booth foundations unchanged.
        points = {}
        for xx in range(int(cx) - 28, int(cx) + 29):
            for zz in range(int(cz) - 26, int(cz) + 29):
                k = weight(xx, zz)
                if k <= 0:
                    continue
                old = height(xx, zz)
                final = h(xx, zz) * k + old * (1.0 - k)
                points[xx, zz] = final
                delta = (
                    final
                    - map_coordinates(
                        dem, [[(zz - 3) / 6.0], [(xx - 3) / 6.0]], order=1
                    )[0]
                )
                ix, tx = divmod(xx - 3, 768)
                iz, tz = divmod(zz - 3, 768)
                assert tx and tz
                banks[f"{ix}_{iz}.bin"][tz * 769 + tx] = delta
        # Only the bearing plane changes. Do not alter the geometry or original plan.
        for kind, items in data.items():
            for row in items:
                x, _y, z, heading = row[:4]
                k = weight(x, z)
                if k <= 0:
                    continue
                if kind.startswith(("bay", "car", "solcan")):
                    if k < 1:
                        print("Edge", kind, row[:3], round(k, 3))
                        continue
                    new_height = h(x, z)
                    if kind.startswith("car"):
                        new_height += 0.038
                else:
                    if kind in ("booth", "boom"):
                        continue
                    # Match the active terrain tile's bilinear readback at
                    # non-integral marker bases on the taper, not the curve.
                    ix, iz = int(x), int(z)
                    new_height = height(x, z)
                    for gx in (ix, ix + 1):
                        for gz in (iz, iz + 1):
                            if (gx, gz) in points:
                                new_height += (
                                    (1 - abs(x - gx))
                                    * (1 - abs(z - gz))
                                    * (points[gx, gz] - height(gx, gz))
                                )
                changes[key].append(
                    [kind, x, z, round(new_height, 5), dx, dz]
                    + ([heading] if kind == "bayg" else [])
                )
        print(key, len(points), len(changes[key]))
    with (dir / "pads.bin").open("wb") as f:
        for name, values in sorted(banks.items()):
            f.write(struct.pack("<16sI", name.encode(), len(values)))
            for idx, delta in sorted(values.items()):
                f.write(struct.pack("<If", idx, delta))
    (dir / "parking_rows.json").write_text(
        json.dumps(changes, separators=(",", ":")) + "\n", encoding="utf8", newline="\n"
    )
    return {
        (r[1], r[2]): r[3]
        for values in changes.values()
        for r in values
        if r[0] == "solcan"
    }
