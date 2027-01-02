"""Remove obsolete props for #740's completed two sections of Station Street shopfronts.

Run from the repository root. The west section also retires a timber guard.
The frozen model has its own outdoor goods; never crop the replacement meshes.
"""

import hashlib
import json

import numpy as np
from station_front25 import IDS, WEST, RAIL, extend
from entry_corridor import GAME, PLACES, decode, dw, encode

SOURCE = "town/leaf/fixtures00.bin"
# Ranges are complete source props. In particular the awning over 17449
# straddles two batches (79+140 triangles). The wall ends of both adjacent
# garden courts remain intact. Never trim pieces by individual camera views.
PANELS = {
    10535530: (
        "77e0414936bda60672fe237ec89996c4ec6df45fe3fb8689b9243f51ee7a6238",
        [6400, 6526, 11276, 11438, 14325, 17481],
    ),
    10903889: (
        "74b2b0be98e3e8aa294be86f4497f5846d9351cee28418433ae57464eb077194",
        [4686, 4848, 6388, 6987],
    ),
    12109950: (
        "ed1a3efaaa58b6191ceeb10aca3df01aecdf82e2489c23404c8f0969c053273b",
        [3531, 3781],
    ),
    12416434: (
        "fb00fb3800e7ec8d40b58024d1407b2bb42f31a157473a26fbe8b5af0deb43fd",
        [5709, 6287],
    ),
}


def build():
    plans = json.loads((GAME / "town/station/street.json").read_bytes())["房子"]
    west = {row['编号'] for row in plans} & IDS
    assert west == IDS or not west
    plans = [row for row in plans if row['编号'] not in IDS]
    anchors = np.asarray([row["门面正中"] for row in plans])
    assert len(plans) == 12
    # street_fix may alter heights but must not have spliced these batches.
    for name in ("reveals", "station_edges"):
        with (PLACES / (name + ".bin")).open("rb") as f:
            prior = dw.header(f).get(SOURCE, {})
            assert not any(str(off) in prior for off in PANELS)
    patches = {}
    total = 0
    with (GAME / SOURCE).open("rb") as f:
        for offset, (digest, ranges) in PANELS.items():
            f.seek(offset)
            raw = dw.packet(f)
            assert hashlib.sha256(raw).hexdigest() == digest, (
                "Resurvey the changed station props"
            )
            v = np.frombuffer(raw, "<f4").reshape(-1, 3, 3)
            removed = np.zeros(len(v), bool)
            for start, stop in zip(ranges[::2], ranges[1::2]):
                assert 0 <= start < stop <= len(v) and not removed[start:stop].any()
                removed[start:stop] = True
            pos = v[removed].mean(1)
            which = np.linalg.norm(pos[:, None, [0, 2]] - anchors, axis=2).argmin(1)
            for index in np.unique(which):
                h = plans[index]
                points = v[removed][which == index]
                local = points[:, :, [0, 2]] - anchors[index]
                out = local @ -np.asarray(h["往屋里"])
                assert out.min() > -0.04 and out.max() < 3.26
                assert np.max(abs(local @ h["往右"])) < 3.18
            if west:
                ranges = extend(offset, v, removed)
            total += int(removed.sum())
            patches[SOURCE, offset] = (ranges, [])
    if west:
        # The old drop between the candy shop and the lane has been filled.
        # Remove the two rail panels, preserving the adjacent retaining stone.
        offset, digest, count = RAIL
        with (GAME / SOURCE).open("rb") as f:
            f.seek(offset)
            raw = dw.packet(f)
            assert hashlib.sha256(raw).hexdigest() == digest
            assert len(raw) == count * 36
        patches[SOURCE, offset] = ([0, count], [])
    assert total == 5033 + (6040 if west else 0)
    return encode([], patches)


if __name__ == "__main__":
    target = PLACES / "station_outside.bin"
    packed = build()
    temp = target.with_suffix(".bin.tmp")
    temp.write_bytes(packed)
    rows = decode(temp, True)[1]
    ids = set(PANELS)
    if (SOURCE, RAIL[0]) in rows:
        ids.add(RAIL[0])
        assert rows[SOURCE, RAIL[0]] == ([0, RAIL[2]], [])
    assert set(rows) == {(SOURCE, k) for k in ids}
    for k, (_, old) in PANELS.items():
        spans, appended = rows[SOURCE, k]
        assert not appended and (np.diff(spans)>0).all()
        expected = list(zip(old[::2],old[1::2]))
        if RAIL[0] in ids:
            expected.extend(item[:2] for item in WEST.get(k, ()))
        actual = zip(spans[::2],spans[1::2])
        assert {n for a,b in expected for n in range(a,b)} == {
            n for a,b in actual for n in range(a,b)}
    temp.replace(target)
