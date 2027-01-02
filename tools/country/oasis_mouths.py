"""Restore the actual open side of a mud stair on its upper roof terrace.

From the repo root with #740 available locally:
  python tools/country/oasis_mouths.py <qa-folder>
The outputs do not touch the installed world.
"""

import argparse
import csv
from pathlib import Path

import entry as e
import numpy as np
from entry_audit import decode
from entry_corridor import corrected
from entry_finish import encode
from through_walk import REV, Source


def openings():
    db = Source()
    try:
        for name in sorted({r[4] for r in db.designs("沙漠绿洲").values()}):
            items = db.read(name)
            for h in items.values() if isinstance(items, dict) else items:
                st = h.get("楼梯")
                if not st or st.get("口") not in ("E", "W") or "口墙" not in st or h["层数"] != 2:
                    continue
                sign = 1 if st["口"] == "E" else -1
                x = st["范围"][2 if sign == 1 else 0]
                low, high = st["口墙"][3], st["范围"][3]
                mid = (low + high) * 0.5
                upper = h["里面"][1]
                # Require the upper terrace to begin exactly at the stair mouth.
                terrace = [
                    r
                    for r in upper["房间"]
                    if r["名"] == "屋顶平台"
                    and abs(r["范围"][0 if sign == 1 else 2] - x) < 0.01
                    and r["范围"][1] < mid < r["范围"][3]
                ]
                if not terrace:
                    continue
                if any(a <= x - sign * 0.02 <= c and b < mid < d for a, b, c, d in upper["外墙"]):
                    continue
                yield h, x, sign, low, high
    finally:
        db.close()


