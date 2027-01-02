"""Fit the two bamboo arches and the entrance of the flute maker's house.

Run after entry_lintels.py. Only the bamboo entry overlay is written, not
the buildings, indoor geometry or map. Fail closed if the source changes.
"""
import hashlib
import json

import numpy as np
from entry_arch import PLACES, entry, replace, timber
from entry_audit import decode
from entry_finish import encode

BANK = PLACES / "entries/bamboo.bin"
SOURCE = "town/bamboo/houses00.bin"
HOUSE = "12961"
# Source intervals belong to the *side* arch of the same house. In particular,
# the ribs at either end share the Joinery stream with the other barrel vault.
SIDE = {
    639232: [(36, 58)],
    640991: [(52, 104)],
    642548: [(218, 304), (2446, 2626), (2866, 3046)],
    683855: [(72, 144)],
    686474: [(0, 52)],
}
OFFSETS = set(SIDE) | {611559, 686244}


def parts():
    folder = entry.ROOT / "game"
    stream = entry.places.read_json((folder / SOURCE).with_name("houses.json"))["streams"][0]
    with (folder / SOURCE).open("rb") as fp:
        for name, owner in stream:
            offset = fp.tell()
            if offset not in OFFSETS:
                for _ in range(4):
                    entry.places.read(fp, False)
                continue
            assert str(owner) == HOUSE
            xyz, normals, colors = (entry.places.read(fp) for _ in range(3))
            assert not entry.places.read(fp, False)
            yield offset, np.column_stack((xyz.reshape(-1, 3), normals.reshape(-1, 3),
                                           colors.reshape(-1, 4))).reshape(-1, 3, 10)


