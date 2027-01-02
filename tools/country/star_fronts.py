"""#740 4e1b9fef, 地图回答: new heights, outside stairs and complete fence apertures.
Run python tools/country/star_fronts.py after star_lift and star_sills.
"""

import struct
from collections import defaultdict

import numpy as np
from entry_corridor import GAME, PLACES, decode, dw, encode
from places import read
from scipy.ndimage import map_coordinates
from star_open import meshes

LEVELS = {7122: 5.60, 7129: 10.80, 16695: 5.40, 17300: 2.40}
GATES = {}
for gate in decode(PLACES / "entries/star.bin")[0]:
    if gate[0].isdigit():
        GATES.setdefault(int(gate[0]), gate[1:6])
# Ranges are the old exterior stairs and rails in the corrected Walls packets.
REMOVE = {
    7122: [157, 262, 298, 415],
    7129: [273, 426, 462, 579],
    16695: [534, 546],
    16696: [120, 132],
    17300: [268, 280],
}
# Left and right edges relative to first entry, back, front. Soil below paving.
PADS = {
    7122: (-7.52, 0.88, -12.25, 0.33),
    7129: (-0.85, 8.05, -12.65, 0.27),
    16695: (-3.2, 3.2, -13.05, 0.08),
    17300: (-4.1, 5.9, -8.5, 5.72),
}
STONE = (185, 178, 157)
IRON = (85, 89, 85)
WALL = (155, 152, 138)


def pose(k):
    x, h, z, c, s = GATES[k]
    return np.array([x, LEVELS.get(k, h), z]), np.array(
        [[c, 0, s], [0, 1, 0], [-s, 0, c]]
    )


def box(out, u, v, b, t, d, e, color=STONE, rise=0, slope=0):
    # Solid risers, retaining walls and rails, including their ends.
    corners = np.array(
        [
            (i, j + rise * (i - u) + slope * (l - d), l)
            for i in (u, v)
            for j in (b, t)
            for l in (d, e)
        ]
    )
    for face in [
        (0, 1, 3, 2),
        (4, 6, 7, 5),
        (0, 4, 5, 1),
        (2, 3, 7, 6),
        (0, 2, 6, 4),
        (1, 5, 7, 3),
    ]:
        a, c, r, p = corners[list(face)]
        normal = np.cross(r - a, c - a)
        if normal @ (a - corners.mean(0)) < 0:
            normal = -normal
            c, p = p, c
        f = np.empty((2, 3, 10))
        f[:, :, :3] = [[a, c, r], [a, r, p]]
        f[:, :, 3:6] = normal / np.linalg.norm(normal)
        f[:, :, 6:] = [*np.divide(color, 255), 1.0]
        out.extend(f)


