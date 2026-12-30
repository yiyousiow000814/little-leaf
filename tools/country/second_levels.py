"""Station Street. Apply absolute floor levels, index vertical coverage and distant hulls.
Run from repo root after installing #740 9942b0b0 station/street.json.
Use --apply to update the banks. Default is a read-only regression check.
"""

import argparse
import csv
import json
import struct
import zlib
from pathlib import Path

import numpy as np
import places

GAME = Path("game")
STREET = GAME / "town/station/street.json"
LEAF = GAME / "town/interior_data/leaf.bin"
AREAS = GAME / "terrain/rooms/areas.bin"
HULLS = GAME / "terrain/places/station_levels.json"
WEST = [
    "17376",
    "17374",
    "17375",
    "17373",
    "17372",
    "17370",
    "17371",
    "17646",
    "17645",
    "17647",
    "17400",
    "17401",
    "17404",
    "17402",
    "17403",
]
EAST = [
    "17655",
    "17654",
    "17653",
    "17652",
    "17651",
    "17657",
    "17656",
    "17448",
    "17449",
    "17450",
    "17451",
    "17452",
]
KEYS = EAST + WEST


def read(file):
    raw = file.read_bytes()
    n = 4 + struct.unpack_from("<I", raw)[0]
    return json.loads(raw[4:n]), raw[n:]


def packed(head, body):
    meta = json.dumps(head, ensure_ascii=False, separators=(",", ":")).encode()
    return struct.pack("<I", len(meta)) + meta + body


def update(path, b, apply):
    if path.exists() and path.read_bytes() == b:
        return
    if not apply:
        raise ValueError(f"{path} is not up to date")
    tmp = path.with_suffix(".levels-tmp")
    tmp.write_bytes(b)
    tmp.replace(path)
    print(path, len(b))


def levels(design, apply):
    rows, body = read(LEAF)
    selected = {}
    changes = 0
    for i, r in enumerate(rows):
        k = r[0]
        if k not in design:
            continue
        assert k not in selected
        h = design[k]
        old = h["旧设计的地板"]
        new = h["地板海拔"]
        assert r[1:4:2] == h["门面正中"], (r, h["门面正中"])
        assert r[2] == new or (k in WEST and r[2] == old), (k, r[2], old, new)
        if r[2] != new:
            r[2] = new
            changes += 1
        selected[k] = (i, r)
    assert selected.keys() == design.keys()
    if changes:
        update(LEAF, packed(rows, body), apply)
    assert read(LEAF) == (rows, body)
    return selected


