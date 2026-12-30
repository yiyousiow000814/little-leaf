"""Restore the surveyed stairs behind the existing Star River exterior shell."""

import itertools
import json
import subprocess

import numpy as np
import shapely as sh
from entry_corridor import GAME, PLACES, corrected, decode, dw, encode

BASE = "4e1b9fef95e2ca9f7f1542a4d141418c73b3ad8d:docs/design/world/codex/星川/房子设计/"
KEYS = {
    183,
    13307,
    13333,
    13400,
    13403,
    17276,
    17301,
    176,
    177,
    178,
    7057,
    2378,
    13336,
    13343,
}


def plans():
    def read(name):
        return json.loads(
            subprocess.check_output(
                ["git", "-c", "gc.auto=0", "show", BASE + name], cwd=GAME.parent
            )
        )

    records = read("大房子/大房子.json") + read("房子/电气街_3.json")
    return {
        h["编号"]: h
        for h in records
        if h["编号"] in KEYS and h["名字"] != "星川中央大楼"
    }


def meshes(keys=KEYS,banks=("houses02", "houses03", "ornaments00")):
    folder = GAME / "town/star"
    prior = [
        decode(PLACES / (name + ".bin"), True)[1]
        for name in ("entries/star", "passage", "star_sills")
    ]
    with (PLACES / "star_lift.bin").open("rb") as lift:
        index = dw.header(lift)
        base = lift.tell()
        for bank in banks:
            stream = folder / (bank + ".bin")
            rows = json.loads((folder / (bank[:-2] + ".json")).read_bytes())["streams"][
                int(bank[-2:])
            ]
            with stream.open("rb") as f:
                for material, owner in rows:
                    addr = stream.relative_to(GAME).as_posix(), f.tell()
                    if bank == "ornaments00" and addr[1] in (2352978, 2428546):
                        owner = 176
                    if owner not in keys and owner not in SLABS:
                        for _ in range(4):
                            f.seek(int.from_bytes(f.read(8)[4:], "little"), 1)
                        continue
                    data = np.concatenate(
                        [
                            np.frombuffer(dw.packet(f), "<f4").reshape(-1, 3, m)
                            for m in (3, 3, 4)
                        ],
                        axis=2,
                    )
                    assert not dw.packet(f)
                    row = index.get(str(addr[1]))
                    if row and len(row) == 4 and row[3] == int(bank[-2:]):
                        lift.seek(base + row[0])
                        n = row[1] * 36
                        raw = dw.packet(lift)
                        data = np.concatenate(
                            [
                                np.frombuffer(b, "<f4").reshape(-1, 3, m)
                                for b, m in zip(
                                    (raw[:n], raw[n : 2 * n], raw[2 * n :]), (3, 3, 4)
                                )
                            ],
                            axis=2,
                        )
                    elif addr in prior[0]:
                        data = corrected(data, prior[0][addr])
                    for layer in prior[1:]:
                        if addr in layer:
                            data = corrected(data, layer[addr])
                    yield owner, material, addr, data


def frame(h):
    p = h["位置"]
    return (
        np.array([p["往右"], p["往屋里"]]),
        np.asarray(p["门面正中"]),
        p["一楼地板海拔"],
    )


def apron(h):
    # On descending out of the cinema the original slab edge dropped .302 m.
    # A single additional 38 cm broad tread halves the rise.
    basis, center, height = frame(h)
    left, right, front, rear, low, high = -1.72, 1.72, -8.38, -8.0, -0.107, -0.107
    points = np.array([[u, v] for v in (front, rear) for u in (left, right)])
    vertices = np.ones((8, 10))
    vertices[:4, [0, 2]] = points @ basis + center
    vertices[:4, 1] = height + np.asarray([low, low, high, high])
    vertices[4:, :3] = vertices[:4, :3]
    vertices[4:, 1] = height - 0.36
    vertices[:, 6:9] = np.array([181, 173, 162]) / 255
    for face in ((0, 1, 3, 2), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)):
        q = vertices[list(face)[::-1]].copy()
        n = np.cross(q[2, :3] - q[0, :3], q[1, :3] - q[0, :3])
        q[:, 3:6] = n / np.linalg.norm(n)
        yield q[[0, 1, 2]]
        yield q[[0, 2, 3]]


