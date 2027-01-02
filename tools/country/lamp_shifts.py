"""Generate exact face intervals after wear, edge deduplication and the Onsen correction."""

import json
import struct
import sys
import zlib
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

game = Path("game")
pl = game / "terrain/places"


def passage():
    # Doors and old vehicle clearances were cut before the lamp work.
    bank = (pl / "passage.bin").read_bytes()
    header = struct.unpack_from("<I", bank)[0] + 4
    for path, rows in json.loads(bank[4:header])[1].items():
        if "/town_traffic" not in path:
            continue
        for at, pos in zip(rows[::2], rows[1::2]):
            packet = zlib.decompress(bank[header + pos + 8 :])
            size = struct.unpack_from("<I", packet)[0]
            items = np.frombuffer(packet, dtype="<i4", offset=4, count=size).tolist()
            j = items.index(-2)
            assert all(k == -1 for k in items[:j:2])
            yield (path, at), (items[j + 1 :], sum(items[1:j:2]))


def scan(gr):
    gaps = dict(passage())
    with (pl / "wear.bin").open("rb") as f:
        n, m = struct.unpack("<II", f.read(8))
        uploads, _, border = json.loads(f.read(n))
        buf = zlib.decompress(f.read())
    sealed = json.loads((pl / "sealed.json").read_bytes())
    for slug in sorted({r[6] for r in gr.values()}):
        folder = game / "town" / slug
        for j, stream in enumerate(
            json.loads((folder / "town_traffic.json").read_bytes())["streams"]
        ):
            with (folder / f"town_traffic{j:02}.bin").open("rb") as f:
                path = Path(f.name).relative_to(game).as_posix()
                for key, _ in stream:
                    at = f.tell()
                    skip = key not in (
                        "traffic",
                        "lampglass",
                        "LampWeakA",
                        "LampWeakB",
                        "LampOut",
                    ) or str(at) in sealed.get(path, {})
                    for k in range(4):
                        n, m = struct.unpack("<II", f.read(8))
                        if k == 0 and not skip:
                            v = (
                                np.frombuffer(zlib.decompress(f.read(m)), dtype="<f4")
                                .reshape(-1, 3, 3)
                                .copy()
                            )
                        else:
                            f.seek(m, 1)
                    if skip:
                        continue
                    if path == "town/cherry/town_traffic00.bin" and at == 483118:
                        v = v[:738]
                    elif str(at) in border.get(path, {}):
                        _, num, first, length = border[path][str(at)]
                        assert len(v) == num
                        v = np.concatenate((v[:first], v[first + length :]))
                    else:
                        for span in uploads.get(path, []):
                            if span[0] == at:
                                _, num, ix, cnt, start, size = span[:6]
                                assert len(v) == num
                                v = np.concatenate(
                                    (
                                        v[:ix],
                                        np.frombuffer(
                                            buf, "<f4", size * 9, offset=start
                                        ).reshape(-1, 3, 3),
                                        v[ix + cnt :],
                                    )
                                )
                    if len(v) == 0:
                        continue
                    if slug == "onsen":
                        v[
                            np.linalg.norm(v[:, :, [0, 2]] - [23071.5, 7026.5], axis=2)
                            < 0.48
                        ] += [1.13, 0.18951, 0.47]
                    if (path, at) in gaps:
                        intervals, added = gaps[path, at]
                        for lo, hi in reversed(
                            list(zip(intervals[::2], intervals[1::2]))
                        ):
                            v = np.concatenate((v[:lo], v[hi:]))
                        # Rebuilt car triangles are not lamps. Account for their indices
                        # without including the appended cars in the matching query.
                        v = np.concatenate(
                            (v, np.full((added, 3, 3), -1.0, dtype="<f4"))
                        )
                    yield slug, path, at, key, v


