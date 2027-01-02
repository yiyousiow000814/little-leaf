"""Identify existing city lantern triangles by local recipe, preserving neighbours."""

import csv
import io
import json
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools" / sub) for sub in ("town", "wheat", "shell")]
import mesh
import places
import reg_banks
import things
from entry_corridor import corrected, decode
from scipy.spatial import cKDTree

PASSAGES = decode(ROOT / "game/terrain/places/passage.bin", True)[1]

TUNNELS = json.loads((ROOT / "game/terrain/tunnels/district.json").read_bytes())
BANK = {"maple": "枫林城", "crane": "白鹤城", "onsen": "雾泉乡"}


def chunks(slug):
    d = Path("game/town") / slug / "fixtures.json"
    for i, stream in enumerate(json.loads(d.read_bytes())["streams"]):
        path = d.with_name(f"fixtures{i:02d}.bin")
        with path.open("rb") as f:
            for mat, _ in stream:
                keep = mat in ("Props", "PorchLight")
                offset = f.tell()
                v = places.read(f, keep)
                places.read(f, False)
                c = places.read(f, keep)
                places.read(f, False)
                if not keep:
                    continue
                v = v.reshape(-1, 3, 3)
                c = (c.reshape(-1, 3, 4)[:, 0, :3] * 255).round().astype(int)
                if slug == "maple" and offset == 7316097:
                    assert len(v) == 4389
                    v = np.concatenate([v[:1974], v[2142:]])
                    c = np.concatenate([c[:1974], c[2142:]])
                relative = path.relative_to("game").as_posix()
                cut = TUNNELS.get(relative, {}).get(str(offset))
                if cut is not None:
                    size, intervals = cut
                    assert len(v) == size
                    if not intervals:
                        continue
                    v = np.concatenate([v[a:b] for a, b in intervals])
                    c = np.concatenate([c[a:b] for a, b in intervals])
                if (relative, offset) in PASSAGES:
                    # Main.detailed splices the passage before moving lights.
                    # Two blocks have unchanged lengths but different order.
                    data = np.zeros(v.shape[:2] + (10,), dtype="<f4")
                    data[:, :, :3] = v
                    data[:, :, 6:9] = c[:, None, :] / 255.0
                    moved = corrected(data, PASSAGES[relative, offset])
                    v = moved[:, :, :3]
                    c = np.rint(moved[:, 0, 6:9] * 255).astype(int)
                yield relative, offset, mat, v, c


def template(row):
    x, _, z, _, a, s, slug, _, y, _, _uid = row
    mesh.groups.clear()
    bank = slug in BANK
    f = mesh.Frame(x, z, y - (1.995 if bank else 1.807) * s, a, "Props")
    prop = {"kind": "lantern", "scale": s}
    if bank:
        reg_banks.fixture(BANK[slug], prop, f)
    else:
        things.fixture(prop, f)
    return {
        k: (
            np.array([face[:3] for face in v], dtype="<f4")[:, :, [0, 2, 1]],
            np.array([face[3] for face in v], int),
        )
        for k, v in mesh.groups.items()
    }


def locate(rows):
    grouped = defaultdict(list)
    for row in rows.values():
        grouped[row[6]].append(row)
    result = []
    for slug, batch in grouped.items():
        samples = {r[10]: template(r) for r in batch}
        matched = defaultdict(set)
        centra = np.array([[r[0], r[2]] for r in batch])
        for path, offset, mat, v, c in chunks(slug):
            lo = v.min((0, 1))[[0, 2]] - 0.55
            hi = v.max((0, 1))[[0, 2]] + 0.55
            candidates = np.flatnonzero(((lo < centra) & (hi > centra)).all(1))
            taken = set()
            for i in candidates:
                uid = batch[i][10]
                if mat not in samples[uid]:
                    continue
                target, shade = samples[uid][mat]
                low, high = target.min((0, 1)) - 0.004, target.max((0, 1)) + 0.004
                mask = np.flatnonzero(((low <= v[:, 0]) & (v[:, 0] <= high)).all(1))
                if not len(mask):
                    continue
                delta, idx = cKDTree(target.reshape(-1, 9)).query(
                    v[mask].reshape(-1, 9)
                )
                close = (delta < 0.005) & (shade[idx] == c[mask]).all(1)
                if not close.any():
                    continue
                assert not taken.intersection(mask[close])
                taken.update(mask[close])
                old = matched[uid, mat]
                assert not old.intersection(idx[close]) and len(set(idx[close])) == sum(
                    close
                )
                old.update(idx[close])
                faces = mask[close]
                for run in np.split(faces, np.flatnonzero(np.diff(faces) > 1) + 1):
                    result.append((path, offset, len(v), int(run[0]), len(run), uid))
        for uid, sample in samples.items():
            for mat, (target, shade) in sample.items():
                missing = sorted(set(range(len(target))) - matched[uid, mat])
                if missing:
                    # On the far side of the world four cap slivers collapse in float32.
                    # No pole, bracket or glazing triangles can be skipped.
                    assert (
                        slug in BANK
                        and mat == "Props"
                        and missing == [157, 163, 194, 200]
                    ), (slug, uid, mat, missing)
                    a, b, c = target[missing].transpose(1, 0, 2)
                    assert not np.cross(b - a, c - a).any()
    return result


