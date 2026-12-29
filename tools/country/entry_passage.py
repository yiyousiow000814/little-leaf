"""Rebuild surveyed garden openings, parcel furniture and bay occupancy.

python tools/country/entry_passage.py ENTRY_CLIP_LIBRARY
The survey in entry_passage.json freezes the measured gate, near mesh records
and candidate object centres from #740. Coordinates are metres. A gate row is
[region,id,x,height,z,rightX,rightZ,width,sources,props]. Each prop is
[kind,localU,localV,relativeAngle]. Never change original road/parking geometry.
"""

import csv
import ctypes
import json
import sys
from collections import defaultdict
from functools import lru_cache
from pathlib import Path

import numpy as np

GAME = Path(__file__).resolve().parents[2] / "game"
PLACES = GAME / "terrain/places"
TARGET = PLACES / "passage.bin"
DOC = GAME.parent / "docs/design/godot3d/homes/doorway/passages.csv"


@lru_cache(None)
def index():
    from doorway_walk import header

    f = TARGET.open("rb")
    _, tables = header(f)
    return f, f.tell(), {name: dict(zip(v[::2], v[1::2])) for name, v in tables.items()}


def patch(path, offset, v):
    from doorway_walk import apply

    return apply(v, index(), path, offset)


def source(path, offset, previous):
    import doorway_walk as dw
    import entry_cars

    with (GAME / path).open("rb") as fp:
        fp.seek(offset)
        arrays = [
            np.frombuffer(dw.packet(fp), "<f4").reshape(-1, 3, m) for m in [3, 3, 4]
        ]
    data = np.concatenate(arrays, axis=2)
    if (path, offset) in previous:
        spans, parts = previous[path, offset]
        keep = np.ones(len(data), bool)
        for i, j in zip(spans[::2], spans[1::2]):
            keep[i:j] = False
        data = np.concatenate([data[keep]] + [tri for tag, tri in parts if tag < 0])
    if "town_traffic" in path:
        v = entry_cars.patch(path, offset, data[:, :, :3].tobytes())
        data[:, :, :3] = np.frombuffer(v, "<f4").reshape(-1, 3, 3)
    return data


def clipping(tri, frame, lib):
    def ptr(a):
        return ctypes.c_void_p(a.ctypes.data)

    cut = np.zeros(len(tri), "<i4")
    pos, norm, col = (
        np.ascontiguousarray(t) for t in [tri[:, :, :3], tri[:, :, 3:6], tri[:, :, 6:]]
    )
    nmax = 65536
    out = np.empty((nmax, 3, 10), "<f4")
    tags = np.empty(nmax, "<i4")
    frame = np.array(frame, "<f8")
    n = lib.clip(
        len(tri),
        ptr(pos),
        ptr(norm),
        ptr(col),
        1,
        ptr(frame),
        ptr(cut),
        nmax,
        ptr(out),
        ptr(tags),
    )
    assert n >= 0
    return cut.astype(bool), out[:n][tags[:n] == 0]


def local(v, row):
    _, _, x, y, z, c, s, *_ = row
    delta = v[:, :, :3] - np.array([x, y, z], "<f4")
    return delta @ np.array([[c, s, 0], [0, 0, 1], [s, -c, 0]], "<f4")


def enclosed(p, prop, dim):
    kind, u, d, a = prop
    assert kind
    ca, sa = np.cos(a), np.sin(a)
    rel = (p[:, :, :2] - [u, d]) @ np.array([[ca, -sa], [-sa, -ca]])
    m = np.all(abs(rel) < dim, axis=-1)
    return m.all(1), m.any(1) != m.all(1)


def records():
    return json.loads(Path(__file__).with_suffix(".json").read_bytes())


