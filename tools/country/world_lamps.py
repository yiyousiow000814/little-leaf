"""Station and world street lights from #740. Anchors [x,y,z] are in metres; y is altitude."""

import argparse
import csv
import io
import json
import math
import struct
import subprocess
from pathlib import Path

import numpy as np
import places
from scipy.spatial import cKDTree

GAME = Path("game")
TOWN = GAME / "town"
KINDS = [
    "lamp",
    "lantern",
    "gaslamp",
    "glowlamp",
    "lowlamp",
    "leaflamp",
    "st_lamp",
    "sr_lamp",
]
REFERENCE = "e5067615c85771316d36353a773ec859f4f383c1"
PREVIOUS = "6559126a0599d9fc85e97f62b271fc61aa8ff9ef"
BASE = "1f6235e8f45856dc75e44eb599753759a6199a7f"
ROOT = "docs/design/world/codex/"


def git(*args):
    return subprocess.check_output(
        ["git", "-c", "gc.auto=0", "-c", "core.quotepath=false", *args]
    )


def load(file):
    return json.loads(file.read_bytes())


def towns():
    slugs = {load(f)["place"]: f.parent.name for f in sorted(TOWN.glob("*/earth.json"))}
    slugs.update(
        {
            load(f)["place"]: f.parent.name
            for f in sorted((GAME / "wheat").glob("*/village.json"))
        }
    )
    slugs.update({"麦丘村": "wheat", "贝壳岛": "shell", "城外": "outland"})
    return slugs


def from_git(src, wall_points=None):
    root = ROOT
    files = [
        k
        for k in git("ls-tree", "-r", "--name-only", src, "--", root)
        .decode()
        .splitlines()
        if k.endswith("/小物件.geojson")
    ]
    raw = io.BytesIO(
        subprocess.check_output(
            ["git", "-c", "gc.auto=0", "cat-file", "--batch"],
            input="".join(src + ":" + f + "\n" for f in files).encode(),
        )
    )
    rows = []
    for name in files:
        length = int(raw.readline().split()[-1])
        fs = json.loads(raw.read(length))["features"]
        raw.readline()
        slug = name[len(root) :].split("/")[0]
        for r in fs:
            prop = r["properties"]
            k = prop["kind"]
            if "lamp" in k or "lantern" in k:
                if prop.get("on_wall") and wall_points is not None:
                    wall_points.add(tuple(r["geometry"]["coordinates"]))
                rows.append(
                    [
                        slug,
                        k,
                        *r["geometry"]["coordinates"],
                        prop.get("angle", 0),
                        prop.get("scale", 1),
                    ]
                )
    return rows


def survey(rows, new):
    by = {(e[0], e[1], e[2], e[3]): e for e in rows}
    assert len(rows) == len(by)
    selected = []
    for m in new:
        k = (m["地方"], m["灯"], float(m["x"]), float(m["y"]))
        assert k in by, k
        e = by.pop(k)
        assert float(m["大小"]) == e[5]
        selected.append(e)
    return selected, list(by.values())


def unique(old):
    used = {}
    for row in sorted(old, key=lambda r: r[0] == "城外"):
        used.setdefault(tuple(row[2:4]), row)
    return list(used.values())


def offset(slug, k, a, s):
    if k == "lantern":
        if slug in ("maple", "crane", "onsen"):
            return (0, s * 1.995, 0)
        return (0.177 * s * math.cos(a), 1.807 * s, 0.177 * s * math.sin(a))
    if k == "glowlamp":
        h = 2.875
    elif k == "gaslamp":
        h = 2.9
    else:
        assert k == "lamp"
        h = {"leaf": 3.682, "coast": 3.526, "oasis": 3.536, "shell": 3.01}.get(
            slug, 3.415 if (TOWN / slug / "town_traffic.json").is_file() else 3.4395
        )
    return (0, s * h, 0)


def read_heights(path):
    return {
        int(r["id"]): r
        for r in csv.DictReader(path.read_text(encoding="utf-8-sig").splitlines())
    }


def row(x, y, z, k, a, s, slug, bulb, i):
    return [
        round(x, 4),
        round(y, 4),
        round(z, 4),
        KINDS.index(k),
        a,
        s,
        slug,
        *(round(v, 4) for v in bulb),
        i,
    ]


