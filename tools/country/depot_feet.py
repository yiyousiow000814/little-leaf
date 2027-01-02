import json
import struct
import zlib

import numpy as np
from depot_earth import DIR, T, lookup, pages

with open(DIR / "grade.bin", "rb") as f:
    while head := f.read(20):
        name, count = struct.unpack("<16sI", head)
        p = name.rstrip(b"\0").decode()
        a, b = map(int, p[:-4].split("_"))
        lookup(a * 768 + 3, b * 768 + 3)
        for j, val in struct.iter_unpack("<If", f.read(count * 8)):
            pages[p][j] = val


def ht(x, z):
    i, j = int(x), int(z)
    u = x - i
    v = z - j
    return sum(
        (u if a else 1 - u) * (v if b else 1 - v) * lookup(i + a, j + b)[-1]
        for a in (0, 1)
        for b in (0, 1)
    )


def mesh(id_):
    src = T / "meadows"
    a, b, c, *_ = json.loads((src / "index.json").read_bytes())["pages"][id_]
    with open(src / f"land{a}.bin", "rb") as f:
        f.seek(b)
        buf = zlib.decompress(f.read(c))
        out = []
        for j in range(8):
            n = struct.unpack("<I", buf[:4])[0]
            out.append(buf[4 : 4 + n])
            buf = buf[4 + n :]
        return (
            np.frombuffer(out[7], "<f4").reshape(-1, 16),
            np.frombuffer(out[1], "<f4").reshape(-1, 3),
            np.frombuffer(out[2], "<f4").reshape(-1, 4),
        )


cross = T / "crossings"
edge = []
for id_, a, b in [("52,81", 22, 31), ("85,87", 0, 2), ("86,87", 0, 17)]:
    p, q, c = mesh(id_)
    for i, r in enumerate(p[a:b]):
        x, y, z = r[[3, 7, 11]]
        height = float(ht(x, z))
        edge.append(
            [round(float(x), 4), round(float(z), 4), round(height - y.item(), 5)]
        )
assets = []
for k in ("32_32", "19_30"):
    index = json.loads((cross / "index.json").read_bytes())
    with open(cross / "pages.bin", "rb") as f:
        r = index["pages"][k]
        f.seek(r[0])
        s = json.loads(f.read(r[1]))
    for name, rows in s.items():
        if name not in ["bollard", "car", "crates", "bin", "sacks", "pottedtree"]:
            continue
        for row in rows:
            x, y, z = row[:3]
            if (8252 < x < 8294 and 8332 < z < 8390) or (
                5030 < x < 5053 and 7748 < z < 7807
            ):
                h = ht(x, z)
                if abs(h - y) > 0.10:
                    assets.append([name, x, z, round(float(h), 4)])
assert len(edge) == 28 and len(assets) == 11
(DIR / "feet.json").write_text(
    json.dumps({"posts": edge, "equipment": assets}, indent=2) + "\n", encoding="utf-8"
)