def cover(selected, apply):
    # Same envelope as interiors._stream. The XY index and every non-Leaf
    # district's compressed stream remain unchanged.
    (step, regions), data = read(AREAS)
    leaf = regions["leaf"]
    offset, size = leaf[6:8]
    cells = json.loads(zlib.decompress(data[offset : offset + size]))
    changed = set()
    margins = {}
    for k, (i, r) in selected.items():
        lo, hi = r[2] - 3.0, r[2] + 5.0 + r[11] * 4.0
        found = []
        for cell in cells:
            if i not in cell[4]:
                continue
            if lo < cell[2] - 1.0e-6 or hi > cell[3] + 1.0e-6:
                changed.add(tuple(cell[:2]))
                cell[2] = min(cell[2], round(lo, 4))
                cell[3] = max(cell[3], round(hi, 4))
            found.append(cell)
        assert found and all(c[2] <= lo + 1.0e-6 and c[3] >= hi - 1.0e-6 for c in found)
        assert any(c[:2] == [r[1] // step, r[3] // step] for c in found)
        assert leaf[1] <= lo <= hi <= leaf[4]
        margins[k] = (len(found), round(lo, 4), round(hi, 4))
    if changed:
        blob = json.dumps(cells, separators=(",", ":")).encode()
        zipped = zlib.compress(blob, 6)
        leaf[7:9] = [len(zipped), len(blob)]
        for rec in regions.values():
            if rec[6] > offset:
                rec[6] += len(zipped) - size
        updated = data[:offset] + zipped + data[offset + size :]
        update(AREAS, packed([step, regions], updated), apply)
        print("expanded vertical coverage", len(changed))
    return margins


def archive():
    """Match streamed surface offsets to permanent building IDs."""
    ids = {}
    meta = json.loads((GAME / "town/leaf/houses.json").read_bytes())
    for i, stream in enumerate(meta["streams"]):
        name = f"town/leaf/houses{i:02}.bin"
        with (GAME / name).open("rb") as f:
            for kind, owner in stream:
                if kind not in places.SKIP and not kind.startswith(("Rail", "Grove")):
                    ids[name, f.tell()] = str(owner)
                for _ in range(4):
                    places.read(f, False)
    return ids, meta["anchors"]


def distant(design, apply):
    ids, anchors = archive()
    paths, regions = json.loads(
        zlib.decompress((GAME / "terrain/places/index.bin").read_bytes()[8:])
    )
    table = {}
    found = {}
    with (GAME / "terrain/places/atlas.bin").open("rb") as atlas:
        for row in regions["leaf"][4]:
            if row[6] != 0:
                continue
            pos, length, n = row[7:10]
            atlas.seek(pos + length)
            records = np.frombuffer(atlas.read(16 * n), "<i4").reshape(-1, 4)
            entries = [(paths[j][0], off) for j, off, _, _ in records]
            owners = {ids[p] for p in entries}
            if not owners.intersection(design):
                continue
            atlas.seek(pos)
            original = places.read(atlas).reshape(-1, 3)
            groups = {k: [] for k in owners}
            for file, at in entries:
                with (GAME / file).open("rb") as f:
                    f.seek(at)
                    p = places.read(f).reshape(-1, 3)
                    places.read(f, False)
                    tint = places.read(f)
                groups[ids[file, at]].append((p, tint))
            # The original atlas concatenates hulls in string-key order.
            # Validate every range against its actual archived positions.
            spans = []
            i = 0
            for k in sorted(groups):
                hull = places.building(groups[k])
                if not hull:
                    continue
                v = hull[0].reshape(-1, 3)
                end = i + len(v)
                np.testing.assert_array_equal(v, original[i:end], err_msg=k)
                if k in design:
                    h = design[k]
                    before = h["旧设计的地板"]
                    dy = round(h["地板海拔"] - before, 4)
                    assert k not in found and anchors[k][1] == before
                    spans.append([k, i, end])
                    found[k] = (pos, i, end, round(float(v[:, 1].max()) + dy, 4))
                i = end
            assert i == len(original)
            if spans:
                table[str(pos)] = [len(original), spans]
    assert found.keys() == design.keys()
    update(HULLS, (json.dumps(table, separators=(",", ":")) + "\n").encode(), apply)
    return found


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--apply", action="store_true")
    cli.add_argument("--report", type=Path)
    opt = cli.parse_args()
    design = {str(h["编号"]): h for h in json.loads(STREET.read_bytes())["房子"]}
    assert set(KEYS) == design.keys()
    selected = levels(design, opt.apply)
    margins = cover(selected, opt.apply)
    hulls = distant(design, opt.apply)
    if opt.report:
        opt.report.mkdir(exist_ok=True, parents=True)
        with (opt.report / "levels.csv").open("w", encoding="utf8", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(
                [
                    "段",
                    "编号",
                    "用途",
                    "东",
                    "南",
                    "旧地板",
                    "新地板",
                    "升降",
                    "楼层",
                    "覆盖格子",
                    "下界",
                    "上界",
                    "远景页",
                    "首顶点",
                    "末顶点不含",
                    "远景最高点",
                ]
            )
            for k in KEYS:
                d = design[k]
                r = selected[k][1]
                a = d["旧设计的地板"]
                w.writerow(
                    [
                        1 if k in EAST else 2,
                        k,
                        d["用途"],
                        r[1],
                        r[3],
                        a,
                        r[2],
                        round(r[2] - a, 4),
                        r[11],
                        *margins[k],
                        *hulls[k],
                    ]
                )
    print(
        "verified",
        len(hulls),
        "hulls",
        sum(r[11] for i, r in selected.values()),
        "levels",
    )


if __name__ == "__main__":
    main()