def added(points, heights, slugs):
    result = []
    for i, (town, k, x, z, a, s) in enumerate(points, 1):
        r = heights[i]
        assert x == float(r["x"]) and z == float(r["z"])
        y = float(r["y"])
        slug = slugs[town]
        dx, dy, dz = offset(slug, k, a, s)
        result.append(row(x, y, z, k, a, s, slug, (x + dx, y + dy, z + dz), i))
    return result


def installed(pts, heights, slugs):
    result = []
    state = {}
    missing = []
    trace = {}
    wearfile = (GAME / "terrain/places/wear.bin").read_bytes()
    bends = json.loads(wearfile[8 : 8 + struct.unpack_from("<I", wearfile)[0]])[1]
    anchors = {}
    broken = {}
    for file in sorted(TOWN.glob("*/town_traffic.json")):
        data = load(file)
        slug = file.parent.name
        if slug == "sylvan":
            continue
        for r in data.get("wear", []):
            if r["state"] not in ("out", "weakA", "weakB"):
                continue
            key = (r["x"], r["y"])
            broken[key] = r["state"]
            anchors[key] = (slug, *[r["x"], r["h"], r["y"]])
        for index, (x, z, y) in enumerate(data["lamps"]):
            xyz = (x, y, z)
            if slug in bends and index == bends[slug][0]:
                xyz = bends[slug][1]
            if slug == "onsen" and (x, z) == (23071.5, 7026.5):
                xyz = (x + 1.13, y + 0.18951, z + 0.47)
            anchors[x, z] = (slug, *xyz)
    for f in (GAME / "wheat").glob("**/village.json"):
        slug = f.parent.name
        for x, y, z in load(f)["lights"]:
            anchors[x, z] = (
                slug,
                x,
                y + (-0.019 if slug == "dukou" and abs(x - 10118.08) < 0.1 else 0.1295),
                z,
            )
    for k, x, z, y, a in load(GAME / "shell/island.json")["positions"]:
        if k in ("lamp", "lantern"):
            h = 2.104 if math.hypot(x - 5860.72, z - 15893.89) < 0.08 else 3.01
            anchors[x, z] = ("shell", x, y + h, z)
    surveyed = [(i, *r) for i, r in enumerate(pts, 10001) if r[1] in KINDS[:4]]
    xy = [(x, z) for i, t, k, x, z, a, s in surveyed]
    tree = cKDTree(xy)
    # Adjacent district maps also include a few border poles rounded to 0.1 m.
    duplicates = set()
    for j, k in tree.query_pairs(0.085):
        assert surveyed[j][1] != surveyed[k][1]
        duplicates.add(max(j, k))
    picked = {}
    for key, v in anchors.items():
        d, j = tree.query(key)
        if d > 1.4:
            assert key == (5871.4, 15782.3)
            continue
        if j in duplicates:
            j = next(
                i for i in tree.query_ball_point(xy[j], 0.085) if i not in duplicates
            )
        # wear.bin already removes the duplicate city export of these four poles.
        if j not in picked or v[0] in ("barley", "nori", "persimmon", "cedar"):
            picked[j] = v
    for j, (i, t, k, x, z, a, s) in enumerate(surveyed):
        if j in duplicates:
            continue
        r = heights[i]
        assert x == float(r["x"]) and z == float(r["z"])
        y = float(r["y"])
        slug = slugs[t]
        if (x, z) in broken:
            state[str(i)] = broken[x, z]
        if j in picked:
            slug, bx, by, bz = picked[j]
            if slug == "shell" or (x, z) == (23071.5, 7026.5):
                x, z = bx, bz
            bulb = (bx, by, bz)
            trace[i] = "archive"
        else:
            dx, dy, dz = offset(slug, k, a, s)
            if slug != "outland" and k == "lantern":
                trace[i] = "map-height"
            else:
                missing.append(i)
                trace[i] = "restored"
            bulb = (x + dx, y + dy, z + dz)
        result.append(row(x, y, z, k, a, s, slug, bulb, i))
    result.append(
        row(
            5871.4, 2.11, 15782.3, "lamp", 0, 1, "shell", (5871.4, 5.12, 15782.3), 15001
        )
    )
    trace[15001] = "shell-only"
    return result, state, missing, trace