def section(data, h, mat):
    owner = h["编号"]
    basis, center, height = frame(h)
    local = (data[:, :, [0, 2]] - center) @ np.linalg.inv(basis)
    rel = data[:, :, 1] - height
    take = np.zeros(len(data), bool)
    output = []
    if owner == 7057 and mat == "StarDetail":
        # Only the +u side has a terrace along its full length on floor 9.
        # Move the misplaced trough intact beside the existing planting.
        take[8116:9832] = True
        q = local[take]
        assert -4.3 < q[:, :, 0].min() and q[:, :, 0].max() < -3.4
        moved = data[take].copy()
        moved[:, :, [0, 2]] += 8.79 * basis[0]
        output.extend(moved)
    elif owner != 7057 and mat in ("Paint", "Walls"):
        if owner == 176 and mat == "Paint":
            # Keep the star tower's central column, fitted to the actual
            # spiral flight, not a 1 m round prop through the treads.
            tube = (np.ptp(rel, axis=1) > 37) & (
                np.linalg.norm(local - [0, 15], axis=2).max(1) < 0.51
            )
            if tube.any():
                assert tube.sum() == 28
                take |= (
                    (np.linalg.norm(local - [0, 15], axis=2).max(1) < 0.51)
                    & (rel.min(1) >= 4.19)
                    & (rel.max(1) <= 42.01)
                )
                assert take.sum() == 42
                core = data[take].copy()
                core[:, :, [0, 2]] = (
                    center + ([0, 15] + (local[take] - [0, 15]) * 0.4) @ basis
                )
                output.extend(core)
        # Only the extra horizontal plates baked by the exterior builder.
        # Use each surveyed ascending flight, leaving the next landing alone.
        cuts = {}
        lo = np.min(local, axis=1)
        hi = np.max(local, axis=1)
        flat = (np.ptp(rel, axis=1) < 0.001) & (rel[:, 0] > 0.4)
        for level in h["里面"]:
            for stair in level.get("楼梯", []):
                if not stair.get("往上"):
                    continue
                floor = level["地板高"]
                top = floor + stair["升高"]
                rect = stair["范围"].copy()
                # The station's 10 cm roof lip and the department store's
                # 50 cm cornice also cover the final riser and its doorway.
                if owner == 13307 and floor == 5 and stair["式"] == "回转":
                    rect[1] -= 0.95
                if owner == 178 and stair["式"] == "回转":
                    if stair["口子"] == "W":
                        rect[0] -= 1.25
                    elif stair["口子"] == "S":
                        rect[1] -= 1.25
                if owner == 176:
                    # Join the outer rim of the last spiral tread (v=14.15)
                    # to the observation ring. Preserve the original plates.
                    rect[1] = 14.21
                cut = sh.Polygon(
                    np.asarray(sh.box(*rect).exterior.coords) @ basis + center
                )
                possible = (
                    flat
                    & (rel[:, 0] > floor + 0.12)
                    & (rel[:, 0] < top + (0.52 if owner == 178 else 0.115))
                )
                possible &= (hi > rect[:2]).all(1) & (lo < rect[2:]).all(1)
                for j in np.flatnonzero(possible):
                    tri = data[j]
                    poly = sh.Polygon(tri[:, [0, 2]])
                    if poly.intersection(cut).area > 1e-7:
                        take[j] = True
                        cuts.setdefault(int(j), []).append(cut)
        if owner == 183 and mat == "Walls":
            # Aquarium cornice plates were baked across the entire footprint
            # at +20 cm above both upper floors. Clip them back to the wall,
            # keeping the exterior ledges and the surveyed stair volumes.
            rim = np.asarray(h["体量"][0]["平面"][0]) @ basis + center
            inside = sh.Polygon(rim).buffer(-0.16, join_style="mitre")
            plate = flat & (np.isclose(rel[:,0],4.4) | np.isclose(rel[:,0],8.1))
            for j in np.flatnonzero(plate):
                poly = sh.Polygon(data[j][:,[0,2]])
                if poly.intersection(inside).area > 1e-7:
                    take[j] = True
                    cuts.setdefault(int(j), []).append(inside)
        for j, regions in cuts.items():
            tri = data[j]
            poly = sh.Polygon(tri[:, [0, 2]])
            keep = poly.difference(sh.union_all(regions))
            sliced = 0
            for t in sh.constrained_delaunay_triangles(keep).geoms:
                face = sh.orient_polygons(t, exterior_cw=not poly.exterior.is_ccw)
                vertices = tri.copy()
                vertices[:, [0, 2]] = np.asarray(face.exterior.coords)[:3]
                area = sh.Polygon(vertices[:, [0, 2]]).area
                if area > 1e-7:
                    output.append(vertices)
                    sliced += area
            assert abs(sliced - keep.area) < 0.11
    if owner == 17301 and mat == "Walls":
        # The car park plinth continues under the road. Its buried outer edge
        # catches downslope rays beyond the finished approach on the way back.
        # Recess only the 5.6 m entrance, with a short return at each side.
        # Preserve the other 39 m of the slab, the actual ramp and the kerb.
        assert np.max(abs(local[4010:4016, :, 1])) < 3.005
        assert np.allclose(local[4010, 0], [-23.0, -3.0], atol=0.003)
        assert np.allclose(local[4014, 1], [23.0, -3.0], atol=0.003)
        take[4010:4016] = True
        path = [
            (-23.0, -3.0),
            (2.0, -3.0),
            (2.7, -1.79),
            (8.3, -1.79),
            (9.0, -3.0),
            (23.0, -3.0),
        ]
        for a, b in itertools.pairwise(path):
            slab = data[4010:4016].copy()
            u, v = local[4010:4016].transpose(2, 0, 1)
            x, z = np.where(u[:, :, None] > 0, b, a).transpose(2, 0, 1)
            slab[:, :, [0, 2]] = (
                np.stack([x, np.where(v < -1, z, 0.0)], axis=2) @ basis + center
            )
            q = slab[4, :, :3]
            normal = np.cross(q[2] - q[0], q[1] - q[0])
            slab[4:, :, 3:6] = normal / np.linalg.norm(normal)
            output.extend(slab)
    if owner == 177 and mat == "Walls":
        output.extend(apron(h))
    if take.any():
        spans = np.flatnonzero(np.diff(np.r_[0, take, 0])).tolist()
        print(owner, mat, take.sum(), len(output))
        if not output:
            return spans, []
        triangles = np.asarray(output, dtype="<f4")
        a, b, c = triangles[:, :, :3].transpose(1, 0, 2)
        normals = np.cross(c - a, b - a)
        assert (np.sum(normals * triangles[:, 0, 3:6], axis=1) > 0).all()
        return spans, [(-1, triangles)]


