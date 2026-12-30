"""Rebuild the local 6 m mesh cuts, without changing the terrain atlas."""

import argparse
import csv
import json
import math
import struct
import subprocess
import zlib
from pathlib import Path

import crane_moat
import numpy as np
import shapely as sh
import topo
from check_replant_water import triangles
from places import ROOT, compress, read
from scipy.ndimage import map_coordinates

DOC = ROOT.parent / "docs/design/godot3d/homes/close48/moat"
OUT = ROOT / "terrain/places/moat48.bin"
REV = "f26bba94"


def source(dest):
    for town, paths in [
        (
            "白鹤城",
            [
                "地图/地块.geojson",
                "地图/线状物.geojson",
                "地图/水面高度图_16位.png",
                "地图/桥和隧道.geojson",
                "地图/道路高度.json",
            ],
        ),
        ("鹿鸣原", ["鹿影塔/鹿影塔.json", "地图/房子.geojson", "地图/小物件.geojson"]),
    ]:
        for path in paths:
            file = dest / town / path
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_bytes(
                subprocess.check_output(
                    [
                        "git",
                        "-c",
                        "gc.auto=0",
                        "show",
                        f"{REV}:docs/design/world/codex/{town}/{path}",
                    ]
                )
            )


def table(name, columns, values):
    with (DOC / name).open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(columns.split())
        w.writerows(values)


def geometry(dest):
    topo._dir = dest / "白鹤城/地图"
    topo.plots = list(topo._rows("地块"))
    earth = json.loads((ROOT / "town/crane/earth.json").read_bytes())
    topo.bounds = (*earth["origin"], *np.add(earth["origin"], earth["size"]))
    return list(crane_moat.reaches(topo)), [
        line
        for props, line in topo._rows("线状物")
        if props.get("name") == "护城河的拦水石"
    ]


def cut(tri, signed, side):
    """Clip a triangle in both half spaces; the two cut edges hide in the stone."""
    result = []
    for i in range(3):
        if signed[i] * signed[i - 1] < 0:
            result.append(
                tri[i - 1]
                + signed[i - 1] / (signed[i - 1] - signed[i]) * (tri[i] - tri[i - 1])
            )
        if signed[i] * side >= 0:
            result.append(tri[i])
    return [[result[0], result[k - 1], result[k]] for k in range(2, len(result))]


def outlets(sills, zones):
    folder = ROOT / "town/crane"
    parts = json.loads((folder / "yards.json").read_bytes())["streams"][0]
    changes = {}
    emit = []
    core_count = np.zeros(len(sills), dtype=int)
    with (folder / "yards00.bin").open("rb") as f:
        for kind, owner in parts:
            offset = f.tell()
            raw = read(f, kind == "Stone")
            for j in range(3):
                read(f, False)
            if kind != "Stone":
                continue
            v = raw.reshape(-1, 3)
            for k, line in enumerate(sills):
                a, b = np.array(line.coords)
                centre = (a + b) * 0.5
                axis = (b - a) / line.length
                normal = axis[::-1] * [1, -1]
                dist = v[:, ::2] - centre
                along = np.abs(dist @ axis)
                side = np.abs(dist @ normal)

                high, low = sorted(
                    [h for g, h in zones if g.distance(line.centroid) < 0.08],
                    reverse=True,
                )
                if any(
                    g.contains(sh.Point(centre + normal)) and h == high
                    for g, h in zones
                ):
                    normal = -normal
                total = line.length + 0.74
                count = math.ceil(total / 1.22)
                width = (3 if count % 2 else 4) * total / count
                # Only the middle 3 or 4 capstones and the top edge of the
                # lower block courses are lowered. The hidden rectangular
                # core must also sit below the pool, including its end vertices.
                core = (
                    (np.abs(along - total * 0.5) < 0.003)
                    & (np.abs(side - 0.135) < 0.003)
                    & (np.abs(v[:, 1] - high - 0.26) < 0.001)
                )
                columns = (
                    (along < width * 0.5)
                    & (side < 0.18)
                    & (v[:, 1] > high + 0.20)
                    & (v[:, 1] < high + 0.35)
                )
                index = np.flatnonzero(core | columns)
                if not len(index):
                    continue
                core_count[k] += core.sum()
                changes.setdefault(str(offset), [len(v), []])[1].extend(index.tolist())
                if not np.any(columns):
                    continue
                assert columns.sum() == (3 if count % 2 else 4) * 72, (k, columns.sum())
                emit.append([k + 1, *centre, *normal, width, high, low])
    assert len(emit) == 13 and np.all(core_count == 18)
    emit.sort()
    table("outlets.csv", "sill x z flow_x flow_z opening_m high_m low_m", emit)
    return {"profiles": emit, "adjust": changes}