def chunks(slug):
    result = []
    d = TOWN / slug / "fixtures.json"
    data = json.loads(d.read_bytes())
    for i, stream in enumerate(data["streams"]):
        with d.with_name(f"fixtures{i:02}.bin").open("rb") as f:
            for mat, _ in stream:
                keep = mat in ("Props", "PorchLight")
                v = places.read(f, keep)
                places.read(f, False)
                c = places.read(f, keep)
                places.read(f, False)
                if keep:
                    result.append((v.reshape(-1, 3), c.reshape(-1, 4)))
    return result


def find_lanterns(rows, traces, wear):
    """Use lampshade vertices in the shipped fixture batches including authored offsets."""
    unfit = []
    for slug in sorted({r[6] for r in rows if traces[r[10]] == "map-height"}):
        groups = chunks(slug)
        v = np.concatenate([q[0] for q in groups])
        c = (np.concatenate([q[1] for q in groups])[:, :3] * 255).round().astype(int)
        central = slug in ("maple", "crane", "onsen")
        color = (255, 226, 161) if central else (255, 180, 85)
        mask = np.all(c == color, axis=1)
        if central:
            mask |= np.all(c == (140, 131, 118), axis=1)
        v = v[mask]
        c = c[mask]
        for r in rows:
            if r[6] != slug or traces[r[10]] != "map-height":
                continue
            x, _y, z, _, _a, s, _, bx, _by, bz, id = r
            match = np.linalg.norm(v[:, [0, 2]] - [bx, bz], axis=1) < 0.32 * s + 0.002
            pts = v[match]
            if len(pts) != (72 if central else 54):
                unfit.append((id, slug, x, z, s, len(pts)))
                continue
            mid = np.mean(pts.astype(float), axis=0)
            if central:
                mid[1] = (float(pts[:, 1].max()) + float(pts[:, 1].min())) * 0.5
                if np.all(c[match] == (140, 131, 118)):
                    wear[str(id)] = "out"
            else:
                mid[1] = float(pts[:, 1].min()) + 0.46 * 0.39 * s
            r[7:10] = [round(float(q), 4) for q in mid]
            traces[id] = "fixtures"
    return unfit


def fix(rows, wear, missing, trace):
    for r in rows:
        i = r[10]
        if i in (13180, 13274):
            r[7:10] = (
                [11451.245, 214.400, 3688.487]
                if i == 13274
                else [6973.626, 33.300, 1248.443]
            )
            r[4] = round(
                math.atan2(0.0096, 1.0) if i == 13274 else math.atan2(-0.973, -0.2307),
                6,
            )
            missing.remove(i)
            trace[i] = "shed"
        if r[3] == 3 and i not in missing:
            r[8] = round(r[8] - 0.025, 4)
        if i == 12044:
            r[7:10] = [21197.299, 49.067, 12920.423]
            trace[i] = "cherry-fixture"
        if i in (10085, 13272):
            x, _, z, _, a, s = r[:6]
            r[7:10] = [
                round(x + 0.571 * s * math.cos(a), 4),
                round((510.14886 if i == 10085 else 302.92804) + 1.737 * s, 4),
                round(z + 0.571 * s * math.sin(a), 4),
            ]
            trace[i] = "repair"
            wear[str(i)] = "out"
        if i == 13273:
            missing.append(i)
            trace[i] = "restored"


def save(out):
    path = GAME / "terrain/places/world_lamps.json"
    tmp = path.with_suffix(".tmp")
    tmp.write_text(
        json.dumps(out, separators=(",", ":")) + "\n", encoding="utf8", newline="\n"
    )
    tmp.replace(path)