def geometry(k):
    out = []
    if k in (16695, 16696):
        # Bridge the 5cm jamb rebate to the indoor slab with a seated threshold.
        width = 0.46 if k == 16696 else 0.96
        box(out, -width, width, -0.39, -0.008, -0.403, -0.218)
    if k == 7220:
        box(out, -0.692, 0.692, -1.43, -1.049, 2.068, 2.238)
    if k == 7122:
        for u, w in ((0, 0.75), (-3.36, 1.02)):
            box(out, u - w, u + w, -0.49, -0.015, -0.036, 0.39)
    if k == 7129:
        box(out, -0.72, 0.72, -0.58, -0.01, -0.03, 0.32)
        box(out, -0.72, 0.72, -0.56, -0.187, 0.32, 0.67)
        box(out, -0.73, 0.73, -0.55, -0.36, 0.67, 1.24, slope=-0.15)
        box(out, 4.13, 5.53, -0.38, -0.011, -0.03, 0.44, slope=-0.085)
    if k == 7376:
        # Leave a turning pad above the old gutter at the foot of the stairs.
        box(out, -2.594, -1.945, -1.5, -0.951, 0.051, 1.147)
    if k == 16696:
        box(out, -0.85, 0.85, -0.88, -0.012, -0.03, 1.27)
        for i in range(3):
            box(
                out,
                -0.84,
                0.84,
                -0.86,
                -0.012 - (i + 1) * 0.162,
                1.27 + i * 0.30,
                1.57 + i * 0.30,
            )
    if k == 16695:
        box(out, -1.22, 1.22, -1.64, -0.012, -0.03, 1.17)
        for i in range(7):
            box(
                out,
                -1.52 - 0.30 * i,
                -1.22 - 0.30 * i,
                -1.6,
                -0.012 - 0.17 * (i + 1),
                0.025,
                1.155,
            )
        for u in (-3.27, -2.07, -1.17, 0.0, 1.17):
            y = min(0, u + 1.22) * 0.17 / 0.30
            box(out, u - 0.025, u + 0.025, y - 0.16, y + 0.902, 1.076, 1.126, IRON)
        for y in (0.48, 0.90):
            box(out, -1.22, 1.2, y, y + 0.048, 1.07, 1.13, IRON)
            box(
                out,
                -3.32,
                -1.22,
                y - 1.19,
                y - 1.142,
                1.07,
                1.13,
                IRON,
                rise=0.17 / 0.30,
            )
            box(out, 1.14, 1.20, y + 0.001, y + 0.047, -0.03, 1.07, IRON)
        box(out, 1.14, 1.2, -0.03, 0.9, 0.05, 0.11, IRON)
    if k == 17300:
        box(out, -3.60, 5.40, -0.43, -0.012, -0.03, 5.88, slope=-0.012)
        for u, v in ((-4.32, -3.60), (5.40, 5.98)):
            # Widen existing walls down to the lowered garage, retain fence bedding.
            for near, far, top, end in [
                (-0.03, 2.85, 4.25, 4.15 if u > 0 else 2.59),
                (2.85, 5.72, 4.15 if u > 0 else 2.59, 0.96 if u > 0 else 0.065),
            ]:
                gradient = (end - top) / (far - near)
                box(out, u, v, -0.39, top, near, far, WALL, slope=gradient)
                box(
                    out,
                    u - 0.025 if u < 0 else u,
                    v + 0.025 if u > 0 else v,
                    top,
                    top + 0.11,
                    near,
                    far,
                    slope=gradient,
                )
    if k in (7122, 16695):
        a, b, d, _ = PADS[k]
        h = 1.07 if k == 7122 else 1.37
        box(out, a - 0.26, b + 0.26, -0.55, h, d - 0.32, d - 0.09, WALL)
        box(out, a - 0.28, b + 0.28, h, h + 0.08, d - 0.34, d - 0.07)
    center, rotation = pose(k)
    g = np.array(out)
    g[:, :, :3] = g[:, :, :3] @ rotation + center
    g[:, :, 3:6] = g[:, :, 3:6] @ rotation
    return g


def houses(patches):
    seen = set()
    keys = set(REMOVE) | {7220, 7221, 2413, 7376}
    for uid, mat, addr, d in meshes(
        keys, ("houses00", "houses01", "houses02", "houses03")
    ):
        if not len(d) or uid not in keys:
            continue
        n = len(d)
        if mat == "Walls":
            seen.add(uid)
            if uid == 7220:
                d = np.concatenate([d, geometry(uid)])
            elif uid == 7376:
                # Keep nominal 1.10m across the stair, shorten the surplus landing.
                anchor, r = pose(uid)
                p = d[340:469, :, :3]
                local = (p - anchor) @ r.T
                u = local[:, :, 0]
                u[:] = np.where(
                    u < -0.999,
                    -0.56 + (u + 1.0) * 0.924,
                    np.interp(u, [-1.0, -0.7, 0.70], [-0.56, -0.48, 0.70]),
                )
                p[:] = local @ r + anchor
                d = np.concatenate([d, geometry(uid)])
            elif uid == 2413:
                # A pair of double-filled trim outlines at y=3.30 and y=17.95.
                # Reconnect their actual inner/outer edges as a fascia, leave the stair void.
                rings = []
                for a in (2314, 2334):
                    left, right = d[a : a + 2], d[a + 2 : a + 4]
                    assert np.ptp(d[a : a + 4, :, 1]) < 0.001
                    for i, j in ((0, 1), (1, 2), (2, 3), (3, 0)):
                        x, y, z, w = [
                            surface.reshape(-1, 10)[[0, 1, 2, 4][k]]
                            for surface, k in (
                                (left, i),
                                (left, j),
                                (right, j),
                                (right, i),
                            )
                        ]
                        rings.extend([[x, y, z], [z, w, x]])
                d = np.concatenate([d[:2314], d[2318:2334], d[2338:], np.array(rings)])
            elif uid == 7221:
                anchor, r = pose(uid)
                p = d[260:389, :, :3]
                coords = (p - anchor) @ r.T
                coords[:, :, 2] *= 0.9 / 1.1
                p[:] = coords @ r + anchor
            else:
                keep = np.ones(n, bool)
                cut = REMOVE[uid]
                for a, b in zip(cut[::2], cut[1::2]):
                    keep[a:b] = False
                d = d[keep]
        elif uid not in LEVELS:
            continue
        if uid in LEVELS:
            d[:, :, 1] += LEVELS[uid] - GATES[uid][1]
        if mat == "Walls" and uid in REMOVE:
            d = np.concatenate([d, geometry(uid)])
        patches[addr] = ([0, n], [(-1, d.astype("<f4"))])
    assert seen == keys


