"""Fit soft snow pillows to the existing village survey and solid triangles."""

import csv
import json
import struct
import subprocess
import zlib
from collections import Counter, defaultdict
from math import cos, hypot, pi, sin
from pathlib import Path
from random import Random

import numpy as np
import shapely as sh
from check_hillpaths import meshes

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "game/terrain/places/kasa_caps.bin"
DOC = ROOT / "docs/design/godot3d/homes/close48/caps"
BASE = "f26bba94:docs/design/world/codex/雪笠村/地图/小物件.geojson"
CELLS = defaultdict(list)
AUDIT = []
SHADE = []
ROOF = None
TRIM = {}
RNG = Random(661)
UP = np.array([0.0, 1.0, 0.0])


def layer(name, material):
    return np.concatenate([q for k, n, q in meshes("kasa", name) if k == material])


def signed(v, t):
    return np.sign(v) * abs(v) ** t


def shell(grid):
    """Top sheet with a softly rolled-under lip and shared normals."""
    grid = np.asarray(grid)
    u, v = grid.shape[:2]
    p = grid.reshape(-1, 3)
    i = np.arange(u * v).reshape(u, v)
    j = np.roll(i, -1, axis=1)
    tri = np.stack([i[:-1], j[:-1], j[1:], i[:-1], j[1:], i[1:]], axis=-1).reshape(
        -1, 3
    )
    a, b, c = p[tri].transpose(1, 0, 2)
    normals = np.cross(b - a, c - a)
    if normals[: 2 * v, 1].mean() < 0:
        tri = tri[:, ::-1]
        normals *= -1
    n = np.zeros_like(p)
    for col in tri.T:
        np.add.at(
            n,
            col,
            normals / np.maximum(np.linalg.norm(normals, axis=1)[:, None], 1.0e-10),
        )
    n /= np.maximum(np.linalg.norm(n, axis=1)[:, None], 1.0e-10)
    c = p.mean(0)
    CELLS[int(c[0] // 64), int(c[2] // 64)].append((p, n, tri))


def blanket(role, mid, direction, half, width, rise=0.0, curve=0.0, thickness=None):
    """Split at the eaves, testing each board/log separately. A short run
    inside a partial shadow should terminate in a round end, not a cut face."""
    h = RNG.uniform(0.089, 0.111) if thickness is None else thickness
    u = np.linspace(-half, half, max(7, int(2 * half / 0.04)))
    center = mid[::2] + u[:, None] * direction[::2]
    side = np.cross(direction, UP)[::2]
    free = np.ones(len(u), dtype=bool)
    for offset in (-0.86, 0.0, 0.86):
        xy = center + side * width * offset
        free &= ~sh.contains_xy(ROOF, *xy.T)
    if not free.all():
        SHADE.append((role, *mid, round(free.mean(), 4)))
    cuts = np.flatnonzero(np.diff(np.r_[False, free, False]))
    for i, j in cuts.reshape(-1, 2):
        l, r = u[i], u[j - 1]
        if r - l < 0.145:
            continue
        pos = mid + 0.5 * (l + r) * (direction + UP * rise)
        pillow(role, pos, direction, (r - l) * 0.5, width, rise, curve, h)


def pillow(role, mid, direction, half, width, rise, curve, h):
    """The lip overlaps only the supporting piece. A negative curve fits a log."""
    across = np.cross(direction, UP)
    count = 32 if role == "wood" else 24 if half > 0.5 else 16
    a = np.arange(count) * 2 * pi / count
    phase = RNG.uniform(0.0, 6.0)
    wobble = 0.52 * np.sin(5 * a + phase) + 0.48 * np.cos(3 * a - 2 * phase)
    u = signed(np.cos(a), 0.39)
    v = signed(np.sin(a), 0.48)
    grid = []
    for t, d in [
        (0.06, 1.0),
        (0.62, 0.96),
        (0.89, 0.85),
        (1.0, 0.56),
        (1.012, 0.18),
        (0.947, -0.105),
    ]:
        k = t * (1.0 + 0.015 * wobble)
        x, z = u * t * half, v * k * width
        y = x * rise + curve * (z / width) ** 2 + h * (d + 0.040 * t * wobble)
        grid.append(
            mid + x[:, None] * direction + y[:, None] * UP + z[:, None] * across
        )
    # Small central polygon is closed with a fan.
    core = np.repeat((mid + UP * h)[None], count, axis=0)
    shell([core, *grid])
    AUDIT.append((role, *mid, h))


def fences():
    # Replace fence_grade's 46 mm rectangular hats while retaining all rails.
    mesh = layer("yards", "Stone")
    w = np.linalg.norm(mesh[:, 2, ::2] - mesh[:, 1, ::2], axis=1)
    high = (abs(w - 0.118) < 0.0021) & (abs(mesh[:, 1, 1] - mesh[:, 2, 1]) < 1e-4)
    high &= np.linalg.norm(mesh[:, 1, ::2] - mesh[:, 0, ::2], axis=1) > 0.30
    rails = 0
    snow = set()
    for i in np.flatnonzero(high):
        if (
            i + 2 >= len(mesh)
            or abs(mesh[i, 0, 1] - mesh[i + 2, 0, 1] - 0.046) > 0.0001
        ):
            continue
        a = (mesh[i, 0] + mesh[i + 1, 2]) * 0.5 - 0.046 * UP
        b = (mesh[i, 1] + mesh[i, 2]) * 0.5 - 0.046 * UP
        d = b - a
        length = hypot(d[0], d[2])
        height = RNG.uniform(0.105, 0.115)
        blanket(
            "fence",
            (a + b) * 0.5,
            (d - d[1] * UP) / length,
            length * 0.5 + 0.063,
            0.091,
            d[1] / length,
            thickness=height,
        )
        rails += 1
        snow.update(map(tuple, mesh[i : i + 4].reshape(-1, 3)))
    assert rails == 308, rails
    # One old beam straddles two cells. Identify its side triangles by all
    # three vertices, never by deleting N contiguous faces from a top plate.
    layer_path = ROOT / "game/town/kasa"
    removed = 0
    with (layer_path / "yards00.bin").open("rb") as f:

        def read():
            size, n = struct.unpack("<II", f.read(8))
            chunk = zlib.decompress(f.read(n))
            assert len(chunk) == size
            return chunk

        for name, _ in json.loads((layer_path / "yards.json").read_bytes())["streams"][
            0
        ]:
            offset = f.tell()
            buf = read()
            read()
            read()
            index = read()
            if name != "Stone":
                continue
            assert not index
            raw = np.frombuffer(buf, "<f4").astype(float).reshape(-1, 3, 3)
            keep = np.array([not all(tuple(p) in snow for p in tri) for tri in raw])
            if keep.all():
                continue
            removed += int((~keep).sum())
            TRIM[str(offset)] = [
                len(raw),
                *np.flatnonzero(np.diff(np.r_[False, keep, False])).tolist(),
            ]
    assert removed == 308 * 12, removed


def objects():
    data = subprocess.check_output(["git", "-c", "gc.auto=0", "show", BASE])
    mesh = layer("fixtures", "Props")
    for item in json.loads(data)["features"]:
        p = item["properties"]
        role = p["kind"]
        if role not in ("logs", "bench"):
            continue
        x, z = item["geometry"]["coordinates"]
        angle, s = p["angle"], p["scale"]
        direction = np.array([cos(angle), 0.0, sin(angle)])
        cross = np.cross(direction, UP)
        centre = np.array([x, 0.0, z])
        m = mesh[np.max(abs(mesh[:, 0, ::2] - [x, z]), axis=1) < 6.0 * s] - centre
        u, v = m @ direction, m @ cross
        if role == "bench":
            top = (abs(np.ptp(u, axis=1) - 1.97 * s) < 0.003) & (
                np.ptp(m[:, :, 1], axis=1) < 0.0001
            )
            seat = m[top & (abs(v).max(1) < 0.25 * s + 0.002), :, 1].max()
            back = m[top, :, 1].max()
            offset = -0.289 if back - seat > 0.36 * s else -0.269
            blanket("seat", centre + UP * seat, direction, 0.986 * s, 0.25 * s)
            blanket(
                "back",
                centre + UP * back + cross * offset * s,
                direction,
                0.981 * s,
                0.058 * s,
            )
            continue
        # Replay exactly the bearer lengths. Resolve the height from the
        # actual end-grain centres, not from the ground under the stack.
        rng = Random(round(x * 10) * 100000 + round(z * 10))
        heights = []
        tops = []
        for row in range(3):
            for j in range(8 - row):
                lateral = (j + 0.5 * row - 3.5) * 0.644 * s
                r = rng.uniform(0.316, 0.328) * s
                l, b = -rng.uniform(3.83, 4.24) * s, rng.uniform(3.8, 4.24) * s
                rng.uniform(0.76, 1.23)
                if row != 2:
                    continue
                mask = (abs(u - l + 0.020) < 0.0018) & (abs(v - lateral) < 0.0018)
                assert mask.any(), (x, z, j)
                heights.extend(m[:, :, 1][mask].tolist())
                tops.append((l, b, lateral, r))
        scores = Counter(round(v, 4) for v in heights)
        y, votes = scores.most_common(1)[0]
        assert votes >= 60, (x, z, y, votes, scores)
        for l, b, offset, r in tops:
            width = 0.299 * s
            mid = (
                centre
                + direction * ((l + b) / 2)
                + UP * (y + 0.97 * r)
                + cross * offset
            )
            blanket(
                "wood",
                mid,
                direction,
                (b - l) / 2,
                width,
                -0.06 * r / (b - l),
                -0.158 * s,
            )


def lamps():
    rowset = json.loads((ROOT / "game/terrain/places/world_lamps.json").read_bytes())
    for row in rowset["new"] + rowset["old"]:
        x, y, z, kind, a, scale, slug, bx, by, bz, key = row
        if slug != "kasa" or key in rowset["skip"]:
            continue
        if kind == 1:
            direction = np.array([cos(a), 0.0, sin(a)])
            blanket(
                "crossbar",
                np.array([x, y + 2.2435 * scale, z]) - 0.037 * direction * scale,
                direction,
                0.375 * scale,
                0.071 * scale,
            )
            continue
        mid = np.array([bx, by - 0.025, bz])
        h = RNG.uniform(0.088, 0.11)
        grid = []
        for r, level in [
            (0.002, 0.555 + h),
            (0.062, 0.486 + h),
            (0.198, 0.373 + h),
            (0.310, 0.289 + h),
            (0.35, 0.295 + h * 0.46),
            (0.348, 0.287),
            (0.315, 0.27),
        ]:
            ring = []
            for k in range(24):
                t = k * pi / 12 + a
                size = r * (1.0 + 0.024 * sin(4 * t + x))
                ring.append(
                    mid
                    + [
                        size * cos(t),
                        level + 0.010 * sin(3 * t + z) * r / 0.35,
                        size * sin(t),
                    ]
                )
            grid.append(ring)
        shell([np.repeat((mid + UP * (0.555 + h))[None], 24, axis=0), *grid])
        AUDIT.append(("lamp", *(mid + UP * 0.486), h))


def write():
    DOC.mkdir(parents=True, exist_ok=True)
    with (DOC / "caps.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["kind", "x", "support_y", "z", "snow_m"])
        for name, *vals in AUDIT:
            w.writerow([name, *[round(v, 4) for v in vals]])
    stats = Counter(row[0] for row in AUDIT)
    assert stats["lamp"] == 21 and stats["crossbar"] == 3
    with (DOC / "shelter.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["kind", "x", "support_y", "z", "uncovered_fraction"])
        for role, *vals in SHADE:
            w.writerow([role, *[round(v, 4) for v in vals]])
    print(
        "shelter",
        Counter(row[0] for row in SHADE),
        Counter(row[0] for row in SHADE if row[-1] == 0.0),
    )
    with OUT.open("wb") as f:

        def array(data):
            buf = data.tobytes()
            z = zlib.compress(buf, 7)
            f.write(struct.pack("<II", len(buf), len(z)) + z)

        array(np.frombuffer(json.dumps(TRIM).encode(), np.uint8))
        for key, groups in sorted(CELLS.items()):
            xyz, normal, facets = zip(*groups)
            origin = np.array([key[0] * 64.0, 0.0, key[1] * 64.0])
            f.write(struct.pack("<HH", int(origin[0]), int(origin[2])))
            xyz = np.concatenate(xyz) - origin
            top = np.concatenate(normal)
            at = np.cumsum([0] + [len(i[0]) for i in groups])
            tri = np.concatenate([q + offset for q, offset in zip(facets, at)])
            mask = (
                np.linalg.norm(
                    np.cross(
                        xyz[tri[:, 1]] - xyz[tri[:, 0]], xyz[tri[:, 2]] - xyz[tri[:, 0]]
                    ),
                    axis=1,
                )
                > 1e-9
            )
            array(xyz.astype("<f4"))
            array(top.astype("<f4"))
            array(tri[mask, ::-1].astype("<i4"))
    print(stats, len(CELLS), OUT.stat().st_size)


if __name__ == "__main__":
    # Use the roof material's real outline. No footprint or façade edits.
    roof_pieces = []
    for k, _, p in meshes("kasa", "houses"):
        if k == "Thatch":
            faces = sh.polygons(p[:, :, [0, 2]])
            roof_pieces.append(
                sh.union_all(faces[sh.area(faces) > 1e-6], grid_size=0.002)
            )
    ROOF = sh.union_all(roof_pieces).buffer(0.008)
    sh.prepare(ROOF)
    fences()
    objects()
    lamps()
    write()
