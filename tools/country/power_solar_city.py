"""Keep the live carport material, panel colours and full 124-face footprint per bay."""

import csv
import json
import math
import struct
import zlib
from collections import defaultdict
from pathlib import Path

import numpy as np
import power_solar_audit as audit
from power_solar_audit import block, home, plan, town_solar
from scipy.spatial import cKDTree


# Execute after power_solar_audit.py. Retain the input file indices for split cells.
def shells():
    frames = list(town_solar())
    byarea = defaultdict(list)
    for idx, (slug, mid, _, u) in enumerate(frames):
        byarea[slug].append(idx)
    keep = defaultdict(list)
    for slug in byarea:
        points = np.array([frames[i][1] for i in byarea[slug]])
        tree = cKDTree(points[:, [0, 2]])
        path = Path("game/town") / slug / "town_traffic.json"
        for j, batches in enumerate(json.loads(path.read_bytes())["streams"]):
            fn = path.parent / f"town_traffic{j:02d}.bin"
            with fn.open("rb") as f:
                for material, _ in batches:
                    off = f.tell()
                    take = material == "traffic"
                    data = [block(f, not take or ch % 2) for ch in range(4)]
                    if not take:
                        continue
                    v = data[0].reshape(-1, 3, 3).astype("float64")
                    c = (
                        (data[2].reshape(-1, 3, 4)[:, 0, :3] * 255)
                        .round()
                        .astype("int32")
                    )
                    rgb = c[:, 0] * 65536 + c[:, 1] * 256 + c[:, 2]
                    sel = np.flatnonzero(
                        np.isin(rgb, [0x375574, 0x355271, 0x435F79, 0x384744, 0x79908B])
                    )
                    if not len(sel):
                        continue
                    for i, subset in enumerate(
                        tree.query_ball_point(v[sel].mean(1)[:, [0, 2]], 3.5)
                    ):
                        for z in subset:
                            idx = byarea[slug][z]
                            _, mid, _, u = frames[idx]
                            grid = v[sel[i]] - mid
                            xx = grid @ u
                            zz = grid @ np.cross(u, [0, 1, 0])
                            yy = grid[:, 1]
                            c = int(rgb[sel[i]])
                            if c == 0x384744:
                                if (
                                    np.max(abs(xx)) > 2.15
                                    or np.max(abs(zz)) > 2.4
                                    or min(abs(zz)) < 2.25
                                ):
                                    continue
                                if not (
                                    np.isclose(yy.max(), -0.1485, atol=0.004)
                                    or np.isclose(yy.max(), -0.3295, atol=0.004)
                                    or np.isclose(yy.max(), -0.194, atol=0.004)
                                    or yy.max() < -1
                                ):
                                    continue
                            elif c == 0x79908B:
                                if (
                                    (abs(yy + 0.075) > 0.071).any()
                                    or np.max(abs(xx)) > 2.15
                                    or np.max(abs(zz)) > 2.49
                                ):
                                    continue
                            else:
                                if (
                                    (abs(yy) > 0.01).any()
                                    or np.max(abs(xx)) > 2.11
                                    or np.max(abs(zz)) > 2.43
                                ):
                                    continue
                            keep[idx].append(
                                (
                                    fn.relative_to("game").as_posix(),
                                    off,
                                    len(v),
                                    int(sel[i]),
                                    c,
                                    v[sel[i]],
                                )
                            )
    return frames, keep


frames, keep = shells()


def city_pavement(frames):
    layers = defaultdict(list)
    for i, (slug, mid, _, u) in enumerate(frames):
        layers[slug].append(i)
    result = defaultdict(list)
    for slug, items in layers.items():
        sensors = np.array([frames[i][1] for i in items])
        for kind in ["streets", "earth"]:
            q = Path("game/town") / slug / (kind + ".json")
            for j, batches in enumerate(json.loads(q.read_bytes())["streams"]):
                with q.with_name(f"{kind}{j:02d}.bin").open("rb") as f:
                    for mat, _ in batches:
                        take = mat in (
                            "Herringbone",
                            "Paving",
                            "Path",
                            "Asphalt",
                            "Marking",
                            "Sidewalk",
                            "Kerb",
                            "Drain",
                            "SandRoad",
                            "PebbleWide",
                            "Pebble",
                            "Shipboard",
                            "ShellStone",
                            "TideStone",
                        )
                        v, _, _, _ = [
                            block(f, not take or chan > 0) for chan in range(4)
                        ]
                        if not take or not len(v):
                            continue
                        pts = v.reshape(-1, 3)
                        nearby = np.flatnonzero(
                            (
                                (sensors[:, [0, 2]] >= pts.min(0)[[0, 2]] - 4)
                                & (sensors[:, [0, 2]] <= pts.max(0)[[0, 2]] + 4)
                            ).all(1)
                        )
                        if not len(nearby):
                            continue
                        v = pts.reshape(-1, 3, 3)
                        low = v.min(1)
                        high = v.max(1)
                        for idx in nearby:
                            ref = sensors[idx]
                            mask = (
                                (low <= ref + [4, -1.0, 4])
                                & (high >= ref - [4, 5.0, 4])
                            ).all(1)
                            if mask.any():
                                result[items[idx]].append(v[mask])
    return result


