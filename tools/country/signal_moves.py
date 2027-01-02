"""Remove original #740 traffic signals only, and seat the new poles on actual sidewalks.

Run the signal/move/survey.gd probe first. It applies all normal streaming
patches except this one, so that cuts refer to current triangle offsets.
"""

import csv
import json
import struct
import subprocess as sp
import sys
import zlib
from collections import defaultdict
from pathlib import Path

import numpy as np

game = Path("game")
pl = game / "terrain/places"
dest = Path("docs/design/godot3d/homes/signal/move")


def get(rel):
    return sp.check_output(
        ["git", "-c", "gc.auto=0", "show", "b081c648:docs/design/world/codex/" + rel]
    )


def design():
    ss = json.loads(get("共用/红绿灯/每个路口用哪一款.json"))["红绿灯"]
    assert len(ss) == 61 and sum(r["新加"] for r in ss) == 14
    mapped = set()
    for city in {r["地方"] for r in ss}:
        for rec in json.loads(get(city + "/地图/小物件.geojson"))["features"]:
            props = rec["properties"]
            if props.get("kind") not in ("signal", "walksig"):
                continue
            mapped.add(
                (city, *rec["geometry"]["coordinates"], props["rot_y"], props["style"])
            )
    assert mapped == {(r["地方"], *r["点"], r["朝"], r["款"]) for r in ss}
    return dict(enumerate(ss, 1))


def read(out):
    rows = {}
    source = (out / "source.bin").read_bytes()
    with (out / "source.csv").open() as f:
        for slug, path, at, mat, pos, count in csv.reader(f):
            rows[(slug, path, int(at), int(mat))] = np.frombuffer(
                source, "<f4", int(count) * 9, offset=int(pos)
            ).reshape(-1, 3, 3)
    return rows


# Lit lenses were a separate, omitted material. Recover their source colors
# for the animation handoff, and check that none made the world atlas.
def phases(op, site, rows, slugs=("star", "crane")):
    result = {}
    for slug in slugs:
        x = json.loads((game / "town" / slug / "town_traffic.json").read_bytes())
        p = game / "town" / slug / "town_traffic00.bin"
        with p.open("rb") as f:
            for k, ii in x["streams"][0]:
                if k == "signallight":
                    assert (
                        slug,
                        f"town/{slug}/town_traffic00.bin",
                        f.tell(),
                        0,
                    ) not in rows
                a = []
                for j in range(4):
                    _n, m = struct.unpack("<II", f.read(8))
                    a.append(
                        zlib.decompress(f.read(m))
                        if k == "signallight"
                        else f.seek(m, 1)
                    )
                if k != "signallight":
                    continue
                for v, c in zip(
                    np.frombuffer(a[0], "<f").reshape(-1, 72, 3),
                    np.frombuffer(a[2], "<f").reshape(-1, 72, 4),
                ):
                    p = (v.min(0) + v.max(0)) / 2
                    d, i = min(
                        (np.linalg.norm(p[::2] - pos), i) for i, pos in op.items()
                    )
                    assert i not in result and abs(d - 0.3085) < 0.004, (p, i, d)
                    result[i] = [
                        *op[i],
                        *np.round(p.astype(float), 4),
                        "red" if c[0, 0] > 0.6 else "green",
                        "signal"
                        if len(site[i[0]]["换掉"]) == 2 and not i[1]
                        else "walksig",
                    ]
    assert set(result) == set(op)
    return result


# Both original types use a six-sided iron post, with three triangles per
# side. Check all first-edge radii in addition to the exact shaft height.
def rods(rows, op, ph, slugs=("star", "crane")):
    found = defaultdict(list)
    for (slug, path, at, mat), v in rows.items():
        if slug not in slugs or "streets" in path:
            continue
        lo = v.min((0, 1))
        hi = v.max((0, 1))
        hits = [
            (k, p)
            for k, p in op.items()
            if lo[0] <= p[0] <= hi[0] and lo[2] <= p[1] <= hi[2]
        ]
        if not hits:
            continue
        yy = np.ptp(v[:, :, 1], 1)
        for key, p in hits:
            signal = ph[key][-1] == "signal"
            count = 84 if signal else 58
            candidates = np.where(abs(yy - (3.89 if signal else 2.6)) < 0.0001)[0]
            for start in candidates:
                if start + count > len(v):
                    continue
                if np.linalg.norm(v[start, 0, ::2] - p) > 0.09:
                    continue
                sides = v[start : start + 18]
                if (
                    np.max(abs(np.linalg.norm(sides[:, :2, ::2] - p, axis=2) - 0.086))
                    > 0.002
                ):
                    continue
                found[key].append(
                    [path, at, len(v), int(start), count, v[start : start + count]]
                )
    return found


def cut_rows(op, ph, found, rows):
    assert set(op) - set(found) == {(6, 0)}
    # A pole straddles the source cell boundary. Its last six faces landed
    # in the next batch with the pedestrian light. Do not widen the cut.
    parts = []
    for at, start, n in [(1426013, 436, 78), (2606359, 0, 6)]:
        path = "town/star/town_traffic00.bin"
        batch = rows["star", path, at, 0]
        parts.append([path, at, len(batch), start, n, batch[start : start + n]])
    found[6, 0] = parts
    return validate_cuts(op, ph, found, 4658)


