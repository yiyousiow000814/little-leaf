"""Fit the inner wall returns and thresholds to the shipped #740 doors.

python tools/country/entry_rooms.py from the repository root.
Local lengths in metres relative to each plan. No world position changes.
"""
import json
from pathlib import Path
import struct
import zlib
import numpy as np

ROOT = Path(__file__).resolve().parents[2] / "game/town"

# plan -> (inner lining box, local centre of the actual facade aperture, width, height)
# Some central doors are offset in the built facade by up to 60 cm.
FRONTS = {
    "10284": (29, .03, 1, 2.15),
    "10368": (49, -.04, 1.5, 2.30),
    "10381": (30, .17, 1, 2.15),
    "10413": (25, .05, 1, 2.15),
    "10464": (25, -.01, 1, 2.15),
    "10489": (29, .02, 1, 2.15),
    "10505": (61, .60, 1, 2.15),
    "10564": (29, .00, 1, 2.15),
    "10571": (32, .19, 1, 2.15),
    "4145":  (60, -.02, 1, 2.15),
    "7121":  (56, -.04, 1, 2.15),
    "7175":  (29, -.02, 1, 2.15),
    "7185":  (60, -.02, 1, 2.15),
    "7217":  (56, -.02, 1, 2.15),
    "6840":  (64, -2.70, 1, 2.15),
    "6991":  (107, -4.46, 1.1, 2.15),
}
# The first plank returns split the entry in two. Terminate the dado,
# skirting, chair rail and plaster together behind the opening.
RETURNS = {"12": 140, "2554": 133, "2582": 125, "2587": 153}
# (x, v, projected length, span, along-edge X and V) in plan space.
# The three Star entrances are on chamfered walls.
LANDINGS = {
    "5813": (-.04, .25, .29, 1.10, 1., 0.),
    "12": (-1.26, 0., .30, 1.04, 1., 0.),
    "2610": (2., 0., .30, 1.04, 1., 0.),
    "6840": (-2.699, .483, .93, 1.00, .948683, -.316228),
    "6991": (-4.464, .665, 2.05, 1.10, .706312, -.707899),
    "7263": (-1.266, .164, 1.47, 1.06, .992050, -.125857),
}


def header(data):
    cut = 4 + struct.unpack_from("<I", data)[0]
    return json.loads(data[4:cut]), data[cut:]


def pack(config, data):
    raw = json.dumps(config, separators=(",", ":")).encode("utf8")
    return struct.pack("<I", len(raw)) + raw + data


def refit(key, payload):
    config, raw = header(payload)
    counts, solid = config[:2]
    rows = np.frombuffer(raw, "<f4").reshape(-1, 20).copy()
    original = counts[0]
    added = []

    def add(row):
        solid.append([0, original + len(added)])
        added.append(row)

    def lintel(i, height):
        assert [0, i] in solid
        row = rows[i]
        assert abs(row[7] - .5 * row[5]) < .001 and row[5] > height
        row[5] -= height
        row[7] += height / 2

    if key in FRONTS:
        i, x, w, h = FRONTS[key]
        # Split only the part actually spanning the door, retaining the
        # original lintel and both jambs wherever wall stock remains.
        src = rows[i].copy()
        assert abs(src[10] - .12) < .001 and src[0] > .1
        a, b = src[3] - src[0] / 2, src[3] + src[0] / 2
        low, high = x - w / 2 - .01, x + w / 2 + .01
        assert low < b and high > a
        if key == "6991":
            high = -3.28  # clearance along the 45-degree passage
        lintel(i, h)
        for left, right in ((a, low), (high, b)):
            if right - left > .012:
                pier = src.copy()
                pier[0], pier[3] = right - left, .5 * (right + left)
                pier[5], pier[7] = h, .5 * h
                add(pier)
    if key == "6840":
        lintel(63, 2.15)
    if key == "7263":
        lintel(55, 2.15)
    if key in RETURNS:
        start = RETURNS[key]
        for i in range(start, start + 4):
            row = rows[i]
            assert [0, i] in solid and abs(row[0]) < .001 and row[8] < -1.5
            outer = -row[11] - row[8] / 2
            row[8] = -(outer - 1.34)
            row[11] = -.5 * (outer + 1.34)
    if key in LANDINGS:
        x, v, far, span, c, s = LANDINGS[key]
        # Carry the same floor colour and shader to the threshold. The top
        # sits 2 mm above the nominal floor and below the metal sill.
        floor = next(r for r in rows if -.09 < r[7] < -.035 and abs(r[5]*.5+r[7]) < .001)
        def step(near, end, width, top, height):
            mid = .5 * (near + end)
            length = end - near
            block = floor.copy()
            block[:12] = (width*c, 0, length*s, x-mid*s,
                          0, height, 0, top - height*.5,
                          -width*s, 0, length*c, -(v+mid*c))
            if top < 0:
                block[12:15] = np.asarray([180,164,144]) / 255.
            add(block)
        step(-.04, far, span, .002, .14)
        if key in {"6840", "6991"}:
            step(-.67, -.22, span+.36, -.155, .29)
        if key == "5813":
            step(-.85, -.26, span+.26, -.195, .27)
    if added:
        rows = np.concatenate([rows[:original], added, rows[original:]])
        counts[0] += len(added)
    assert sum(counts) == len(rows)
    return pack(config, rows.astype("<f4").tobytes())


def main():
    corrections = {}
    body = bytearray()
    previous, _ = header((ROOT / "stair_fixes.bin").read_bytes())
    for region, ids in (("star", {*FRONTS, "7263"}), ("snow", {*RETURNS, "2610"}), ("oasis", {"5813"})):
        index, data = header((ROOT / "interior_data" / (region + ".bin")).read_bytes())
        assert ids <= {p[0] for p in index}
        for plan in index:
            if plan[0] not in ids:
                continue
            address = region + "/" + plan[0]
            assert address not in previous, "Apply any stair repair before the doorway fit"
            pos, length, size = plan[8:11]
            payload = refit(plan[0], zlib.decompress(data[pos:pos + length]))
            compressed = zlib.compress(payload, 9)
            corrections[address] = [len(body), len(compressed), len(payload), size, length]
            body.extend(compressed)
    (ROOT / "entry_rooms.bin").write_bytes(pack(corrections, body))
    print(f"Fitted {len(corrections)} thresholds and linings.")


if __name__ == "__main__":
    main()
