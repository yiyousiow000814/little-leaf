"""Rest already-open Star River gate wings against their own inner wall.

Usage: python tools/country/star_fence.py BEFORE.bin CHECK.bin
Uses #740's 小物件 and the baked doors to disambiguate each courtyard.
Only the leaf on the door side of the driveway moves. Both posts and the
boundary wall stay put. The yard overlay feeds rendering and collision.
"""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import subprocess

import numpy as np

from doorway_walk import GAME, entrances, packet
from entry_audit import decode
from entry_finish import encode

SOURCE = "83ed1729:docs/design/world/codex/星川/地图/小物件.geojson"
BASE_DIGEST = "3720e978388267c84f86658ec249786467d927f971ce98e6e287734324db5890"

# Only previously blocked street approaches, not every gate in this city.
HOUSES = set("""
10376 10377 10380 10382 10383 10384 10390 10391 10395 10397 10399 10400
10401 10402 10405 10408 10411 10412 10413 10414 10415 10421 10423 10424
10429 10434 10435 10436 10439 10440 10442 10443 10449 10451 10452 10454
10455 10456 10459 10461 10463 10465 10466 10467 10468 10469 10470 10479
10480 10481 10482 10484 10485 10488 10541 10548 10550 10552 10565 10567
10570 10576 10584 10585 10588 10591 10592 10594 10595 10596 10598 10599
10600
""".split())


def doors():
    objects = json.loads(subprocess.check_output(["git", "show", SOURCE], cwd=GAME.parent))
    rows, patch = entrances("star")
    patch[0].close()
    seen = set()
    for obj in objects["features"]:
        props = obj["properties"]
        if props["kind"] not in ("cgate_w1", "cgate_i1"):
            continue
        x, z = obj["geometry"]["coordinates"]
        angle = props["angle"]
        tangent = np.array([np.cos(angle), np.sin(angle)])
        inward = np.array([-tangent[1], tangent[0]])
        for key, dx, _, dz, c, s, *_ in rows:
            if key not in HOUSES:
                continue
            delta = np.array([dx - x, dz - z])
            u = delta @ tangent
            if abs(u) >= 7 or not .5 < delta @ inward < 3.3 or tangent @ [c, s] >= -.98:
                continue
            assert key not in seen
            seen.add(key)
            sign = np.sign(u)
            half = 1.75 * props["scale"]
            pivot = np.array([x, z]) + half * sign * tangent
            yield key, props["kind"], pivot, tangent, inward, sign, half - .026
    assert seen == HOUSES


def read_yards():
    # Index only post caps with the known wood/iron paint and dimensions.
    chunks = {}
    streams = json.loads((GAME / "town/star/yards.json").read_bytes())["streams"]
    for index, bank in enumerate(streams):
        path = f"town/star/yards{index:02d}.bin"
        with (GAME / path).open("rb") as f:
            for label, _ in bank:
                token = path, f.tell()
                if label not in ("Iron", "Timber"):
                    for _ in range(4):
                        _, size = struct.unpack("<II", f.read(8))
                        f.seek(size, 1)
                    continue
                v, n, c = [np.frombuffer(packet(f), "<f4").reshape(-1, 3, k) for k in (3, 3, 4)]
                packet(f)
                raw = np.concatenate([v, n, c], axis=-1)
                mask = (abs(c[:, 0, 0] * 255 - 201) < .3) | (abs(c[:, 0, 0] * 255 - 140) < .3)
                mask &= np.ptp(v[:, :, 1], axis=1) < .005
                mask &= abs(np.ptp(v[:, :, [0, 2]], axis=1).sum(axis=1) - .276) < .14
                if mask.any():
                    chunks[token] = raw, np.flatnonzero(mask), v[mask][:, :, [0, 2]].mean(axis=1)
    return chunks


def panel_range(chunks, pivot, wood, length):
    # coast_yards._gate emits two post boxes followed by each open leaf.
    count = 18 + 3 * max(4, round(length / .182)) if wood else 16 + 2 * max(4, round(length / .221))
    matches = []
    for token, (raw, indices, xy) in chunks.items():
        ind = indices[np.linalg.norm(xy - pivot, axis=1) < .05]
        if len(ind):
            start = ind[0] + 24
            matches.append((token, raw, start, start + count))
    match, = matches
    return match


def fold(panel, pivot, tangent, inward, sign):
    # 173 degrees open, with clearance for the capstone and the handle.
    assert np.max(abs(panel[-1, 0, 6:9] * 255 - [60, 77, 81])) < .1
    angle = -sign * (np.deg2rad(83) + .042)
    rotation = np.array([[np.cos(angle), np.sin(angle)], [-np.sin(angle), np.cos(angle)]])
    v = panel.copy()
    v[:, :, [0, 2]] = (panel[:, :, [0, 2]] - pivot) @ rotation + pivot + .186 * inward
    v[:, :, [3, 5]] = panel[:, :, [3, 5]] @ rotation
    depth = (v[:, :, [0, 2]] - pivot) @ inward
    assert depth.min() > .14 and depth.max() < .65
    # Remove the old front-to-back pitch now that rails run laterally.
    along = (panel[:, :, [0, 2]] - pivot) @ inward
    v[:, :, 1] -= (panel[0, 1, 1] - panel[0, 0, 1]) * along / along[0, 1]
    extra = [v]
    # Span the setback between each post and each rail with a metal lug.
    # Reuse the hardware box topology and material from the same leaf.
    for j in (0, 2):
        box = panel[-12:].copy()
        pts = box[:, :, :3].reshape(-1, 3)
        center = (pts.min(axis=0) + pts.max(axis=0)) * .5
        b = box[:, :, [0, 2]] - center[[0, 2]]
        lateral = np.sign(b @ inward) * sign * .023
        deep = -np.sign(b @ tangent) * sign * .093
        box[:, :, [0, 2]] = pivot + .12 * inward + lateral[:, :, None] * tangent + deep[:, :, None] * inward
        box[:, :, 1] = box[:, :, 1] - center[1] + panel[j, 0, 1] + .043
        box[:, :, [3, 5]] = box[:, :, [3, 5]] @ np.array([[0, -sign], [sign, 0]])
        extra.append(box)
    return np.concatenate(extra)


def build(src, dst):
    if hashlib.sha256(src.read_bytes()).hexdigest() != BASE_DIGEST:
        raise ValueError("Use original 0d419827e39a yard_fix.bin as input.")
    gates, patches = decode(src, True)
    chunks = read_yards()
    for key, kind, pivot, tangent, inward, sign, length in doors():
        token, raw, start, end = panel_range(chunks, pivot, kind == "cgate_w1", length)
        replacement = fold(raw[start:end], pivot, tangent, inward, sign)
        spans, parts = patches.get(token, ([], []))
        skip = np.zeros(len(raw), bool)
        for a, b in zip(spans[::2], spans[1::2]):
            skip[a:b] = True
        assert not skip[start:end].any(), key
        skip[start:end] = True
        spans = np.flatnonzero(np.diff(np.r_[0, skip, 0])).tolist()
        patches[token] = spans, parts + [(-1, replacement)]
    dst.write_bytes(encode(gates, patches))
    print(len(HOUSES), "gate wings", hashlib.sha256(dst.read_bytes()).hexdigest())


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("before", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    build(args.before, args.output)