def actions(row, src, key):
    _slug, id, *_, props = row
    path = Path(src).name

    def nearby(kind):
        return next((p for p in props if p[0].startswith(kind)), None)

    if id in ("2438", "4426", "4427") and key in ("Stone", "traffic"):
        yield "gate", None, None, None
    if id == "1858" and key == "Stone":
        # A car park stands above the walkway. Cut pedestrian clearance
        # through its retaining wall but keep the supporting lintel.
        yield "gate", None, None, None
    if id == "2010":
        yield "move", ["timber screen", 0.0, 0.0, 0.0], [0.91, 0.38], [1.43, -0.34]
    if id in ("195", "1858") and key == "traffic":
        yield "empty", props[0], ([3.91, 1.89] if id == "1858" else [5.72, 2.2]), None
    if id == "16696" and key == "traffic":
        yield "move", props[0], [1.45, 1.65], [-1.09, -0.9]
    if id == "18276" and key == "Paint":
        # Split the glass frontage at both working door axes.
        yield "gate", None, None, None
    if path.startswith("yards") or key in ("Fences", "Shrubs", "SnowDrift", "junction"):
        yield "gate", None, None, None
    if key == "traffic" or key == "Props" and path.startswith("village"):
        car = nearby(("car_", "car2"))
        bus = nearby("bs_")
        if car:
            yield "empty", car, ([2.82, 1.88] if id == "11235" else [2.72, 1.53]), None
        if bus:
            side = 1 if bus[1] >= 0 or id in ("7296", "6921") else -1
            shift = [3.15 * side - bus[1], 0.0]
            if id == "6950":
                shift = [0.0, -0.32]
            if id == "4888":
                shift[1] = -0.19
            yield "move", bus, [3.06, 1.44], shift
    if key == "Props":
        propspec = {
            "pump": ([1.15, 0.50], 1.06),
            "cart": ([2.38, 1.18], 2.86),
            "barrow": ([1.43, 0.72], 1.82),
            "hydrant": ([0.65, 0.65], 1.2),
            "bench": ([1.19, 0.46], 1.75),
            "bin": ([0.65, 0.56], 1.15),
            "hive": ([0.72, 0.71], 1.46),
            "woodpost": ([0.46, 0.46], 1.03),
            "logs": ([3.88, 1.05], 1.36),
        }
        for typ, (dim, gap) in propspec.items():
            item = nearby(typ)
            if not item or abs(item[1]) > 1.25:
                continue
            if typ == "logs":
                yield "move", item, [4.09, 2.51], [0.23, -1.07]
                continue
            if id in ("17440", "17225", "17270", "3011", "2921", "2449", "2437"):
                sign = -1
            else:
                sign = 1
            yield "move", item, dim, [sign * gap - item[1], min(0.0, -0.74 - item[2])]