def clip(out, tri, signed):
    pts = []
    for i, a in enumerate(tri):
        b = tri[i - 1]
        if (signed[i] >= 0) != (signed[i - 1] >= 0):
            pts.append(a + (b - a) * signed[i] / (signed[i] - signed[i - 1]))
        if signed[i] >= 0:
            pts.append(a)
    for i in range(2, len(pts)):
        out.append([pts[0], pts[i - 1], pts[i]])


def yards(patches):
    # Existing two pairs of retaining segments replaced together with the tower ramp.
    patches["town/star/yards00.bin", 5548708] = [0, 40], []
    # Remove the old cross gates in full. Slice only the wall and fence parts
    # at those depths, retaining the timber and masonry on both sides.
    for uid, off, d0, d1 in [
        (7376, 5599517, 0.72, 1.2),
        (7376, 13810652, 0, 1.14),
        (7221, 13855357, 0, 0.94),
        (7221, 6916558, 0.4, 0.94),
        (7220, 7877831, 1.8, 2.16),
        (2413, 6273739, 1.51, 2.05),
        (2413, 10701679, 2.90, 3.22),
    ]:
        name = "town/star/yards00.bin"
        with (GAME / name).open("rb") as f:
            f.seek(off)
            d = np.concatenate(
                [
                    np.frombuffer(dw.packet(f), "<f4").reshape(-1, 3, m)
                    for m in (3, 3, 4)
                ],
                axis=2,
            )
            assert not dw.packet(f)
        anchor, r = pose(uid)
        q = (d[:, :, :3] - anchor) @ r.T
        axis, lo, hi = {
            7376: (2, 10259.8, 10263.1),
            7221: (0, 25074.9, 25078.9),
            7220: (0, 25149.9, 25151.5),
            2413: (0, 25474.8, 25476.8),
        }[uid]
        vals = d[:, :, axis].astype(float)
        hit = (
            (q[:, :, 2].min(1) < d1)
            & (q[:, :, 2].max(1) > d0)
            & (vals.min(1) < hi)
            & (vals.max(1) > lo)
        )
        out = []
        assert hit.any()
        for t, coord in zip(d[hit], vals[hit]):
            if off not in (13810652, 13855357):
                clip(out, t, lo - coord)
                clip(out, t, coord - hi)
        if off not in (13810652, 13855357):
            stone = off in (5599517, 6273739)
            w = 0.155 if stone else 0.056
            for s, k in [(-1, lo), (1, hi)]:
                if uid == 7220 and s > 0:
                    continue  # Existing post at x=25151.62
                center = (d0 + d1) / 2
                u = (k + w * s - anchor[axis] - center * r[2, axis]) / r[0, axis]
                local = []
                b, t = {
                    7376: (-1.36, -0.10),
                    7221: (-1.24, 0.28),
                    7220: (-1.27, 0.09),
                    2413: (-0.21, 1.14),
                }[uid]
                box(
                    local,
                    u - w,
                    u + w,
                    b,
                    t,
                    center - w,
                    center + w,
                    WALL if stone else (115, 83, 56),
                )
                p = np.array(local)
                p[:, :, :3] = p[:, :, :3] @ r + anchor
                p[:, :, 3:6] = p[:, :, 3:6] @ r
                out.extend(p)
        print(uid, off, hit.sum(), len(out))
        ids = np.flatnonzero(hit)
        spans = (
            np.stack(
                [
                    ids[np.r_[True, np.diff(ids) > 1]],
                    ids[np.r_[np.diff(ids) > 1, True]] + 1,
                ],
                axis=1,
            )
            .flatten()
            .tolist()
        )
        patches[name, off] = spans, [(-1, np.array(out, "<f4"))] if out else []


