"""Repack PR740's final, straight arrays. Refuse to clip an unrelated batch."""

import csv
import io
import json
import os
import struct
import subprocess as sp
import zlib
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

import numpy as np
from scipy.ndimage import map_coordinates

repo = Path(__file__).resolve().parents[2]

os.chdir(repo)
p = "docs/design/world/codex/共用/发电和垃圾站/太阳能场/"
rev = "00668b41"


def get(k):
    return sp.check_output(["git", "-c", "gc.auto=0", "show", rev + ":" + p + k])


g = Path("game/terrain/power/solar")
d = Path("docs/design/godot3d/homes/power/solar")
for target in (g / "model", d):
    target.mkdir(parents=True, exist_ok=True)


def chunk(f):
    a, b = struct.unpack("<II", f.read(8))
    data = zlib.decompress(f.read(b))
    assert len(data) == a
    return data


def spans():
    path = Path("game/town/breeze/fixtures.json")
    with (path.with_suffix("").with_name("fixtures00.bin")).open("rb") as f:
        for key, _ in json.loads(path.read_bytes())["streams"][0]:
            off = f.tell()
            v, _n, c, _extra = [np.frombuffer(chunk(f), "<f4") for _ in range(4)]
            if key == "Props":
                yield (
                    off,
                    v.reshape(-1, 3, 3),
                    np.rint(c.reshape(-1, 3, 4)[:, 0, :3] * 255).astype(int),
                )


def mead():
    q = Path("game/terrain/meadows")
    pages = json.loads((q / "index.json").read_bytes())["pages"]
    for xy, (j, off, n, total, *_) in pages.items():
        with (q / f"land{j}.bin").open("rb") as f:
            f.seek(off)
            raw = zlib.decompress(f.read(n))
        assert len(raw) == total
        a = io.BytesIO(raw)
        data = [a.read(int.from_bytes(a.read(4), "little")) for _ in range(8)]
        mask = np.frombuffer(data[0], dtype="u1")[::2] == 43
        if len(data[6]) or mask.any():
            assert set(np.frombuffer(data[0], dtype="u1")[::2].tolist()) <= {0, 43}
            yield xy, mask.sum(), len(data[6]) // 64


q = Path("game/terrain/crossings")
a = json.loads((q / "index.json").read_bytes())
P = (q / "pages.bin").read_bytes()

scene = defaultdict(list)
for key, (i, n, *r) in a["pages"].items():
    b = json.loads(P[i : i + n])
    for k, v in b.items():
        if "sol" in k or "sun" in k:
            scene[k] += v