DUPLICATE = {
    "antler": [11340],
    "barley": [
        13535,
        13537,
        13538,
        13539,
        13540,
        13542,
        13543,
        13544,
        13545,
        13546,
        13547,
    ],
    "crane": [11469, 11471, 11472, 11474, 11477, 11478, 11479, 11480],
    "persimmon": [11740, 11742, 11752, 11753, 11754, 11755, 11757, 11758],
}


def aliases(rows):
    result = {}
    for slug, ids in DUPLICATE.items():
        ids = set(ids) & rows.keys()
        near = defaultdict(list)
        for path, off, mat, v, c in chunks(slug):
            hue = [255, 226, 161] if slug in BANK else [255, 180, 85]
            pts = v[(c == hue).all(1)]
            if not len(pts):
                continue
            for uid in ids:
                x, _, z = rows[uid][:3]
                subset = pts[(abs(pts[:, :, [0, 2]] - [x, z]) < 0.56).all((1, 2))]
                if subset.size:
                    near[uid].extend(subset)
        for uid in ids:
            r = rows[uid].copy()
            r[6] = slug
            skin = np.array(near[uid]).astype(float)
            assert len(skin) == (24 if slug in BANK else 18)
            r[8] = skin[:, :, 1].min() + r[5] * (0.205 if slug in BANK else 0.46 * 0.39)
            result[uid] = r
    return result


def extract(folder, name="moved.json"):
    def load(name):
        return json.loads((folder / "Lamps" / name).read_bytes())

    before = {r[10]: r for r in load(name).values() if r[3] == 1}
    assert {10938, 12523} <= set(load("removed.json")).intersection(before)
    # Tunnel archive already excised both the light and its support. No
    # replacement at this site. The old position is in the skip list.
    holes = TUNNELS["town/onsen/fixtures00.bin"]
    assert holes["22991354"] == [24, []] and holes["23005314"] == [201, []]
    before.pop(13357, None)
    sections = sorted(locate(before))
    assert {r[-1] for r in sections} == set(before)
    report = folder / "lantern27.json"
    report.write_text(json.dumps(sections, separators=(",", ":")), encoding="utf8")
    print(len(before), len(sections), sum(r[-2] for r in sections))
    duplicates = sorted(locate(aliases(before)))
    (folder / "lanterndup27.json").write_text(
        json.dumps(duplicates, separators=(",", ":")), encoding="utf8"
    )
    print("Border duplicates", len(duplicates), sum(r[-2] for r in duplicates))
    return before, sections