audit.sheets = city_pavement(frames)
plans = []
for i, (slug, mid, _, u) in enumerate(frames):
    assert len(keep[i]) == 124, (i, slug)
    # Recover the survey direction from all 4x5 modules, not a single 0.8 m edge.
    cells = np.array(
        [
            vv
            for fn, offset, length, idx, rgb, vv in keep[i]
            if rgb not in (0x384744, 0x79908B)
        ]
    ).reshape(20, 6, 3)
    axes = np.array(
        [
            next(q for q in (cell - cell[0]) if abs(np.linalg.norm(q) - 0.814) < 0.004)
            for cell in cells
        ]
    )
    direction = axes.mean(axis=0)
    u = direction / np.linalg.norm(direction)
    a = math.atan2(u[2], u[0])
    zaxis = np.cross(u, [0, 1, 0])
    x, y, z = mid
    y -= 3.409
    # Top bearing heights from the four original post feet
    posts = np.array(
        [vv for fn, offset, length, idx, rgb, vv in keep[i] if rgb == 0x384744]
    ).reshape(-1, 3)
    supports = []
    for u1 in (-1.992, 1.992):
        for v1 in (-2.329, 2.329):
            center = mid + u * u1 + zaxis * v1
            mask = np.linalg.norm((posts - center)[:, [0, 2]], axis=1) < 0.1
            supports.append(posts[mask, 1].min() + 0.045)
    row = [x, y, z, a, *supports, np.ptp(supports), 0, 0]
    profile, metrics = plan(i, row)
    plans.append((i, slug, row, profile, metrics))


def original():
    path = Path("game/terrain/crossings")
    offset, size, _ = json.loads((path / "index.json").read_bytes())["meshes"]["solcan"]
    with (path / "library.bin").open("rb") as f:
        f.seek(offset)
        return (
            np.frombuffer(zlib.decompress(f.read(size)), dtype="<f4", count=124 * 9)
            .reshape(-1, 3, 3)
            .astype("float64")
        )


template = original()


def rebuild(i, row, r):
    x, y, z, a = row[:4]
    c, s = np.cos(a), np.sin(a)
    basis = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    modules = {}
    for fn, offset, length, idx, rgb, vv in keep[i]:
        if rgb in (0x384744, 0x79908B):
            continue
        ux, _, uz = ((vv - [x, y, z]) @ basis.T).mean(0)
        cell = round(ux / 0.844 + 2) + 5 * round(uz / 1.216 + 1.5)
        assert modules.setdefault(cell, rgb) == rgb
    assert len(modules) == 20
    vs = []
    cs = []

    def add(faces, color=0x384744):
        cs.extend([color] * len(faces))
        vs.append(faces)

    split = r[0]
    dim = 0 if split == 1 else 2
    radius = 2.14 if split == 1 else 2.477
    for j, start in enumerate((0, 12, 36, 48)):
        post = template[start : start + 12].copy()
        h = r[5 + int(post[0, 0, dim] > 0)] + 0.136
        post[:, :, 1] = np.where(post[:, :, 1] < 0, r[1 + j], h)
        add(post)
    for side in range(2 if split else 1):
        sign = 1 if side else -1
        soffit = r[5 + side]
        edge = sign * (radius + 0.15) * 0.5
        for tri in [24, 60, 72]:
            if split == 2 and ((tri == 24 and side == 1) or (tri == 60 and side == 0)):
                continue
            beam = template[tri : tri + 12].copy()
            if split == 1 or (split == 2 and tri == 72):
                beam[:, :, dim] = edge + beam[:, :, dim] * (radius - 0.15) / (
                    2 * radius
                )
            beam[:, :, 1] += soffit - 3.0795
            if tri != 72:
                beam[:, :, 1] += (beam[:, :, 1] > soffit + 0.05) * 0.007
            add(beam, 0x384744 if tri != 72 else 0x79908B)
        if split == 2:
            for dx in (-1.992, 1.992):
                old = template[24:36]
                arm = np.stack(
                    [
                        dx - (old[:, :, 2] + 2.329),
                        old[:, :, 1] - 3.0795 + soffit + 0.007,
                        sign * 1.2125 + old[:, :, 0] * 2.125 / 4.28,
                    ],
                    axis=-1,
                )
                add(arm)
        for cell in range(20):
            module = template[84 + cell * 2 : 86 + cell * 2].copy()
            if split:
                seam = -0.422 if split == 1 else 0.0
                first = cell % 5 < 2 if split == 1 else cell < 10
                if first != (side == 0):
                    continue
                low, high = (-radius, seam) if first else (seam, radius)
                module[:, :, dim] = edge + (module[:, :, dim] - (low + high) * 0.5) * (
                    radius - 0.15
                ) / (high - low)
            module[:, :, 1] += soffit - 3.0795
            add(module, modules[cell])
    pts = np.concatenate(vs) @ basis + [x, y, z]
    normal = np.cross(pts[:, 2] - pts[:, 0], pts[:, 1] - pts[:, 0])
    assert np.linalg.norm(normal, axis=1).min() > 0.00001
    normal /= np.linalg.norm(normal, axis=1)[:, None]
    paint = np.array([[v >> 16, v >> 8 & 255, v & 255, 255] for v in cs]) / 255
    return pts, np.repeat(normal[:, None, :], 3, 1), np.repeat(paint[:, None, :], 3, 1)