def save(name, fields, rows):
    with (d / name).open("w", encoding="utf8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(fields.split())
        writer.writerows(rows)


def write(name, data):
    (g / name).write_text(
        json.dumps(data, separators=(",", ":")) + "\n", encoding="utf8", newline="\n"
    )


assert len(scene["solarrow"]) == 151
assert all(12641 <= r[0] <= 13019 and 6729 <= r[2] <= 7031 for r in scene["solarrow"])
assert all(len(r) == 5 for key in ["solar", "solcan"] for r in scene[key])
save(
    "crossings.csv",
    "kind x altitude z yaw scale operation",
    (
        [k, *r, "retire" if k == "solarrow" else "retain"]
        for k in sorted(scene)
        for r in scene[k]
    ),
)
for off, v, c in spans():
    if off != 118792:
        continue
    assert len(v) == 22186
    colors = Counter(map(tuple, c[: 1544 * 14]))
    assert colors == {
        (153, 176, 195): 768 * 14,
        (155, 168, 180): 576 * 14,
        (64, 84, 91): 168 * 14,
        (56, 91, 126): 32 * 14,
    }
    targets = json.loads(get("椰风太阳能场.json"))["排"]
    assert len(targets) == 14
    models = v[: 1544 * 14].reshape(14, -1, 3)
    center = (models.min(axis=1) + models.max(axis=1)) * 0.5
    assert (
        np.max(
            abs(center[:, [0, 2]] - np.array([(pt["x"], pt["y"]) for pt in targets]))
        )
        < 0.1
    )
    break
else:
    raise AssertionError("Missing breeze solar panels")
m = list(mead())
save("meadows.csv", "page blue_cells old_units", m)
print(
    "Check CLEAR_OLD pages:", m, "Totals:", sum(r[1] for r in m), sum(r[2] for r in m)
)
for key in ("panel", "frame", "foot", "steel", "drive", "glow", "cap", "earth"):
    (g / "model" / (key + ".res")).write_bytes(get("模型/" + key + ".res"))
(g / "panel.gdshader").write_bytes(
    get("材质/panel.gdshader")
    .replace(b"//LIB", b'#include "res://terrain/power/dam/material/shade.gdshaderinc"')
    .replace(b"EMISSION=col*.86;", b"EMISSION=col*.86*(fill/.76);")
)
for key in ("stone", "metal", "glow"):
    original = get("材质/" + key + ".gdshader").replace(
        b"//LIB", b'#include "res://terrain/power/dam/material/shade.gdshaderinc"'
    )
    assert original.replace(b"\r\n", b"\n") == (
        g.parent / "dam/material" / (key + ".gdshader")
    ).read_bytes().replace(b"\r\n", b"\n")

atlas = Path("game/terrain/atlas")
with (atlas / "full.bin").open("rb") as f:
    dem = np.frombuffer(chunk(f), "<f4").reshape(2934, 4668)


def base(x, z):
    return map_coordinates(dem, np.array([(z - 3.0) / 6, (x - 3.0) / 6]), order=1)


size = json.loads(get("地面.json"))
surface = np.frombuffer(get("地面高度.f32"), "<f4").reshape(size["h"], size["w"])
z, x = np.nonzero(np.isfinite(surface))
y = surface[z, x]
z += size["y0"]
x += size["x0"]
dy = y - base(x, z)

pages = defaultdict(dict)
for i, j, h in zip(x - 3, z - 3, dy):
    for a in {i // 768, (i - 1) // 768}:
        for b in {j // 768, (j - 1) // 768}:
            pages[f"{a}_{b}.bin"][(j - 768 * b) * 769 + i - 768 * a] = h
f = io.BytesIO()
for page, by in sorted(pages.items()):
    assert (atlas / page).exists()
    f.write(struct.pack("<16sI", page.encode(), len(by)))
    for idx, h in sorted(by.items()):
        f.write(struct.pack("<If", idx, h))
(g / "grade.bin").write_bytes(f.getvalue())


@lru_cache(None)
def lift(page):
    with (atlas / page).open("rb") as f:
        data = np.frombuffer(chunk(f), "<f4").copy()
    for idx, h in pages[page].items():
        data[idx] = h
    return data.reshape(769, 769)


def ht(x, z):
    j, i = int((z - 3) // 768), int((x - 3) // 768)
    b = lift(f"{i}_{j}.bin")
    return float(
        base(np.array([x]), np.array([z]))[0]
        + map_coordinates(b, [[z - 3 - 768 * j], [x - 3 - 768 * i]], order=1)[0]
    )


O = json.loads(get("每排位置.json"))
Y = json.loads(get("椰风太阳能场.json"))["排"]


def scan():
    for site, rows, dir in [
        ("oasis", O["p"], O["u"]),
        (
            "breeze",
            [[r["x"], r["脚底海拔"], r["y"]] for r in Y],
            [np.cos(Y[0]["角"]), np.sin(Y[0]["角"])],
        ),
    ]:
        u = np.array(dir)
        for idx, (x, h, z) in enumerate(rows):
            for m in [-7.2, -2.6, 0, 2.6, 7.2]:
                xx, zz = np.array([x, z]) + m * u
                yield [site, idx, m, xx, h, zz, round(ht(xx, zz) - h, 4)]


assert (
    len(O["p"]) == 150
    and len({r["平台"] for r in json.loads(get("排和平台.json"))["板"]}) == 72
)
assert len({r["角"] for r in Y}) == 1
write(
    "rows.json",
    [
        O,
        {
            "p": [[r["x"], r["脚底海拔"], r["y"]] for r in Y],
            "u": [np.cos(Y[0]["角"]), np.sin(Y[0]["角"])],
        },
    ],
)
write("walls.json", json.loads(get("挡墙.json")))
pins = list(scan())
assert min(r[-1] for r in pins) > -0.50
save("contacts.csv", "site row pin_x x base z surface_minus_base", pins)
print("Ground samples", len(x), "including page seams", sum(map(len, pages.values())))