def collect(gr):
    byslug = defaultdict(list)
    for r in gr.values():
        byslug[r[6]].append(r)
    batches = defaultdict(list)
    for slug, path, at, key, v in scan(gr):
        nearby = cKDTree(v.mean(axis=1)[:, [0, 2]])
        for r in byslug[slug]:
            ix = sorted(
                nearby.query_ball_point([r[0], r[2]], 1.4 if r[-1] == 12699 else 0.80)
            )
            if not ix:
                continue
            for a in np.split(ix, np.flatnonzero(np.diff(ix) > 1) + 1):
                batches[r[-1]].append(
                    (path, at, len(v), int(a[0]), len(a), key, v[a].copy())
                )
    return batches


def redirect(path, at, num, start, count, i, key, v):
    offsets = {
        ("sandpost", 162838): 1981898,
        ("viaduct", 2924790): 2587098,
        ("heron", 198322): 1178942,
        ("heron", 349300): 1252804,
        ("olive", 215723): 1673863,
        ("olive", 388093): 1765530,
    }
    rewritten = offsets.get((path.split("/")[1], at))
    if rewritten is None:
        return [path, at, num, start, count, i]
    # The atlas substitutes pre-cut junction meshes in these six cells.
    # Validate that the full lamp, not merely its anchor, survived.
    with (pl / "junctions.bin").open("rb") as f:
        f.seek(rewritten)
        n, m = struct.unpack("<II", f.read(8))
        chunk = zlib.decompress(f.read(m))
    p = chunk.index(v.tobytes())
    assert p % 36 == 0 and n == len(chunk)
    return ["terrain/places/junctions.bin", rewritten, n // 36, p // 36, count, i]


def create(root):
    rr = {int(i): r for i, r in json.loads((root / "moved.json").read_bytes()).items()}
    gr = {
        i: r
        for i, r in rr.items()
        if r[3] != 1 and (game / "town" / r[6] / "town_traffic.json").exists()
    }
    # Same switch as the new lamps. If a pole already has a migration interval,
    # runtime can cut that interval instead of translating it. Locate the other
    # original poles too, without adding anything to the normal migration set.
    target = json.loads((pl / "world_lamps.json").read_bytes())
    final = {r[-1]: r for r in target["old"]}
    styles = json.loads((pl / "lamp_styles.json").read_bytes())
    styled = {int(k) for k in styles if int(k) > 10000}
    assert styled == set(range(10334, 10380)) | set(range(10449, 10453)) | set(
        range(11280, 11290)
    ) | set(range(12446, 12464))
    extra = styled - set(rr)
    assert not styled.intersection(target["skip"] + target["missing"])
    gr.update({i: final[i] for i in sorted(extra)})
    rows = []
    grouped = collect(gr)
    for i, r in gr.items():
        if i == 13258:
            # Both the pole and the last 24 lenses were cut by tunnel19.
            cuts = json.loads((game / "terrain/tunnels/district.json").read_bytes())[
                "town/snow/town_traffic00.bin"
            ]
            assert cuts["3342365"] == [282, []] and cuts["22534"] == [72, [[0, 48]]]
            continue
        spans = grouped[i]
        if i in {10394, 10972, 11083, 13050, 11016, 11019, 11077, 10371, 10362}:
            # Other roadside details are within 80 cm but outside this contiguous column.
            spans = spans[:2]
            assert spans[0][5] == "lampglass" and spans[1][4] == (
                80 if i in {10394, 10371, 10362} else 258
            )
        if i == 12446:
            # The nearby traffic prop in 510..599 is separate from the
            # complete quay pole (4956..5213) and its own twelve glass faces.
            spans = [spans[0], spans[-1]]
            assert [(s[1], s[3], s[4]) for s in spans] == [
                (1830, 72, 12),
                (939809, 4956, 258),
            ]
        if i == 10534:
            # Station sign shares this material batch. Only the final 80
            # triangles belong to this leaf pole, not the 27 sign faces.
            assert [(s[1], s[3], s[4]) for s in spans[1:]] == [
                (1414505, 1444, 24),
                (1414505, 1469, 1),
                (1414505, 1472, 2),
                (1414505, 1840, 80),
            ]
            spans = [spans[0], spans[-1]]
        opaque = sum(m[4] for m in spans if m[5] == "traffic")
        lens = sum(m[4] for m in spans if m[5] != "traffic")
        expected = {12906: 474, 12699: 1278, 13400: 266, 12971: 303, 12875: 394}
        if i == 12460:
            # Broken bulb and its old support. Still dark after replacement.
            assert (opaque, lens) == (279, 18)
        elif i in expected:
            assert (opaque, lens) == (expected[i], 24)
        else:
            assert (opaque, lens) in {
                (80, 18),
                (153, 18),
                (258, 24),
                (258, 12),
                (282, 24),
                (282, 12),
                (258, 80),
                (252, 24),
                (336, 24),
            }, i
        rows.extend(redirect(*s[:5], i, *s[5:]) for s in spans)
    for source in ["village27", "lantern27"]:
        rows += json.loads((root.parent / (source + ".json")).read_bytes())
    # Village matching uses local archives. The lake junction is re-baked
    # in the world index, and passage.bin cuts obsolete car spans after
    # the lamps in two other villages. Validate pre-cut indices explicitly.
    for r in rows:
        if r[:3] == ["wheat/huwei/village.bin", 12354623, 210390]:
            r[:3] = ["terrain/places/junctions.bin", 2921245, 210346]
        if r[:3] == ["wheat/dukou/village.bin", 13110765, 190385]:
            assert r[3] + r[4] <= 171258
            r[2] = 188575
        if r[:3] == ["wheat/village.bin", 21237359, 250582]:
            assert r[3] + r[4] <= 195826
            r[2] = 248844
    cuts = json.loads((game / "terrain/tunnels/district.json").read_bytes())[
        "town/onsen/fixtures00.bin"
    ]
    assert cuts["22991354"] == [24, []] and cuts["23005314"] == [201, []]
    rows = [row for row in rows if row[-1] != 13357]
    assert {x[-1] for x in rows} == (set(rr) | extra) - {13258, 13357}
    for path, at, total, start, n, i in json.loads(
        (root.parent / "lanterndup27.json").read_bytes()
    ):
        rows.append([path, at, total, start, n, -i])
    drop = {int(k) for k in target["wall"]} & set(rr)
    assert len(drop) == 8
    drop.update(json.loads((root / "removed.json").read_bytes()))
    assert len(drop) == 14 and len(rr) == 1276
    assert set(target["missing"]) & set(rr) == {13258, 13357}
    # Remove any original assemblies held back for overhead or tactile clearance.
    held = (set(target["skip"]) & set(rr)) - {13258, 13357}
    assert 10016 in held and held.isdisjoint(drop)
    drop.update(held)
    idx, optional, counts, ends = {}, {}, defaultdict(int), {}
    for path, at, total, start, count, i in sorted(rows):
        # Check that style cuts and moves are disjoint even in shared batches.
        last, expected_total = ends.get((path, at), (0, total))
        assert start >= last and total == expected_total
        ends[path, at] = start + count, total
        counts[i] += count
        table = optional if i in extra else idx
        record = table.setdefault(path, {}).setdefault(at, [total, []])
        assert (
            start >= 0 and count > 0 and total == record[0] and start + count <= total
        )
        lst = record[1]
        delta = (
            []
            if i < 0 or i in drop or i in extra
            else [round(a - b, 6) for a, b in zip(final[i][7:10], rr[i][7:10])]
        )
        lst.append([start, count, i, delta])
    for i in styled:
        expected_count = {"leaf": 98, "star": 282, "fogport": 270}
        assert counts[i] == (297 if i == 12460 else expected_count[final[i][6]])
    write("lamp_shifts_styles.json", optional)
    write("lamp_shifts.json", idx)
    print(len(rr), len(rows), len(idx), sorted(drop), "optional", len(extra))


def write(name, idx):
    body = (json.dumps(idx, separators=(",", ":")) + "\n").encode()
    path = pl / name
    if not path.exists() or path.read_bytes() != body:
        tmp = path.with_suffix(".tmp")
        tmp.write_bytes(body)
        tmp.replace(path)


if __name__ == "__main__":
    create(Path(sys.argv[1]) / "Lamps")