def paving(patches):
    # Some surface patches cover the entire property including its footprint.
    # Refit continuous vertices rather than deleting collision or floating the door.
    for k, layer, offset in [
        (16695, "earth", 1145084),
        (17300, "earth", 1203),
        (7129, "streets", 14690076),
        (7122, "streets", 16865249),
        (7122, "streets", 5225794),
    ]:
        name = f"town/star/{layer}00.bin"
        with (GAME / name).open("rb") as f:
            f.seek(offset)
            d = np.concatenate(
                [
                    np.frombuffer(dw.packet(f), "<f4").reshape(-1, 3, m)
                    for m in (3, 3, 4)
                ],
                axis=2,
            )
        anchor, r = pose(k)
        u, h, v = ((d[:, :, :3] - anchor) @ r.T).transpose(2, 0, 1)
        if k == 16695:
            target = np.where(
                (abs(u) < 4.05) & (v < 0.22) & (v > -13.87), np.minimum(h, -0.17), h
            )
        elif k == 17300:
            target = np.where(
                (abs(u - 0.9) < 4.78) & (v > 5.45) & (v < 6.12), -0.095, h
            )
        elif k == 7129:
            target = np.where(
                (abs(u - 4.83) < 0.8) & (abs(v) < 1.02),
                np.where(v < 0.5, -0.05, -0.12),
                h,
            )
        else:
            target = h - np.where((abs(u) < 0.94) & (abs(v - 0.12) < 0.03), 0.089, 0.0)
        mask = (np.abs(target - h) > 0.0001).any(1)
        assert mask.any()
        parts = d[mask].copy()
        parts[:, :, 1] = target[mask] + anchor[1]
        ids = np.flatnonzero(mask)
        spans = (
            np.stack(
                [
                    ids[np.r_[True, np.diff(ids) > 1]],
                    ids[np.r_[np.diff(ids) > 1, True]] + 1,
                ],
                axis=1,
            )
            .flatten()
            .tolist()
        )
        patches[name, offset] = spans, [(-1, parts)]


def soil():
    atlas = GAME / "terrain/atlas"
    with (atlas / "full.bin").open("rb") as f:
        dem = read(f).reshape(2934, 4668)
    pages = defaultdict(bytearray)
    for k, (a, b, c, d) in PADS.items():
        anchor, r = pose(k)
        east, h, north = anchor
        x, z = np.mgrid[
            int(east) - 20 : int(east) + 20, int(north) - 20 : int(north) + 20
        ].reshape(2, -1)
        u, _, v = r @ np.stack([x - east, x * 0, z - north])
        mask = (
            (u > a - 1.02)
            & (u < b + 1.02)
            & (v > c - 1.02)
            & (v < d + (0.37 if k == 16695 else 0.93))
        )
        x, z = x[mask], z[mask]
        base = map_coordinates(dem, ((z - 3) / 6, (x - 3) / 6), order=1)
        for i, j, y in zip(x, z, base):
            page = f"{(i - 3) // 768}_{(j - 3) // 768}.bin"
            vertex = ((j - 3) % 768) * 769 + (i - 3) % 768
            pages[page] += struct.pack("<If", vertex, h - 0.19 - y)
    (PLACES / "star_ground.bin").write_bytes(
        b"".join(
            struct.pack("<16sI", p.encode(), len(data) // 8) + data
            for p, data in pages.items()
        )
    )


if __name__ == "__main__":
    patches = {}
    houses(patches)
    yards(patches)
    paving(patches)
    soil()
    (PLACES / "star_fronts.bin").write_bytes(encode([], patches))