def cut(data, recipe):
    h, x, sign, low, high = recipe
    base = h["位置"]
    c, s = base["往右"]
    basis = np.array([[c, 0, s], [0, 1, 0], [s, 0, -c]], float)
    basis /= np.linalg.norm(basis, axis=1)[:, None]
    x0, z0 = base["门面正中"]
    pos = np.array([x0, base["一楼地板海拔"], z0])
    q = (data[:, :, :3] - pos) @ basis.T
    skin = h["外观"]["墙"]["楼上厚"]
    level = h["外观"]["层"][1]["底"]
    sheets = []
    mid = (low + high) / 2
    for xx in (x, x - sign * skin):
        select = (np.abs(q[:, :, 0] - xx) < 0.004).all(1)
        select &= (np.abs(q[:, :, 1].min(1) - level) < 0.003) & (q[:, :, 1].max(1) > level + 2.15)
        select &= (q[:, :, 2].min(1) < mid - 0.42) & (q[:, :, 2].max(1) > mid + 0.42)
        ids = np.flatnonzero(select)
        if len(ids) != 2:
            raise ValueError((h["编号"], x, xx, mid, ids.tolist()))
        sheets.append(ids)
    # Preserve the original seal along the rear wall. The second floor's
    # outside face can project further than the room survey by one skin.
    end = min(high - 0.025, q[sheets[0], :, 2].max() - skin - 0.018)
    start = max(low + 0.015, end - 1.05)
    end = min(end, mid + 0.52)
    if end - start < 0.73:
        raise ValueError((h["编号"], "short", low, high, start, end))
    height = level + 2.10
    # The inlet is defined by a half-run, not by the colour of the wall.
    # Reject any later design that introduces a window or a blocking object.
    for item in h["外观"]["窗"] + h["外观"]["门"]:
        if item["层"] != 2 or item["面"] != h["楼梯"]["口"] or abs(item["在"] - x) > skin + 0.08:
            continue
        assert item["中"] + item["宽"] * 0.5 <= start or item["中"] - item["宽"] * 0.5 >= end, h["编号"]
    for room in h["里面"][1]["房间"]:
        if room["名"] != "屋顶平台":
            continue
        for obj in room["家具"]:
            a, b, c, d = obj["范围"]
            if min(x, x + sign * 0.80) < c and max(x, x + sign * 0.80) > a:
                assert b >= mid + 0.22 or d <= mid - 0.22, h["编号"]
    # The original terrace mesh must already exist beneath the landing.
    # Sample both sides of the centreline outside the wall face.
    top = q[np.abs(q[:, :, 1] - level).max(1) < 0.012][:, :, [0, 2]]

    def cross(a, b):
        return a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]

    for u in (0.04, 0.25, 0.45, 0.65):
        for v in (-0.18, 0.0, 0.18):
            a, b, c = (top - [x + u * sign, mid + v]).transpose(1, 0, 2)
            d = np.array([cross(a, b), cross(b, c), cross(c, a)])
            assert (((d.min(0) >= -1.0e-6) | (d.max(0) <= 1.0e-6)) & (abs(d.sum(0)) > 1.0e-5)).any(), (
                h["编号"],
                u,
                v,
            )
    pieces = []
    cuts = []
    edges = []

    def quad(a, b, c, d, sample):
        new = np.repeat(sample[None, None, :], 6, axis=0).reshape(2, 3, -1)
        new[:, :, :3] = [[a, b, c], [a, c, d]]
        pieces.append(new)

    def trim_side(ids):
        coords = data[ids, :, :3].reshape(-1, 3)
        local = q[ids].reshape(-1, 3)
        v0, v1 = local[:, 2].min(), local[:, 2].max()
        z0, z1 = local[:, 1].min(), local[:, 1].max()

        def corner(z, v):
            k = np.argmin(abs(local[:, 1] - z) + abs(local[:, 2] - v))
            assert abs(local[k, 1] - z) < 0.003 and abs(local[k, 2] - v) < 0.003
            return coords[k].astype(float)

        def at(v, z):
            u = (v - v0) / (v1 - v0)
            w = (z - z0) / (z1 - z0)
            return (1 - w) * ((1 - u) * corner(z0, v0) + u * corner(z0, v1)) + w * (
                (1 - u) * corner(z1, v0) + u * corner(z1, v1)
            )

        sample = data[ids[0], 0]
        # Keep the side's original winding; both masks are collision solids.
        before = coords[:3]
        ref = np.cross(before[1] - before[0], before[2] - before[0])
        for lo, hi, bottom in [(v0, start, z0), (end, v1, z0), (start, end, height)]:
            assert hi > lo and height < z1
            r = [at(lo, bottom), at(lo, z1), at(hi, z1), at(hi, bottom)]
            if np.dot(np.cross(r[1] - r[0], r[2] - r[0]), ref) < 0:
                r.reverse()
            quad(*r, sample)
        edges.append([at(start, z0), at(start, height), at(end, height), at(end, z0)])
        cuts.extend(ids)

    for ids in sheets:
        trim_side(ids)
    # Line the reveal with the same clay as the facade. Flush with the roof
    # terrace at the bottom; never add a coplanar second floor.
    for j, axis in enumerate((basis[2], -basis[1], -basis[2])):
        a, b = edges[0][j : j + 2]
        d, c = edges[1][j : j + 2]
        sample = data[sheets[0][0], 0].copy()
        sample[3:6] = axis
        pts = [a, b, c, d]
        if np.dot(np.cross(b - a, c - a), axis) > 0:
            pts.reverse()
        quad(*pts, sample)
    mask = np.zeros(len(data), bool)
    mask[cuts] = True
    assert mask.sum() == 4
    ranges = np.flatnonzero(np.diff(np.r_[0, mask, 0])).tolist()
    v = np.concatenate(pieces).astype("<f4")
    assert v.shape == (18, 3, 10)
    xyz = v[:, :, :3]
    areas = np.linalg.norm(np.cross(xyz[:, 1] - xyz[:, 0], xyz[:, 2] - xyz[:, 0]), axis=-1)
    assert areas.min() > 0.001
    coordinate = pos + np.array([x, level, (start + end) / 2]) @ basis
    return (ranges, [(-1, v)]), [
        h["编号"],
        h["楼梯"]["口"],
        *coordinate.round(4),
        round(end - start, 3),
        skin,
    ]


def build(out):
    folder = e.base / "oasis"
    banks = e.ROOT / "game" / "terrain" / "places"
    inputs = decode(banks / "entries" / "oasis.bin", True)[1]
    patches = {}
    rows = []
    recipes = {h[0]["编号"]: h for h in openings()}
    print("terrace candidates", len(recipes))
    for j, groups in enumerate(e.places.read_json(folder / "houses.json")["streams"]):
        name = folder / f"houses{j:02d}.bin"
        with name.open("rb") as fp:
            for mat, key in groups:
                if key not in recipes or mat != "Walls":
                    for _ in range(4):
                        e.places.read(fp, False)
                    continue
                addr = name.relative_to(e.ROOT / "game").as_posix(), fp.tell()
                data = np.concatenate([e.places.read(fp).reshape(-1, 3, m) for m in (3, 3, 4)], axis=2)
                e.places.read(fp, False)
                if addr in inputs:
                    data = corrected(data, inputs[addr])
                patches[addr], row = cut(data, recipes[key])
                rows.append(row)
    assert len(recipes) == len(rows) == len(patches) == 293, REV
    out.mkdir(parents=True, exist_ok=True)
    (out / "oasis_mouths.bin").write_bytes(encode([], patches))
    with (out / "openings.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["id", "side", "x", "alt", "z", "clear_width", "thickness"])
        w.writerows(rows)
    print("built", len(rows))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("out", type=Path)
    build(ap.parse_args().out)