def bases(rows, trace):
    # Resolve elevated footings where a terrain sample underneath the bridge
    # or dock is not the physical top used by the baked traffic mesh.
    special = {}
    for slug in sorted({r[6] for r in rows}):
        points = [
            r
            for r in rows
            if r[6] == slug
            and trace[r[-1]] == "archive"
            and (r[3] != 1 or slug == "shell")
            and not (2.7 if r[3] == 0 else 2.3) <= r[8] - r[1] <= 4.1
        ]
        if not points:
            continue
        if slug in (
            "leaf",
            "shell",
            "wheat",
            "dongcha",
            "dukou",
            "huwei",
            "nanmai",
            "luoyu",
            "qiaotou",
        ):
            for r in points:
                if slug == "shell":
                    h = (
                        2.104
                        if math.hypot(r[0] - 5860.72, r[2] - 15893.89) < 0.08
                        else 3.01
                    )
                elif slug == "leaf":
                    h = 3.682
                else:
                    h = 3.4395
                r[1] = round(r[8] - h, 4)
                special[r[-1]] = r[1]
            continue
        d = TOWN / slug / "town_traffic.json"
        for i, stream in enumerate(load(d)["streams"]):
            with d.with_name(f"town_traffic{i:02}.bin").open("rb") as f:
                for mat, _ in stream:
                    v = places.read(f, mat == "traffic")
                    for _ in range(3):
                        places.read(f, False)
                    if mat != "traffic":
                        continue
                    v = v.reshape(-1, 3)
                    low, high = v.min(axis=0), v.max(axis=0)
                    for r in points:
                        x, _, z = r[:3]
                        if (
                            x + 0.28 < low[0]
                            or x - 0.28 > high[0]
                            or z + 0.28 < low[2]
                            or z - 0.28 > high[2]
                        ):
                            continue
                        a = np.linalg.norm(v[:, [0, 2]] - [x, z], axis=1)
                        hit = (
                            (a < 0.26) & (v[:, 1] > r[8] - 4.2) & (v[:, 1] < r[8] - 2.1)
                        )
                        if not hit.any():
                            continue
                        h = float(np.min(v[hit, 1])) + {
                            "coast": 0.32,
                            "oasis": 0.251,
                        }.get(slug, 0.44)
                        special[r[-1]] = min(round(h, 4), special.get(r[-1], math.inf))
    for r in rows:
        if r[-1] in special:
            r[1] = special[r[-1]]
        if trace[r[-1]] == "fixtures" and not 0.8 < r[8] - r[1] < 2.7:
            r[1] = round(
                r[8] - (1.995 if r[6] in ("maple", "crane", "onsen") else 1.807) * r[5],
                4,
            )
            special[r[-1]] = r[1]
    return special


SKIP = [
    13273,
    13642,
    13669,
    13840,
    13856,
    13880,
    13950,
    13953,
    13954,
    13955,
    13971,
    # Original positions are outside the tunnel lining or intersect it.
    13658,
    13659,
    13660,
    13661,
    13662,
    13663,
    13843,
    13844,
    13854,
    13922,
    13923,
    13924,
    13925,
    14056,
    14057,
    14058,
    14059,
    14060,
]
DIR = Path("docs/design/godot3d/homes/round26/grade")