def build(library):
    import entry_audit
    import entry_finish

    lib = ctypes.CDLL(str(library))
    prev = entry_audit.decode(PLACES / "yard_fix.bin", True)[1]
    todo = defaultdict(list)
    touched = defaultdict(int)
    for row in records():
        slug, id, x, y, z, c, s, w, packets, _props = row
        for path, off, key in packets:
            for task in actions(row, path, key):
                todo[path, off].append((row, task, key))
    patches = {}
    for (path, off), operations in sorted(todo.items()):
        block = source(path, off, prev)
        skip = np.zeros(len(block), bool)
        add = []
        for row, task, key in operations:
            slug, id, x, y, z, c, s, w, *_ = row
            kind, item, dim, delta = task
            p = local(block, row)
            if kind == "gate":
                width = max(1.17, min(w + 0.18, 1.66))
                cut_low = -1.68
                if id in ("15443", "11082"):
                    width = 3.22
                if id == "12440":
                    width = 1.54
                if id == "18276":
                    width = 1.57 if w < 1.2 else 2.04
                depth = -2.36 if id == "7452" else -1.7
                if id == "12440":
                    depth = -3.55
                if id in ("5794", "11385"):
                    depth = -2.69
                if id == "11349":
                    cut_low, depth, width = -4.47, -6.1, 1.67
                if id in ("4426", "4427"):
                    cut_low = 0.055
                if id in ("17222", "17223"):
                    depth = -0.24
                select = (
                    (p.min(1) < [width / 2 + 0.04, 1.17, 2.45])
                    & (p.max(1) > [-width / 2 - 0.04, depth, cut_low])
                ).all(1)
                select &= (p[:, :, 2].max(1) > 0.03) | (
                    np.ptp(p[:, :, 2], axis=1) > 0.18
                )
                if id == "1590" and key == "Timber":
                    # The displaced side post has two end caps below ground.
                    select |= np.all(
                        (p[:, :, :2] > [-0.12, -1.45]) & (p[:, :, :2] < [0.24, -0.71]),
                        axis=(1, 2),
                    )
                if not select.any():
                    continue
                ids = np.flatnonzero(select & ~skip)
                if not ids.size:
                    continue
                # Centre the cut on a distant garden gate rather than the door jamb.
                anchor = (
                    -2.8
                    if id == "12440"
                    else (-1.9 if id in ("5794", "11385") else 0.0)
                )
                if id == "11349":
                    anchor = -5.4
                take, rest = clipping(
                    block[ids],
                    [
                        x + s * anchor,
                        y + cut_low,
                        z - c * anchor,
                        c,
                        s,
                        width,
                        2.51 - cut_low,
                        depth - anchor,
                        1.15 - anchor,
                    ],
                    lib,
                )
                if not take.any():
                    continue
                skip[ids[take]] = True
                add.append(rest)
                tag = (slug, id, x, z, key, "access opening", "", "", "", "")
                touched[tag] += int(take.sum())
            else:
                mask, part = enclosed(p, item, dim)
                if id == "16696":
                    # Keep the lamp behind the booth in the same mesh stream.
                    mask[:827] = False
                    if mask.sum() != 96:
                        raise ValueError("check model for booth 16696")
                if part.any():
                    raise ValueError(("object no longer separate", id, int(part.sum())))
                if not mask.any():
                    continue
                if (mask & skip).any():
                    continue
                if kind == "empty" and not 38 <= mask.sum() <= 1850:
                    raise ValueError((id, mask.sum()))
                skip |= mask
                name, u, d, _ang = item
                nx = x + u * c + d * s
                nz = z + u * s - d * c
                tx = tz = ""
                if kind == "move":
                    du, dd = delta
                    dx = du * c + dd * s
                    dz = du * s - dd * c
                    a = block[mask].copy()
                    a[:, :, :3] += [dx, 0, dz]
                    add.append(a)
                    tx = round(nx + dx, 3)
                    tz = round(nz + dz, 3)
                tag = (slug, id, x, z, name, kind, round(nx, 3), round(nz, 3), tx, tz)
                touched[tag] += int(mask.sum())
        if skip.any():
            spans = np.flatnonzero(np.diff(np.r_[0, skip, 0])).tolist()
            patches[path, off] = spans, [(-1, a) for a in add if len(a)]
    # Some models span several material packets. Reject a partial removal.
    sizes = {
        "1858": 242,
        "11235": 1810,
        "195": 242,
        "4629": 1020,
        "4649": 1020,
        "11047": 1738,
    }
    for tag, faces in touched.items():
        if tag[5] == "empty" and faces != sizes.get(tag[1], 232):
            raise ValueError(("incomplete parked model", tag, faces))
    tmp = TARGET.with_suffix(".part")
    tmp.write_bytes(entry_finish.encode([], patches))
    tmp.replace(TARGET)
    with DOC.open("w", encoding="utf-8-sig", newline="") as f:
        log = csv.writer(f, lineterminator="\n")
        log.writerow(
            [
                "region",
                "id",
                "door_x",
                "door_y",
                "object",
                "action",
                "from_x",
                "from_y",
                "to_x",
                "to_y",
                "faces",
            ]
        )
        for tag, n in sorted(touched.items()):
            log.writerow([*tag[:2], round(tag[2], 3), round(tag[3], 3), *tag[4:], n])
    print(len(patches), "packets for", len({k[:2] for k in touched}), "houses")


if __name__ == "__main__":
    build(Path(sys.argv[1]))