def bake(dest):
    zones, sills = geometry(dest)
    assert len(zones) == len(sills) == 13
    with (ROOT / "terrain/atlas/full.bin").open("rb") as f:
        read(f, False)
        water, flow = [read(f).reshape(2934, 4668) for _ in range(2)]
        wet = read(f).view("u1").reshape(water.shape)
    j, i = np.indices((232, 228))
    x, z = 25107 + 6 * i, 11247 + 6 * j
    survey = []
    for k, (zone, level) in enumerate(zones):
        mask = sh.contains_xy(zone, x, z)
        at = z[mask] // 6, x[mask] // 6
        assert np.all(wet[at] == 255)
        assert np.max(np.abs(water[at] - level)) < 0.001
        assert np.max(np.abs(flow[at] - level)) < 0.001
        survey.append([k + 1, "outer" if k < 8 else "inner", level, mask.sum()])
    table("pools.csv", "pool ring map_m samples", survey)
    stones = np.concatenate(
        list(triangles(ROOT / "town/crane", "yards", "Stone"))
    ).reshape(-1, 3)
    cells = {}
    notes = []
    for k, line in enumerate(sills):
        a, b = np.array(line.coords)
        normal = (b - a)[::-1] * [1, -1] / line.length
        mid = (a + b) * 0.5
        sides = {}
        for side in [-1, 1]:
            target = sh.Point(mid + normal * side)
            (level,) = [h for g, h in zones if g.contains(target)]
            sides[side] = level
        low, high = sorted(sides.values())
        # Both edges of the cap and its side blocks must span the surveyed cut.
        delta = stones[:, ::2] - mid
        width = np.abs(delta @ normal)
        along = np.abs(delta @ ((b - a) / line.length))
        rows = stones[(width < 0.19) & (along < line.length / 2 + 0.38)]
        cap = rows[np.abs(rows[:, 1] - high - 0.334) < 0.005]
        assert len(cap) > 40 and rows[:, 1].min() < low
        assert np.all(
            np.min(np.linalg.norm(cap[:, None, ::2] - [a, b], axis=2), axis=0) < 0.45
        )
        lo, hi = (
            np.floor((np.minimum(a, b) - 16 - 3) / 6).astype(int),
            np.ceil((np.maximum(a, b) + 16 - 3) / 6).astype(int),
        )
        old, new, error = 0, 0, 0.0
        for ix in range(lo[0], hi[0]):
            for iz in range(lo[1], hi[1]):
                for half, corners in enumerate(
                    [[[0, 0], [1, 0], [0, 1]], [[0, 1], [1, 0], [1, 1]]]
                ):
                    idx = np.asarray(corners) + [ix, iz]
                    u = tuple(idx.T[::-1])
                    if not np.any(wet[u]):
                        continue
                    tri = idx * 6.0 + 3.0
                    if line.distance(sh.Point(tri.mean(axis=0))) > 10.0:
                        continue
                    signed = (tri - a) @ normal
                    if np.ptp(flow[u]) < 0.001 and (
                        signed.min() > 0 or signed.max() < 0
                    ):
                        continue
                    # All vertices are displaced by the original runoff texture.
                    # Counter the bilinear contribution only on the two split lips.
                    parts = []
                    for side, level in sides.items():
                        for face in cut(tri, signed, side):
                            # Match float32 X spacing at the moat on both axes.
                            # This keeps shared diagonal cuts exactly collinear.
                            xy = (np.rint(np.asarray(face) * 512.0) / 512.0).astype("f")
                            bias = map_coordinates(
                                flow, (xy.astype(float).T[::-1] - 3) / 6, order=1
                            )
                            parts.append(
                                np.column_stack([xy[:, 0], level - bias, xy[:, 1]])
                            )
                    area = sum(sh.Polygon(v[:, ::2]).area for v in parts)
                    error = max(error, abs(area - 18.0))
                    assert abs(area - 18.0) < 0.009
                    key = (ix, iz, half)
                    assert key not in cells
                    cells[key] = parts
                    old += 1
                    new += len(parts)
        assert new > old > 0
        notes.append(
            [
                k + 1,
                *a,
                *b,
                low,
                high,
                round(cap[:, 1].mean(), 3),
                old,
                new,
                round(error, 6),
            ]
        )
    table(
        "sills.csv",
        "sill x1 z1 x2 z2 low_m high_m cap_m before after max_area_error_m2",
        notes,
    )
    pages = sorted({(x // 32, z // 32) for x, z, h in cells})
    layout = outlets(sills, zones)
    raw = bytearray(compress(json.dumps(layout, separators=(",", ":")).encode()))
    for x, z in pages:
        vertices, faces = [], []
        origin = np.array([x * 192 + 3, 0, z * 192 + 3])
        for j in range(33):
            for i in range(33):
                vertices.append([6 * i, 0, 6 * j])
                if i == 32 or j == 32:
                    continue
                a = 33 * j + i
                for half, face in enumerate(
                    [[a, a + 1, a + 33], [a + 33, a + 1, a + 34]]
                ):
                    if (x * 32 + i, z * 32 + j, half) not in cells:
                        faces.append(face)
        for (ix, iz, _), parts in cells.items():
            if ix // 32 == x and iz // 32 == z:
                for part in parts:
                    k = len(vertices)
                    vertices.extend(part - origin)
                    faces.append([k, k + 1, k + 2])
        raw.extend(struct.pack("<HH", origin[0], origin[2]))
        raw.extend(compress(np.asarray(vertices, dtype="<f4").tobytes()))
        raw.extend(compress(np.asarray(faces, dtype="<i4").tobytes()))
    OUT.write_bytes(raw)
    print("pages", len(pages), "cells", len(cells), "bytes", len(raw))


def verify_mesh(dest):
    """Measure the emitted triangles in world coordinates, not just the cut plan."""
    _, sills = geometry(dest)
    with (ROOT / "terrain/atlas/full.bin").open("rb") as f:
        read(f, False)
        read(f, False)
        flow = read(f).reshape(2934, 4668)
    mesh = []
    with OUT.open("rb") as f:
        _, packed = struct.unpack("<II", f.read(8))
        layout = json.loads(zlib.decompress(f.read(packed)))
        while origin := f.read(4):
            x, z = struct.unpack("<HH", origin)
            verts = read(f).reshape(-1, 3).astype(float) + [x, 0, z]
            uv = (verts[:, ::2].T - 3.0) / 6.0
            verts[:, 1] += map_coordinates(flow, uv[::-1], order=1)
            index = read(f).view("<i4").reshape(-1, 3)
            tile = verts[index]
            cells = sh.polygons(tile[:, :, [0, 2]])
            assert np.min(sh.area(cells)) > 0.0
            assert np.all(sh.is_ccw(sh.get_exterior_ring(cells)))
            assert abs(sh.area(sh.union_all(cells)) - 192**2) < 0.00001
            assert abs(sh.area(cells).sum() - 192**2) < 0.00001
            mesh.append(tile)
    mesh = np.concatenate(mesh)
    heights = []
    from check_deertower import clearances

    for record, line in zip(layout["profiles"], sills):
        k, x, z, nx, nz, width, high, low = record
        points = []
        for d, h in [(-0.45, high), (0.45, low)]:
            for u in np.linspace(-0.45, 0.45, 51):
                origin = np.array([x, z]) + np.array([nx, nz]) * d
                p = origin + u * np.array([nz, -nx]) * line.length
                points.append([*p, h])
        mesh_local = mesh[np.linalg.norm(mesh.mean(1)[:, ::2] - [x, z], axis=1) < 25]
        delta, _ = clearances(mesh_local[:, :, [0, 2, 1]], np.asarray(points))
        assert np.abs(delta).max() < 0.001, (k, np.abs(delta).max())
        heights.append(
            [
                k,
                len(points),
                round(np.abs(delta).max(), 8),
                round(width, 4),
                round(high - 0.05, 3),
            ]
        )
    table("verify.csv", "sill samples max_error_m mouth_m lip_m", heights)
    print(
        "grid",
        len(mesh),
        "triangles, no planar holes/overlap, max height error",
        max(v[2] for v in heights),
    )
    from scipy.spatial import cKDTree

    antler = ROOT / "town/antler"
    fixtures = json.loads((antler / "fixtures.json").read_bytes())
    source_lamps = json.loads((dest / "鹿鸣原/地图/小物件.geojson").read_bytes())[
        "features"
    ]

    def coords(kind):
        return np.array(
            [
                f["geometry"]["coordinates"]
                for f in source_lamps
                if f["properties"]["kind"] == kind
            ]
        )

    props = np.concatenate(list(triangles(antler, "fixtures", "Props"))).reshape(-1, 3)
    pos = coords("toro")
    lamps = coords("lowlamp")
    assert len(pos) == fixtures["counts"]["toro"] == 84
    assert len(lamps) == fixtures["counts"]["lowlamp"] == 54
    assert cKDTree(props[:, ::2]).query(pos)[0].max() < 0.002
    gap = cKDTree(pos).query(lamps)[0]
    assert gap.min() >= 4.0
    print("old stone", len(pos), "new lanterns", len(lamps), "min spacing", gap.min())


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("work", type=Path)
    args = p.parse_args()
    DOC.mkdir(parents=True, exist_ok=True)
    source(args.work)
    bake(args.work)
    verify_mesh(args.work)