def emit(file, head, rows):
    with file.open("w", encoding="utf8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(head)
        w.writerows(rows)


# Original slots are permanent. The former overlap filter collapsed six
# sub-9 cm pairs on urban boundaries. Their new destinations are distinct.
SPLIT = {
    12429,
    12107,
    12430,
    12108,
    13411,
    13120,
    13412,
    13121,
    13413,
    13127,
    13415,
    13133,
}
PREVIOUS_DATA = Path("docs/design/godot3d/homes/round27/grade")
SURVEY = Path("docs/design/godot3d/homes/round28/grade")


def heights_for(folder):
    original = read_heights(PREVIOUS_DATA / "survey.csv")
    if folder != PREVIOUS_DATA:
        revised = read_heights(folder / "survey.csv")
        assert len(revised) == 51
        original.update(revised)
    return original


def spreadsheet(rev, title):
    content = git("show", rev + ":" + ROOT + "共用/路灯/" + title + ".csv")
    return list(csv.DictReader(io.StringIO(content.decode("utf-8-sig"))))


def archives(slugs, raw, changes):
    # Use the actual prior meshes, including the glass and leaning head
    # repairs. Do not attach lights to an adjacent map marker by proximity.
    old = unique(raw)
    heights = read_heights(DIR / "survey.csv")
    rows, wear, missing, trace = installed(old, heights, slugs)
    unmatched = find_lanterns(rows, trace, wear)
    assert {r[0] for r in unmatched} == {10085, 12044, 13272, 13273}
    fix(rows, wear, missing, trace)
    bases(rows, trace)
    contents = {r[10]: r for r in rows}
    lookup = {(r[0], r[2], r[3]): r for r in raw}
    lights = []
    for i in sorted(SPLIT):
        change = changes[i]
        place = change["地方"]
        x, z = float(change["旧 x"]), float(change["旧 y"])
        _, kind, x, z, angle, size = lookup[place, x, z]
        slug = slugs[place]
        if kind == "lamp":
            xyz = load(TOWN / slug / "town_traffic.json")["lamps"]
            bx, bz, by = next(r for r in xyz if r[:2] == [x, z])
            trace[i] = "archive"
        else:
            assert kind == "lantern"
            bx, by, bz = (
                x + 0.177 * size * math.cos(angle),
                0,
                z + 0.177 * size * math.sin(angle),
            )
            trace[i] = "map-height"
        contents[i] = row(
            x, float(heights[i]["y"]), z, kind, angle, size, slug, (bx, by, bz), i
        )
        if kind == "lantern":
            lights.append(contents[i])
    unmatched = find_lanterns(lights, trace, wear)
    assert not unmatched
    return contents, wear, missing


def records(revision=REFERENCE):
    old = survey(from_git(BASE), spreadsheet(BASE, "新加的路灯"))[1]
    archive = dict(enumerate(unique(old), 10001))
    keys = {tuple(r[2:4]): i for i, r in archive.items()}
    shifts = spreadsheet(revision, "旧灯挪了哪些")
    changes = {keys[float(r["旧 x"]), float(r["旧 y"])]: r for r in shifts}
    assert len(changes) == len(shifts) == (1152 if revision == PREVIOUS else 1163)
    # The tactile paving addendum omits place and type. Resolve those
    # only by exact original coordinate and verify the latest GeoJSON.
    for i, c in changes.items():
        if not c["地方"] and not c["灯"]:
            c["地方"], c["灯"] = archive[i][:2]
    removed = [i for i, r in changes.items() if r["怎么改"] == "拿掉"]
    assert set(removed) == {10938, 12523, 12015, 10979, 12037, 10386}
    added_rows = spreadsheet(revision, "新加的路灯")
    wall_points = set()
    fresh, geo = survey(from_git(revision, wall_points), added_rows)
    assert len(fresh) == 2703
    positions = {(r[0], r[1], r[2], r[3]): r for r in geo}
    wall_ids = {i for i, r in enumerate(added_rows, 1) if r["挂墙"] == "是"}
    scheduled = {tuple(fresh[i - 1][2:4]) for i in wall_ids}
    mapped = {(r[2], r[3]) for r in geo}
    for i, c in changes.items():
        assert (float(c["旧 x"]), float(c["旧 y"])) not in mapped
        if i in removed:
            continue
        point = float(c["新 x"]), float(c["新 y"])
        assert (c["地方"], c["灯"], *point) in positions, (i, c)
        if c["挂墙"] == "是":
            scheduled.add(point)
            wall_ids.add(i)
    assert scheduled == wall_points and len(wall_ids) == 27
    # Retain every entry in the legacy map, except its two explicit deletions.
    indices = {tuple(r[2:4]) for r in old if r[1] in KINDS[:4]}
    for c in changes.values():
        indices.remove((float(c["旧 x"]), float(c["旧 y"])))
        if c["新 x"]:
            indices.add((float(c["新 x"]), float(c["新 y"])))
    assert indices == {tuple(r[2:4]) for r in geo if r[1] in KINDS[:4]}
    return old, fresh, changes, removed, wall_ids


def points(folder, new, changes, records, removed, missing, data=SURVEY):
    folder.mkdir(parents=True, exist_ok=True)
    emit(
        folder / "points.csv",
        ("id", "x", "z"),
        [(i, r[2], r[3]) for i, r in enumerate(new, 1)],
    )
    emit(
        folder / "points_old.csv",
        ("id", "x", "z"),
        [(i, r["新 x"], r["新 y"]) for i, r in changes.items() if i not in removed],
    )
    local = (
        read_heights(data / "adjust.csv").keys()
        | read_heights(data / "held.csv").keys()
    )
    extra = sorted(local & (records.keys() - changes.keys() - set(missing)))
    (folder / "moved.json").write_text(
        json.dumps({k: records[k] for k in [*changes, *extra]}), encoding="utf8"
    )
    (folder / "removed.json").write_text(json.dumps(removed), encoding="utf8")


def position(r, h):
    x, y, z = (float(h[col]) for col in ("x", "y", "z"))
    # The source poles are translated, not regenerated. Their glass,
    # support, wear and lean remain in the same local frame.
    bulb = [r[7 + j] + value - r[j] for j, value in enumerate((x, y, z))]
    return row(x, y, z, KINDS[r[3]], r[4], r[5], r[6], bulb, r[10])


def assemble(new, changes, removed, wall_ids, existing, wear, missing, data=SURVEY):
    heights = heights_for(data)
    fresh = added(new, heights, towns())
    entries = {r[10]: r for r in fresh}
    for i, c in changes.items():
        if i in removed:
            del existing[i]
            continue
        h = heights[i]
        assert (float(h["x"]), float(h["z"])) == (float(c["新 x"]), float(c["新 y"]))
        existing[i] = position(existing[i], h)
    # The earlier tunnel pass removed both original poles. These fixtures
    # can only be rebuilt where the current tunnel lining leaves room.
    for i in (13258, 13357):
        r = existing[i]
        assert i not in missing and r[6] in ("snow", "onsen")
        dx, dy, dz = offset(r[6], KINDS[r[3]], r[4], r[5])
        r[7:10] = [round(r[j] + v, 4) for j, v in enumerate((dx, dy, dz))]
        missing.append(i)
    entries.update(existing)
    for i, h in read_heights(data / "adjust.csv").items():
        r = entries[i]
        assert i not in wall_ids
        assert math.hypot(float(h["x"]) - r[0], float(h["z"]) - r[2]) <= 2.0001
        entries[i] = position(r, h)
    wall = load(PREVIOUS_DATA / "wall.json")
    assert set(map(int, wall)) == wall_ids
    for key, mount in wall.items():
        assert len(mount) in (4, 6)
        x, y, z, angle = mount[:4]
        r = entries[int(key)]
        distance = mount[5] if len(mount) == 6 else 0.5 * r[5]
        r[7:10] = [
            round(x + math.cos(angle) * distance, 4),
            round(y, 4),
            round(z + math.sin(angle) * distance, 4),
        ]
    # Only the older, unbuilt sites at tunnels, canopies and a snowy eave
    # persist. Reassess the new placements using their new survey IDs.
    held = read_heights(data / "held.csv")
    for i, source in held.items():
        r = entries[i]
        assert all(float(source[c]) == r[j] for j, c in enumerate(("x", "y", "z")))
    skip = SKIP + list(held)
    assert len(set(skip)) == len(skip) and set(skip) <= entries.keys()
    assert set(missing) <= existing.keys()
    # The unbuilt tunnel and canopy lights were never in the scenery.
    # Other legacy holds must be explicit removals in the relocation pass.
    retire = set(skip) & existing.keys() - set(missing)
    assert retire <= held.keys() and 10016 in retire
    assert not set(skip).intersection(wall_ids)
    out = {
        "kinds": KINDS,
        "new": [entries[r[10]] for r in fresh],
        "old": [entries[i] for i in existing],
        "wear": wear,
        "missing": sorted(missing),
        "skip": skip,
        "variants": {"13180": "workshop", "13274": "workshop"},
        "wall": wall,
    }
    active = [r for i, r in entries.items() if i not in skip]
    assert len(entries) == len(fresh) + len(existing) == 6668
    assert not set(missing).intersection(wall_ids)
    assert all(0.45 < r[8] - r[1] < 6 for r in active)
    assert not cKDTree([r[0:3:2] for r in active]).query_pairs(0.09)
    print(
        len(active), "active locations,", len(wall), "wall brackets,", len(skip), "held"
    )
    return out


def relocation_report(indexed, archive):
    # Retain historical adjustments in the before column. Eleven original
    # posts moved for the first time, so their anchors come from the model.
    previous = read_heights(PREVIOUS_DATA / "survey.csv")
    previous.update(read_heights(PREVIOUS_DATA / "adjust.csv"))
    sample = read_heights(SURVEY / "survey.csv")
    original = heights_for(SURVEY)
    for i in read_heights(SURVEY / "adjust.csv"):
        if i not in sample:
            if i in original:
                point = original[i]
            else:
                point = dict(zip(("x", "y", "z"), archive[i][:3], strict=True))
            sample[i] = point
    rows = []
    for i, point in sorted(sample.items()):
        before = (
            [round(float(previous[i][key]), 4) for key in ("x", "y", "z")]
            if i in previous
            else archive[i][:3]
        )
        planned = [float(point[key]) for key in ("x", "y", "z")]
        after = indexed[i][:3]
        if before == after:
            continue
        shift = math.dist(planned[::2], after[::2])
        assert shift <= 2.0
        rows.append(
            [
                i,
                indexed[i][6],
                "new" if i < 10000 else "old",
                *before,
                *planned,
                *after,
                round(shift, 5),
            ]
        )
    emit(
        SURVEY / "changes.csv",
        [
            "id",
            "area",
            "origin",
            "before_x",
            "before_y",
            "before_z",
            "plan_x",
            "surface_y",
            "plan_z",
            "x",
            "y",
            "z",
            "correction_m",
        ],
        rows,
    )


def reports(out, changes, archive):
    indexed = {r[10]: r for r in out["new"] + out["old"]}
    relocation_report(indexed, archive)
    shifts = read_heights(SURVEY / "adjust.csv")
    heights = heights_for(SURVEY)
    with_old = []
    for i, c in changes.items():
        r = indexed.get(i)
        old = archive[i]
        anchor = out["wall"].get(str(i), r)[:3] if r else ["", "", ""]
        with_old.append(
            [i, c["地方"], c["怎么改"], *old[:3], c["新 x"], c["新 y"], *anchor]
        )
    emit(
        SURVEY / "old.csv",
        (
            "id",
            "map",
            "action",
            "old_x",
            "old_y",
            "old_z",
            "plan_x",
            "plan_z",
            "x",
            "y",
            "z",
        ),
        with_old,
    )
    override = []
    for i in sorted(set(shifts) | set(map(int, out["wall"]))):
        h = heights.get(i)
        if h is None:
            h = {"x": archive[i][0], "z": archive[i][2]}
        r = indexed[i]
        wall = out["wall"].get(str(i))
        point = wall[:3] if wall else r[:3]
        planar = math.hypot(point[0] - float(h["x"]), point[2] - float(h["z"]))
        assert planar <= 2.0
        override.append(
            [
                i,
                r[6],
                h["x"],
                h["z"],
                *point,
                round(planar, 4),
                "wall" if wall else "pole",
            ]
        )
    emit(
        SURVEY / "local.csv",
        ("id", "area", "map_x", "map_z", "x", "y", "z", "metres", "support"),
        override,
    )


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument(
        "--points",
        type=Path,
        help="export two coordinate tables and the previous lamp records",
    )
    cli.add_argument("--candidate", type=Path, help="write isolated QA output")
    cli.add_argument(
        "--apply", action="store_true", help="replace the runtime lamp records"
    )
    cli.add_argument(
        "--round27",
        action="store_true",
        help="survey the previous map without changing the current game",
    )
    args = cli.parse_args()
    if args.round27 and args.apply:
        cli.error("the previous survey is read-only")
    data = PREVIOUS_DATA if args.round27 else SURVEY
    old, new, changes, removed, walls = records(PREVIOUS if args.round27 else REFERENCE)
    existing, wear, missing = archives(towns(), old, changes)
    if args.points:
        points(args.points, new, changes, existing, removed, missing, data)
        return
    archive = existing.copy()
    out = assemble(new, changes, removed, walls, existing, wear, missing, data)
    if args.candidate:
        args.candidate.write_text(
            json.dumps(out, separators=(",", ":")) + "\n", encoding="utf8", newline="\n"
        )
    elif args.apply:
        reports(out, changes, archive)
        save(out)
    elif not args.round27:
        assert out == load(GAME / "terrain/places/world_lamps.json")


if __name__ == "__main__":
    main()