def main():
    raw = (entry.ROOT / "game" / SOURCE).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == "42b01dee4a0e333d0d33e9e1f83c85cc5c36e60f99483348dbbd48d612a369e2"
    gates, patches = decode(BANK, True)
    idx, gate = next((n, g) for n, g in enumerate(gates) if g[0] == HOUSE)
    _, x, y, z, c, s, width, *_ = gate
    origin = np.array([x, y, z])
    basis = np.array([[c, 0., s], [0., 1., 0.], [s, 0., -c]])
    gate[8:] = [1]  # Slide towards +u. An inward swing collides with the two risers.

    def local(t):
        return (t[..., :3] - origin) @ basis.T

    def detail(*args):
        return timber(origin, basis, *args)

    leaves = []
    seen = set()
    for offset, batch in parts():
        seen.add(offset)
        key = SOURCE, offset
        _, old = patches[key]
        assert all(k in (-1, idx) for k, _ in old)
        skip = np.zeros(len(batch), bool)
        still = []
        moving = []
        for start, stop in SIDE.get(offset, []):
            # Two original rooms end at -1.05 and -0.65 in door axes.
            # Return the inner edge of the side vault to the wall cavity,
            # tapering into the existing curve. Keep both outer walls fixed.
            section = batch[start:stop]
            u = local(section)[..., 0]
            mask = (u > -1.05).any(axis=1)
            skip[start:stop] = mask
            strip = section[mask].copy()
            shift = -.71 * np.maximum(u[mask] + 1.05, 0.)
            # The second arch has a 120 mm vertical reveal. Compression
            # leaves only 3 mm of it near the vertical spring line. Let
            # the outer skin lap over the soffit, inside the end ribs.
            if offset == 686474:
                shift += .016 * np.clip((u[mask] + 1.05) / .45, 0., 1.)
            strip[..., :3] += shift[..., None] * basis[0]
            # Transform the normals on bent faces, retaining their winding.
            for original, changed in zip(section[mask], strip):
                def normal(t):
                    a, b, d = t[:, :3].astype(float)
                    return np.cross(b-a, d-a)
                before, after = normal(original), normal(changed)
                if np.linalg.norm(after) > 1e-8:
                    after /= np.linalg.norm(after)
                    sign = np.where(original[:, 3:6] @ before < 0., -1., 1.)
                    changed[:, 3:6] = sign[:, None] * after
            assert local(strip)[..., 0].max() < -.77
            still.append(strip)
        if offset == 611559:
            # Keep the previous interior opening and both stationary jambs.
            skip[70:72] = True
            cut = next(a for k, a in old if k == -1)
            lining = cut[(np.abs(local(cut)[..., 2] - .344) < .004).all(1)
                         & np.isclose(cut[:, 0, 6], batch[70, 0, 6])]
            assert len(lining) == 6
            still.append(lining)
            # The street wall is only 9 cm from the outer face, so slide
            # the door *inside* the jamb. Leave its full 16 cm bypass stroke.
            skip[12:24] = True
            skip[36:48] = True
            return_wall = batch[36:48].copy()
            return_wall[..., :3] += np.maximum(.337 - local(return_wall)[..., 2], 0.)[..., None] * basis[2]
            still.append(return_wall)
            skip[2003:2083] = True
            panel = batch[2003:2083].copy()
            # Recess both handles on the closing side of the slider.
            panel[..., :3] += (.277 - .41 - .5*(local(panel)[..., 2] - .41))[..., None] * basis[2]
            panel[36:, :, :3] -= .738 * basis[0]
            # A slight overlap hides the daylight seam at the pocket entrance.
            panel[:12, :, :3] += np.maximum(0.,local(panel[:12])[..., 0:1]) * .082 * basis[0]
            panel[..., 1] = y + .014 + (panel[..., 1] - y)*.972
            moving.append(panel)
            for side in (-1, 1):
                still.append(detail((side*.566, 1.05, -.063), (.108, 2.10, .212), "786046"))
                still.append(detail((side*.551, 1.04, .360), (.078, 2.09, .042), "a78961"))
            still.append(detail((-.566, 1.04, .189), (.051, 2.09, .31), "917253"))
            still.append(detail((0., 2.186, .134), (1.17, .214, .50), "786046"))
            still.append(detail((0., 2.169, -.17), (1.32, .135, .124), "76553c"))
            still.append(detail((0., 2.225, -.22), (1.42, .061, .114), "483b35"))
            still.append(detail((.553, 2.071, .191), (2.28, .007, .253), "564032"))
        elif offset == 683855:
            # Only the cut on the *main* front gable belongs to the opening.
            skip[44:52] = True
            cut = next(a for k, a in old if k == -1)
            front = cut[(np.abs(local(cut)[..., 2]) < .004).all(1)]
            assert len(front) == 19
            still.append(front)
        elif offset == 642548:
            # Existing thin duplicate silhouette and outer frame are superseded.
            skip[123:145] = True
            skip[3954:3956] = True
            ribs = batch[125:145].copy()
            ribs[..., :3] += .343 * basis[2]
            moving.append(ribs)
            # Keep the basket outside the stroke, fixed against the wall.
            skip[182:218] = True
            pot = batch[182:218].copy()
            pot[..., :3] -= .229 * basis[0]
            still.append(pot)
        elif offset == 686244:
            skip[:] = True
            handle = batch.copy()
            handle[..., :3] += (.343 - .47*(local(handle)[..., 2] + .079))[..., None] * basis[2]
            handle[..., :3] -= .738 * basis[0]
            moving.append(handle)
        spans = np.flatnonzero(np.diff(np.r_[0, skip, 0])).tolist()
        pieces = []
        if still:
            pieces.append((-1, np.concatenate(still)))
        if moving:
            leaf = np.concatenate(moving)
            pieces.append((idx, leaf))
            leaves.append(local(leaf))
        patches[key] = spans, pieces
    assert seen == OFFSETS
    leaf = np.concatenate(leaves).reshape(-1, 3)
    assert leaf[:, 2].min() - .16 > .049 and leaf[:, 2].max() < .334
    assert leaf[:, 1].min() > .008 and leaf[:, 1].max() < 2.065
    assert leaf[:, 0].min() + width + .05 > .53
    print("Leaf bounds", leaf.min(0).round(3), leaf.max(0).round(3))
    blob = encode(gates, patches)
    if blob != BANK.read_bytes():
        replace(BANK, blob)
    ledger = BANK.with_name("ledger.json")
    meta = entry.places.read_json(ledger)
    next(row for row in meta if row[0] == "bamboo")[3] = len(blob)
    replace(ledger, (json.dumps(meta, indent=1) + "\n").encode())
    print(entry.verify(entry.out))


if __name__ == "__main__":
    main()