def validate_cuts(op, ph, found, expected):
    assert set(found) == set(op)
    result = {}
    for k, v in sorted(found.items()):
        sig = ph[k][-1] == "signal"
        ref = np.concatenate([r[-1] for r in v])
        assert len(ref) == (84 if sig else 58)
        assert np.max(np.linalg.norm(ref[:, :, ::2] - op[k], axis=2)) < 0.62
        assert abs(np.ptp(ref[:, :, 1]) - (4.553 if sig else 3.045)) < 0.002
        expected_lens = (
            ref[:, :, 1].min()
            + 0.34
            + (3.55 if sig else 2.26)
            + (1 if ph[k][-2] == "red" else -1) * (0.391 if sig else 0.192)
        )
        assert abs(ph[k][3] - expected_lens) < 0.001
        for p, a, num, b, n, _ in v:
            size, spans = result.setdefault(p, {}).setdefault(a, [num, []])
            assert num == size
            spans.append([b, n, *k])
    count = 0
    for batches in result.values():
        for num, spans in batches.values():
            spans.sort()
            end = 0
            for b, n, *_ in spans:
                assert b >= end and b + n <= num
                end = b + n
                count += n
    assert count == expected
    return result


def materials():
    result = {}
    for slug in ["star", "crane", "cloud", "oasis"]:
        x = json.loads((game / "town" / slug / "streets.json").read_bytes())
        p = game / "town" / slug / "streets00.bin"
        with p.open("rb") as f:
            for k, ii in x["streams"][0]:
                result[slug, f.tell()] = k
                for j in range(4):
                    _n, m = struct.unpack("<II", f.read(8))
                    f.seek(m, 1)
            assert f.tell() == p.stat().st_size
    return result


def heights(rows, targets, layers=None):
    mat = materials() if layers is None else layers
    land = defaultdict(list)
    for (slug, path, at, key), v in rows.items():
        if "traffic" in path:
            continue
        layer = mat.get((slug, path, at), mat.get((slug, at), "junction"))
        if layer not in [
            "Sidewalk",
            "Paving",
            "Asphalt",
            "Kerb",
            "junction",
            "Path",
            "Cobbles",
        ]:
            continue
        lo = v.min((0, 1))
        hi = v.max((0, 1))
        near = [
            (i, p)
            for i, p in targets.items()
            if lo[0] <= p[0] <= hi[0] and lo[2] <= p[1] <= hi[2]
        ]
        if not near:
            continue
        ll = v.min(1)
        hh = v.max(1)
        for i, (x, z) in near:
            vv = v[
                (ll[:, 0] <= x) & (hh[:, 0] >= x) & (ll[:, 2] <= z) & (hh[:, 2] >= z)
            ].astype(float)
            for a, b, c in vv:
                ab = b - a
                ac = c - a
                det = ab[0] * ac[2] - ac[0] * ab[2]
                if abs(det) < 1e-9:
                    continue
                dx = x - a[0]
                dz = z - a[2]
                t = (dx * ac[2] - dz * ac[0]) / det
                u = (dz * ab[0] - dx * ab[2]) / det
                if min(t, u, 1 - t - u) < -1e-6:
                    continue
                land[i].append((round(float(a[1] + t * ab[1] + u * ac[1]), 5), layer))
    return land


def adjust(site):
    suggestions = dest.parent / "width/suggest.csv"
    pts = {i: r["点"] for i, r in site.items()}
    with suggestions.open(encoding="utf-8-sig") as fp:
        for r in csv.DictReader(fp):
            i = int(r["id"])
            assert pts[i] == [float(r["old_x"]), float(r["old_z"])]
            pts[i] = [float(r["x"]), float(r["z"])]
    return pts


def build(out):
    site = design()
    rows = read(out)
    op = {(i, j): pt for i, r in site.items() for j, pt in enumerate(r.get("换掉", []))}
    assert len(op) == 70
    ph = phases(op, site, rows)
    found = rods(rows, op, ph)
    cuts = cut_rows(op, ph, found, rows)
    targets = adjust(site)
    hits = heights(rows, targets)
    assert all(len(hits[i]) == 1 and hits[i][0][1] == "Sidewalk" for i in targets)
    sites = [
        [x, hits[i][0][0], z, site[i]["朝"], site[i]["款"]]
        for i, (x, z) in targets.items()
    ]
    with (dest / "phase.csv").open("w", encoding="utf8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            ["id", "idx", "x", "z", "lens_x", "lens_y", "lens_z", "color", "type"]
        )
        for key, r in sorted(ph.items()):
            w.writerow([*key, *r])
    with (dest / "sites.csv").open("w", encoding="utf8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            [
                "id",
                "district",
                "street",
                "style",
                "design_x",
                "design_z",
                "x",
                "height",
                "z",
                "yaw",
                "removed",
                "reason",
            ]
        )
        for i, r in site.items():
            reason = (
                "按图"
                if r["点"] == targets[i]
                else {
                    3: "避开盲道",
                    21: "避开盲道并留出1.5米净宽",
                    42: "避让道路灯笼12786",
                    60: "避开原有街边设施",
                }.get(i, "留出1.5米净宽")
            )
            w.writerow(
                [
                    i,
                    r["地方"],
                    r.get("路", ""),
                    r["款"],
                    *r["点"],
                    *sites[i - 1][:4],
                    len(r.get("换掉", [])),
                    reason,
                ]
            )
    body = (
        json.dumps(
            {"sites": sites, "cuts": cuts}, ensure_ascii=False, separators=(",", ":")
        )
        + "\n"
    ).encode()
    path = pl / "signal_moves.json"
    if not path.exists() or path.read_bytes() != body:
        tmp = path.with_suffix(".tmp")
        tmp.write_bytes(body)
        tmp.replace(path)
    print(
        len(sites),
        "signals,",
        len(op),
        "removed,",
        sum(site[i]["点"] != p for i, p in targets.items()),
        "adjusted",
    )


if __name__ == "__main__":
    build(Path(sys.argv[1]))
