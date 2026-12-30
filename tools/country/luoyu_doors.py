"""Fit the authored four-panel leaf to the 1 x 2.15 m Luoyu openings.

Run from the repository root. See field_doors.py for the source revision
and GLB parser. Keep both the bronze furniture and the panel moulding sizes.
"""
from pathlib import Path
import struct
import numpy as np

from field_doors import glb, groups, stock

OUTPUT = Path("game/terrain/entries/crafted/luoyu.bin")
PAINT = ["c77a4c", "6f94a8", "8fa67c"]
# Local origin is the pivot of the old streamed outer entry. New front casing
# and pin are 511 mm apart. The visible part of the jamb sits inside the lining.
DEPTH = .380
NARROW = .028


def adapt(part, brass, arrays, triangles):
    v = arrays["POSITION"].astype(float)
    uv = arrays["TEXCOORD_0"].astype(float)
    normals = arrays["NORMAL"]
    colors = np.column_stack([arrays["COLOR_0"], arrays["TEXCOORD_1"][:, 0]])
    # All operations here are translations of rails or their shoulders.
    # In particular, the letter plate must not share the two panel cuts.
    if part == "框":
        if brass:
            v[:, 0] -= .004
        else:
            # Chalky source trims overexpose in the lane light. Keep the grain,
            # soften the outer woodwork and darken only the recessed stop strips.
            for g in groups(v, triangles):
                if v[g, 1].max() < .1:
                    continue
                trim = [.237, .148, .079] if np.ptp(v[g, 0]) > .02 else [.09, .043, .021]
                colors[g, :3] *= trim / colors[g, :3].mean(0)
        v[:, 0] -= np.sign(v[:, 0]) * NARROW / 2
        v[:, 1] -= (v[:, 1] > 1.5) * .006
        v[:, 2] -= (v[:, 2] < -.036) * DEPTH
    else:
        for g in groups(v, triangles):
            centre = v[g].mean(axis=0)
            if brass:
                shift = 0 if centre[0] < .25 else .5 if centre[0] < .67 else 1
                v[g, 0] -= NARROW * shift
                if centre[0] > .944:  # Retract the spring bolt and inset the edge plate.
                    v[g, 0] -= .012 if v[g, 0].max() > .957 - NARROW else .0015
            else:
                v[g, 0] -= np.searchsorted([.27, .68], v[g, 0]) * NARROW / 2
            # The source leaf penetrates its head by 20 mm. Allow 5 mm instead.
            v[g, 1] -= (v[g, 1] > 1.5) * .031
        # Put the local origin exactly on the pin, with 0.2 mm relief.
        v[:, 0] += .006
        v[:, 2] += .004
    if not brass:
        for g in groups(arrays["POSITION"], triangles):
            # Compensate for changing panel lengths at the original UV scale.
            p = arrays["POSITION"][g]
            change = v[g] - p
            if not np.any(np.ptp(change, axis=0) > 1e-5):
                continue
            fit = np.linalg.lstsq(p - p.mean(axis=0), uv[g] - uv[g].mean(axis=0), rcond=.001)[0]
            uv[g] += (change - change.mean(axis=0)) @ np.clip(fit, -1., 1.)
    return v, normals, uv, colors, triangles


def write_mesh(output, pieces):
    faces = []
    total = 0
    for v, _, _, _, triangles in pieces:
        faces.append(triangles.astype(np.int32)[:, [0, 2, 1]] + total)
        total += len(v)
    output.write(struct.pack("<II", total, 3 * sum(map(len, faces))))
    for values in list(zip(*pieces))[:4]:
        output.write(np.vstack(values).astype("<f4").tobytes())
    output.write(np.vstack(faces).astype("<i4").tobytes())


def inner_pair(output, frame, thin):
    # Reuse the exact light-door board cuts. The two jamb depths keep one
    # shared leaf. The fixed pin is in the casing, not in the door edge.
    for index in (frame, frame + 1):
        if not thin and index != frame:
            continue
        v, n, uv, colors, faces = pieces(index)
        brass = colors[:, 3] < .5
        if index == frame:
            v[brass, 0] -= .004
        else:
            for g in groups(v, faces):
                if brass[g[0]] and v[g, 0].mean() > .920:
                    v[g, 0] -= .012 if v[g, 0].max() > .932 else .0015
            v[:, 0] += .006
            v[:, 2] += .004
        write_mesh(output, [(v, n, uv, colors, faces)])


def pieces(index):
    with OUTPUT.with_name("parts.bin").open("rb") as stream:
        for _ in range(index):
            n, count = struct.unpack("<II", stream.read(8))
            stream.seek(n * 48 + count * 4, 1)
        n, count = struct.unpack("<II", stream.read(8))
        attrs = [np.frombuffer(stream.read(4 * n * d), "<f4").reshape(-1, d).copy()
                 for d in (3, 3, 2, 4)]
        faces = np.frombuffer(stream.read(4 * count), "<i4").reshape(-1, 3)
    return (*attrs, faces[:, [0, 2, 1]])


def main():
    parts = {"框": [], "门扇": []}
    for name, brass, _, arrays, faces in glb("普通住家门"):
        parts[name].append(adapt(name, brass, arrays, faces))
    assert sum(len(piece[-1]) for part in parts.values() for piece in part) == 10594
    frame = parts["框"]
    stock(frame, [0, 2.1, -.446], [.93, .032, .023])
    stock(frame, [0, .033, -.446], [.93, .015, .019])
    # Continue the old reveal through the thicker wall. Conceal the edge of
    # the old rectangular mesh behind the profiled outer trim.
    for side in [-1, 1]:
        stock(frame, [side * .483, 1.06, -.228], [.043, 2.10, .458])
    stock(frame, [0, 2.136, -.228], [.95, .058, .457])
    leaf, handle = parts["门扇"]
    v, normals, uv, colors, faces = leaf
    variation = colors[:, :3] / colors[:, :3].mean(axis=0)
    # Join the rebated panel corners behind their roundovers. Otherwise each
    # of the sixteen mitres leaves a very narrow line of sight in the source.
    tenons = []
    for x in [-.349, -.0455, .0455, .349]:
        stock(tenons, [.467 + x, 1.123, .026], [.009, 1.767, .004])
    with OUTPUT.open("wb") as output:
        write_mesh(output, frame)
        for i, paint in enumerate([*PAINT, PAINT[1]]):
            srgb = np.frombuffer(bytes.fromhex(paint), dtype="u1") / 255.
            colors[:, :3] = variation * ((srgb + .055) / 1.055) ** 2.4
            fitting = handle
            if i == 3:
                # Rehang the mail flap on the street side for the outward opening.
                p, normal, tex, tint, indices = (a.copy() for a in handle)
                flap = (p[:, 0] > .25) & (p[:, 0] < .65)
                p[flap, 2] = .052 - p[flap, 2]
                normal[flap, 2] *= -1
                indices[flap[indices[:, 0]]] = indices[flap[indices[:, 0]]][:, [0, 2, 1]]
                fitting = p, normal, tex, tint, indices
            write_mesh(output, [(v, normals, uv, colors, faces), fitting, *tenons])
        inner_pair(output, 4, True)
        inner_pair(output, 8, False)


if __name__ == "__main__":
    main()