def export_cities():
    remove = defaultdict(lambda: defaultdict(dict))
    add = defaultdict(list)
    records = []
    for i, slug, row, r, m in plans:
        assert m[8] >= 2.5 and m[9] >= 0.074
        counts = defaultdict(int)
        for path, off, n, idx, rgb, p in keep[i]:
            # Olive's traffic stream has no 388093 entry in the live atlas.
            # Keep complete rows with the nearest active traffic cell instead.
            if slug == "olive" and off == 388093:
                counts[path, 365033 if row[2] < 9700 else 547535] += 1
                continue
            assert idx not in remove[path][off]
            remove[path][off][idx] = p.astype("<f4").tobytes()
            counts[path, off] += 1
        dest = max(counts, key=counts.get)
        remove[dest[0]][dest[1]]
        add[dest].append(rebuild(i, row, r))
        records.append(
            [slug, *np.round(row[:4], 6), *m, *np.round(np.array(r[1:5]) + row[1], 4)]
        )
    with (home / "town_sections.csv").open("w", encoding="utf8", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(
            [
                "town",
                "x",
                "y",
                "z",
                "yaw",
                "paving_near",
                "span_m",
                "split_axis",
                "peak1",
                "peak2",
                "clearance_before",
                "soffit1",
                "soffit2",
                "clearance_after",
                "embed_min",
                "foot_mm",
                "foot_pm",
                "foot_mp",
                "foot_pp",
            ]
        )
        out.writerows(records)
    with Path("game/terrain/power/solar/streets.bin").open("wb") as f:

        def u(n):
            f.write(struct.pack("<I", n))

        for path, stream in sorted(remove.items()):
            u(len(path.encode()))
            f.write(path.encode())
            u(len(stream))
            for off, faces in sorted(stream.items()):
                ids = np.array(sorted(faces))
                runs = (
                    np.split(ids, np.flatnonzero(np.diff(ids) > 1) + 1)
                    if len(ids)
                    else []
                )
                u(off)
                u(len(runs))
                for run in runs:
                    u(run[0])
                    u(len(run))
                    f.write(faces[run[0]] + faces[run[-1]])
                for channel in range(3):
                    values = add[path, off]
                    raw = (
                        np.concatenate([v[channel] for v in values])
                        .astype("<f4")
                        .tobytes()
                        if values
                        else b""
                    )
                    packed = zlib.compress(raw, 6) if raw else b""
                    u(len(raw))
                    u(len(packed))
                    f.write(packed)
    print(
        "Town groups",
        len(remove),
        "batches",
        sum(map(len, remove.values())),
        "rows",
        len(records),
        "stepped",
        sum(int(bool(row[7])) for row in records),
        "min clearance",
        min(row[13] for row in records),
    )


export_cities()

with Path("game/terrain/power/solar/city.json").open(
    "w", encoding="utf8", newline="\n"
) as f:
    json.dump(
        [[*np.round(row[:4], 7), p] for i, slug, row, p, m in plans],
        f,
        separators=(",", ":"),
    )
    f.write("\n")