def verify(rows, sections):
    # Independently compare the shared streaming patch, the map migration
    # sheet and the active light table, including two distinct border pairs.
    base = ROOT / "game/terrain/places"
    edits = json.loads((base / "lamp_shifts.json").read_bytes())
    archive = json.loads((base / "world_lamps.json").read_bytes())
    live = {r[10]: r for r in archive["old"] if r[10] not in archive["skip"]}
    ref = "6559126a:docs/design/world/codex/共用/路灯/旧灯挪了哪些.csv"
    raw = subprocess.check_output(["git", "show", ref]).decode("utf-8-sig")
    # The tactile-paving amendment has no kind column values. Resolve it
    # against the original fixtures, never against the previous fit offsets.
    origins = {(r[0], r[2]) for r in rows.values()}
    survey = {}
    for k in csv.DictReader(io.StringIO(raw)):
        xz = (float(k["旧 x"]), float(k["旧 y"]))
        if k["灯"] == "lantern" or (not k["灯"] and xz in origins):
            assert xz not in survey
            survey[xz] = k
    assert len(survey) == 279
    held = set(archive["skip"]).intersection(rows)
    assert held == {12559}
    assert set(rows) - live.keys() == {10938, 12015, 12523} | held
    additions = {r[10]: r for r in archive["new"]}
    for uid, x, z in [(1281, 24486.10, 6640.40), (1866, 25969.54, 11908.59)]:
        lamp = additions[uid]
        assert uid not in archive["skip"] and lamp[3] == 1
        assert np.linalg.norm(np.array(lamp[:3:2]) - [x, z]) <= 2.001
    assert not any(
        r[3] == 1 and abs(r[0] - 24488.0) < 0.5 and abs(r[2] - 7042.6) < 0.5
        for r in additions.values()
    )
    total = defaultdict(int)
    duplicates = sorted(locate(aliases(rows)))
    assert len(duplicates) == 35 + (13546 in rows) + (11740 in rows)
    extras = defaultdict(int)
    for path, off, n, first, count, uid in duplicates:
        length, plans = edits[path][str(off)]
        assert n == length
        (delta,) = [d for a, b, k, d in plans if [a, b, k] == [first, count, -uid]]
        assert delta == []
        extras[uid] += count
    for path, off, n, first, count, uid in sections:
        length, plans = edits[path][str(off)]
        assert n == length
        (delta,) = [d for a, b, k, d in plans if [a, b, k] == [first, count, uid]]
        total[uid] += count
        if uid not in live or str(uid) in archive["wall"]:
            assert delta == []
        else:
            assert np.allclose(
                np.array(rows[uid][:3]) + delta, live[uid][:3], rtol=0, atol=0.0002
            )
    folder = ROOT / "docs/design/godot3d/homes/round27/pendant"
    folder.mkdir(parents=True, exist_ok=True)
    with (folder / "lanterns.csv").open("w", encoding="utf8", newline="") as f:
        table = csv.writer(f, lineterminator="\n")
        table.writerow(
            [
                "id",
                "archive",
                "old_x",
                "old_z",
                "triangles",
                "duplicate_faces_removed",
                "action",
                "map_x",
                "map_z",
                "light_x",
                "light_y",
                "light_z",
                "final_x",
                "final_z",
            ]
        )
        for uid, r in sorted(rows.items()):
            item = [uid, r[6], r[0], r[2], total[uid], extras[uid]]
            k = survey.pop((r[0], r[2]), None)
            if uid in held:
                target = [float(k["新 x"]), float(k["新 y"])] if k else [r[0], r[2]]
                table.writerow(item + ["盲道暂缓", *target] + [""] * 5)
                continue
            if uid not in live:
                assert uid in (10938, 12015, 12523)
                assert k and k["怎么改"] == "拿掉"
                table.writerow(item + ["remove"] + [""] * 7)
                continue
            q = live[uid]
            if k and k["挂墙"] == "是":
                assert archive["wall"][str(uid)]
            else:
                assert str(uid) not in archive["wall"]
                delta = np.array(q[7:10]) - r[7:10]
                assert np.allclose(np.array(r[:3]) + delta, q[:3], rtol=0, atol=0.0003)
            target = [float(k["新 x"]), float(k["新 y"])] if k else [r[0], r[2]]
            assert np.linalg.norm(np.array(target) - q[0:3:2]) <= 2.001
            table.writerow(
                item + [k["怎么改"] if k else "净宽复查", *target, *q[7:10], q[0], q[2]]
            )
    assert set(survey) == {(22711.1, 7230.8)} and 13357 in archive["skip"]


if __name__ == "__main__":
    result = extract(
        Path(sys.argv[1]),
        sys.argv[2]
        if len(sys.argv) > 2 and sys.argv[2] != "--verify"
        else "moved.json",
    )
    if "--verify" in sys.argv:
        verify(*result)