# House / wall offset / first facade slab triangle / width / depth /
# centre of pedestrian door in facade coordinates / stair width / levels / total rise.
SLABS = {
    7389: (5404478, 834, 11.0, 2.6, 0.0, 1.90, 7, 1.135),
    17310: (5566474, 268, 10.0, 3.0, 2.75, 1.35, 4, 0.650),
}


def stepped_slab(slab, width, depth, door, clear, count, rise):
    origin = slab[0, 2, :3].astype(float)
    along = (slab[0, 1, :3] - origin) / width
    out = (slab[0, 0, :3] - origin) / depth
    up = np.array([0.0, 1.0, 0.0])
    assert (
        np.linalg.norm(slab[1, 1, :3] - (origin + width * along + depth * out)) < 0.004
    )
    assert abs(slab[2, 0, 1] - origin[1] - 0.045) < 0.001
    assert (
        abs(np.linalg.norm(along) - 1.0) < 0.002
        and abs(np.linalg.norm(out) - 1.0) < 0.002
    )
    colour = slab[0, 0, 6:].astype(float)
    left = (width - clear) / 2 + door
    right = left + clear
    top = 0.045
    foundation = top - rise - 0.36
    output = []

    def face(coords, normal, shade=1.0):
        v = np.ones((4, 10))
        v[:, :3] = origin + np.asarray(coords) @ np.array([along, out, up])
        v[:, 6:] = colour
        v[:, 6:9] *= shade
        n = np.cross(v[2, :3] - v[0, :3], v[1, :3] - v[0, :3])
        n /= np.linalg.norm(n)
        if n @ normal < 0:
            v = v[::-1]
            n = -n
        assert n @ normal > 0.98
        v[:, 3:6] = n
        output.extend([v[[0, 1, 2]], v[[0, 2, 3]]])

    def paving(a, b, start, end, y):
        face([(a, start, y), (a, end, y), (b, end, y), (b, start, y)], up)

    def wall(a, b, d, bottom, height, direction):
        face(
            [(a, d, bottom), (a, d, height), (b, d, height), (b, d, bottom)],
            direction,
            0.90,
        )

    def side(x, start, end, bottom, height, direction):
        face(
            [
                (x, start, bottom),
                (x, start, height),
                (x, end, height),
                (x, end, bottom),
            ],
            direction,
            0.90,
        )

    for a, b in ((0.0, left), (right, width)):
        paving(a, b, 0.0, depth, top)
        wall(a, b, depth, foundation, top, out)
    side(0.0, 0.0, depth, foundation, top, -along)
    side(width, 0.0, depth, foundation, top, along)
    wall(0.0, width, 0.0, foundation, top, -out)
    face(
        [
            (0.0, 0.0, foundation),
            (0.0, depth, foundation),
            (width, depth, foundation),
            (width, 0.0, foundation),
        ],
        -up,
    )
    for i in range(count):
        start = 0.0 if i == 0 else depth - (count - i) * 0.30
        end = depth - (count - i - 1) * 0.30
        level = top - i * rise / count
        paving(left, right, start, end, level)
        wall(
            left,
            right,
            end,
            foundation if i == count - 1 else level - rise / count,
            level,
            out,
        )
        if i:
            side(left, start, end, level, top, along)
            side(right, start, end, level, top, -along)
    return np.asarray(output, dtype="<f4")


def build():
    houses = plans()
    records = {}
    keys = set()
    for owner, mat, addr, data in meshes():
        if owner not in KEYS:
            continue
        patch = section(data, houses[owner], mat)
        if patch:
            keys.add(owner)
            records[addr] = patch
    assert keys == KEYS, KEYS - keys
    assert len(records) == 16

    # Insert the two stepped approaches alongside the old repairs.
    # The door centres are local. Reuse both original facade material
    # and slab edges, including the shop's fixed umbrella positions.
    for owner, mat, addr, data in meshes():
        if owner not in SLABS or mat != "Walls":
            continue
        offset, idx, *shape = SLABS[owner]
        if addr != ("town/star/houses03.bin", offset):
            continue
        patch = stepped_slab(data[idx : idx + 12], *shape)
        assert addr not in records
        records[addr] = ([idx, idx + 12], [(-1, patch)])
    assert len(records) == 16 + len(SLABS)
    return encode([], records)


if __name__ == "__main__":
    (PLACES / "star_open.bin").write_bytes(build())
