"""Audit the unmodified #740 close meshes and in-game door locations.

Geometry uses (east, north, elevation) internally to match the design. No
physical shapes are added for any of the checked surfaces.
"""

import csv
import itertools
import json
import struct
import subprocess as sp
import sys
import zlib
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

game = Path("game")
out = Path(sys.argv[1])
strict = "--clearance" in sys.argv
dest = out if strict else Path(__file__).parent
headroom = 2.15 if strict else 2.0
ne = game / "town/elder_near"
ed = game / "terrain/elder"
N = json.loads((ne / "near.json").read_bytes())
D = json.loads(
    sp.check_output(
        [
            "git",
            "-c",
            "gc.auto=0",
            "show",
            "6914b995:docs/design/world/codex/精灵森林/古树/位置.json",
        ]
    )
)
E = json.loads((ed / "entries.json").read_bytes())
H = [r for r in D["屋"] if r["编号"] in [133, 139, 160, 162]]

WALK = D["走法"]
P = []
W = []
I = []
T = []
for i, y in enumerate(WALK):
    m = np.array(y["中线"])
    t = np.arange(0, m[-1, 0] + 0.1, 0.25)
    P.append(np.stack([np.interp(t, m[:, 0], m[:, k]) for k in (1, 2, 3)], 1))
    W.append(np.full(len(t), y["宽"] / 2))
    I.append(np.full(len(t), i))
    T.append(t)
P = np.vstack(P)
W = np.concatenate(W)
I = np.concatenate(I)
T = np.concatenate(T)
K = cKDTree(P[:, :2])
xform = {r["网格"][0]: np.array(r["原点"], np.float32) for r in N["块"]}


def batches():
    with (out / "source.csv").open() as f:
        for key, at, n, m in csv.reader(f):
            at, n, m = int(at), int(n), int(m)
            v = np.memmap(out / "source.bin", "<f4", "r", offset=at, shape=(n, 3))
            tri = np.memmap(
                out / "source.bin", "<i4", "r", offset=at + n * 12, shape=(m // 3, 3)
            )
            yield key, (v + xform[key])[:, [0, 2, 1]].astype(float), tri


def openings():
    for h in H:
        target = np.array(h["门前的点"])
        e = min(E, key=lambda r: np.linalg.norm(np.array(r[1])[[0, 2, 1]] - target))
        centre = np.array(e[1])[[0, 2, 1]]
        a = e[2]
        M = np.array(
            [[np.cos(a), np.sin(a), 0], [-np.sin(a), np.cos(a), 0], [0, 0, 1.0]]
        )
        yield h, e, centre, M


def original():
    hits = []

    for key, v, tri in batches():
        for lo in range(0, len(v), 200000):
            part = v[lo : lo + 200000]
            dist, j = K.query(part[:, :2], k=6, distance_upper_bound=2.2)
            ok = np.isfinite(dist)
            j = np.where(ok, j, 0)
            dz = part[:, 2:] - P[j][..., 2]
            good = ok & (dist < W[j] * 0.75) & (dz > 0.15) & (dz < 2.0)
            for index in np.flatnonzero(good.any(1)):
                rank = good[index].argmax()
                target = j[index, rank]
                hits.append(
                    [
                        key,
                        int(index + lo),
                        int(I[target]),
                        WALK[I[target]]["名"],
                        T[target],
                        *part[index],
                        dist[index, rank],
                        dz[index, rank],
                        2 * W[target],
                    ]
                )

    return hits


def segments():
    for rid, row in enumerate(WALK):
        points = np.array(row["中线"])
        for a, b in itertools.pairwise(points):
            n = max(1, int(np.ceil(np.linalg.norm(a[1:] - b[1:]))))
            for j in range(n):
                yield rid, a + (b - a) * j / n, a + (b - a) * (j + 1) / n
    for h, e, c, M in openings():
        r = np.array(h["门前的点"])
        a = np.r_[0.0, r]
        b = np.r_[np.linalg.norm(r - c), c]
        if strict:
            # Include the entire board and 20 cm to either side. Sweep
            # one metre each way from its face, in four half-metre spans.
            for j in range(-2, 2):
                line = c + M[:, 1] * (-.106 + j * .5)
                yield -1000-h["编号"], np.r_[0, line], np.r_[.5, line + M[:, 1] * .5]
        for j in range(8):
            yield -h["编号"], a + (b - a) * j / 8, a + (b - a) * (j + 1) / 8


sgs = list(segments())
rid = np.array([r for r, a, b in sgs])
A = np.vstack([a for r, a, b in sgs])
B = np.vstack([b for r, a, b in sgs])
half = np.array([min(0.75, WALK[r]["宽"] * 0.375) if r >= 0 else 0.6 for r in rid])
if strict:
    half = np.where(rid < -1000, .796, .75)
vector = B[:, 1:] - A[:, 1:]
length = np.linalg.norm(vector[:, :2], axis=1)
along = vector[:, :2] / length[:, None]
lateral = np.stack([-along[:, 1], along[:, 0]], 1)
mid = (A[:, 1:] + B[:, 1:]) * 0.5 + [0, 0, (headroom + .15) * .5]


def parts():
    for key, v, tri in batches():
        hits = np.flatnonzero(((mid >= v.min(0) - 2) & (mid <= v.max(0) + 2)).all(1))
        if not len(hits):
            continue
        tree = cKDTree(mid[hits])
        for start in range(0, len(tri), 100000):
            tt = tri[start : start + 100000]
            lo = np.minimum(np.minimum(v[tt[:, 0]], v[tt[:, 1]]), v[tt[:, 2]])
            hi = np.maximum(np.maximum(v[tt[:, 0]], v[tt[:, 1]]), v[tt[:, 2]])
            # Segment centre to endpoint <= .5 m, half height <= 1 m, lateral <= .796 m.
            centre = (lo + hi) * 0.5
            radius = np.linalg.norm(hi - lo, axis=1) * 0.5 + (1.85 if strict else 1.7)
            ds, _ = tree.query(centre, distance_upper_bound=max(radius))
            ix = np.flatnonzero(ds <= radius)
            if not len(ix):
                continue
            raw = tree.query_ball_point(centre[ix], radius[ix])
            group = np.repeat(ix, [len(rr) for rr in raw])
            slot = hits[np.concatenate(raw)]
            # Reject disjoint world AABBs before changing frame.
            vs = v[tt[group]] - A[slot, 1:][:, None, :]
            t = np.einsum("rpk,rk->rp", vs[:, :, :2], along[slot])
            x = np.einsum("rpk,rk->rp", vs[:, :, :2], lateral[slot])
            h = vs[:, :, 2] - t * (vector[slot, 2] / length[slot])[:, None]
            keep = (
                (t.max(1) >= 0)
                & (t.min(1) <= length[slot])
                & (x.max(1) >= -half[slot])
                & (x.min(1) <= half[slot])
                & (h.max(1) >= 0.15)
                & (h.min(1) <= headroom)
            )
            if keep.any():
                yield (
                    key,
                    start + group[keep],
                    slot[keep],
                    np.stack([t[keep], x[keep], h[keep]], -1),
                )


def clip(arr, axis, sign, cut):
    if len(arr) == 0:
        return arr
    prev = arr[-1]
    q = (prev[axis] - cut) * sign
    result = []
    for p in arr:
        d = (p[axis] - cut) * sign
        if (d >= 0) != (q >= 0):
            result.append((p * q - prev * d) / (q - d))
        if d >= 0:
            result.append(p)
        q = d
        prev = p
    return np.asarray(result)


def box(tri, limits):
    for a, lo, hi in limits:
        tri = clip(tri, a, 1, lo)
        tri = clip(tri, a, -1, hi)
        if not len(tri):
            break
    return tri


def to_world(s, p):
    return A[s, 1:] + vector[s] * p[0] / length[s] + np.r_[lateral[s] * p[1], p[2]]


def survey():
    table = []
    for key, idx, slots, tris in parts():
        for face, s, tri in zip(idx, slots, tris):
            arr = box(tri, [(0, 0, length[s]), (1, -half[s], half[s]), (2, 0.15, headroom)])
            if len(arr) == 0:
                continue
            for mode, radius, low, high in [
                ("field", half[s], 0.15, headroom),
                ("body", 0.185, 0.331, 1.601),
                ("head", 0.185, 1.51, 1.8),
                ("view", 0.000001, 1.509999, 1.510001),
                ("eye", 0.000001, 1.699999, 1.700001),
                ("axis", 0.000001, 0.15, headroom),
            ]:
                hit = box(arr, [(1, -radius, radius), (2, low, high)])
                if not len(hit):
                    continue
                p = hit.mean(axis=0)
                pt = to_world(s, p)
                run = int(rid[s])
                table.append(
                    [
                        run,
                        mode,
                        key,
                        int(face),
                        A[s, 0] + (B[s, 0] - A[s, 0]) * p[0] / length[s],
                        *pt,
                        p[2],
                        p[1],
                        min(hit[:, 2]),
                        max(hit[:, 2]),
                    ]
                )
    return table


def doors():
    table = []
    for key, v, tri in batches():
        for h, e, c, M in openings():
            if np.any(v.min(axis=0) > c + 4) or np.any(v.max(axis=0) < c - 4):
                continue
            loc = (v - c) @ M
            use = loc[tri]
            boxlo = [-0.59, -0.107, 0.015]
            boxhi = [0.59, -0.105, 2.285]
            ok = (use.min(1) <= boxhi).all(1) & (use.max(1) >= boxlo).all(1)
            for idx in np.flatnonzero(ok):
                hit = box(
                    use[idx],
                    [(0, -0.59, 0.59), (1, -0.106001, -0.105999), (2, 0.015, 2.285)],
                )
                if not len(hit):
                    continue
                # Clip against each closed board in thresholds.gd. Keep
                # clear of the 3 mm bevels and the joints between boards.
                centres = [
                    side * (0.596 - (j + 0.5) * 0.149)
                    for side in (-1.0, 1.0)
                    for j in range(4)
                ]
                patches = [
                    box(hit, [(0, x - 0.0705, x + 0.0705), (2, 0.018, 2.282)])
                    for x in centres
                ]
                hit = max(
                    patches, key=lambda r: np.ptp(r, axis=0).sum() if len(r) else -1.0
                )
                if not len(hit):
                    continue
                table.append(
                    [
                        h["编号"],
                        e[0],
                        key,
                        int(idx),
                        *(hit.mean(0) @ M.T + c),
                        *hit.mean(0),
                    ]
                )
    return table


def walksolids():
    for key in ["paths", "hollows", "spans", "free", "rooms", "supports"]:
        with (ed / (key + ".bin")).open("rb") as f:
            while header := f.read(44):
                *bbox, nv, ns, _ni, _size, packed = struct.unpack("<6f5I", header)
                data = zlib.decompress(f.read(packed))
                if not ns:
                    continue
                xyz = np.frombuffer(data, "<f4", nv * 3).reshape(-1, 3)
                ids = np.frombuffer(data, "<i4", ns, nv * 28).reshape(-1, 3)
                yield key, np.array(bbox)[[0, 2, 1, 3, 5, 4]], xyz[ids][:, :, [0, 2, 1]]


def decks(xyz):
    output = defaultdict(list)
    for key, bbox, ts in walksolids():
        top = xyz - bbox[3:]
        below = bbox[:3] - xyz
        keep = np.flatnonzero(
            (top[:, :2].max(axis=1) <= 0.005)
            & (below[:, :2].max(axis=1) <= 0.005)
            & (top[:, 2] < 0.5)
            & (below[:, 2] < 0.5)
        )
        if not len(keep):
            continue
        lo, hi = ts.min(1), ts.max(1)
        for j in keep:
            x, z, h = xyz[j]
            mask = (
                (lo[:, 0] <= x)
                & (hi[:, 0] >= x)
                & (lo[:, 1] <= z)
                & (hi[:, 1] >= z)
                & (lo[:, 2] < h + 0.48)
                & (hi[:, 2] > h - 0.48)
            )
            for a, b, c in ts[mask].astype(float):
                ab = b - a
                ac = c - a
                nrm = np.cross(ab, ac)
                if abs(nrm[2]) <= 0.55 * np.linalg.norm(nrm):
                    continue
                u = ((x - a[0]) * ac[1] - (z - a[1]) * ac[0]) / nrm[2]
                v = ((z - a[1]) * ab[0] - (x - a[0]) * ab[1]) / nrm[2]
                if min(u, v, 1 - u - v) < -1e-7:
                    continue
                altitude = a[2] + ab[2] * u + ac[2] * v
                if h - 0.48 <= altitude <= h + 0.48:
                    output[j].append((altitude, key))
    return {i: max(vals) for i, vals in output.items()}


def physical(table):
    poses = np.array([[r[5], r[6], r[7] - r[8]] for r in table])
    return decks(poses)


def export(file, header, rows):
    with (dest / file).open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header.split())
        for row in rows:
            w.writerow(
                [round(v, 5) if isinstance(v, (float, np.floating)) else v for v in row]
            )


def verify_clearance():
    # Re-read the shipped Godot arrays after baking, not the Python candidate.
    pieces = [key for key, _, _ in batches()]
    assert len(set(pieces)) == len(pieces) == 75
    contacts = survey()
    boards = doors()
    print("75 close bough surfaces,", len(WALK), "paths,", len(H), "entrances")
    print("Clipped triangles", len(contacts), "board intersections", len(boards))
    if contacts or boards:
        print(contacts[:3], boards[:3])
        raise SystemExit(1)


def main():
    # The .res files must be byte-identical to the supplied near model.
    ref = sp.check_output(
        [
            "git",
            "-c",
            "gc.auto=0",
            "ls-tree",
            "-r",
            "6914b995:docs/design/world/codex/精灵森林/古树/近看/elder_near/meshes",
        ]
    ).decode()
    checks = {r.split("\t")[1]: r.split()[2] for r in ref.splitlines()}
    paths = [(ne / "meshes" / (name + ".res")) for name, _v, _tri in batches()]
    hashes = (
        sp.check_output(["git", "-c", "gc.auto=0", "hash-object", *map(str, paths)])
        .decode()
        .splitlines()
    )
    assert len(hashes) == len(paths) == 75 and all(
        checks[path.name] == sha for path, sha in zip(paths, hashes)
    )
    vertices = original()
    export(
        "vertices.csv",
        "piece vertex route name s east north elevation xy_distance above_path width",
        vertices,
    )
    table = survey()
    export(
        "panels.csv",
        "house entry piece triangle east north elevation local_x local_z above_door_sill",
        doors(),
    )
    export(
        "doors.csv",
        "house entry east north elevation outward_e outward_n front_e front_n front_elevation",
        (
            [h["编号"], e[0], *c, *(-M[:2, 1]), *h["门前的点"]]
            for h, e, c, M in openings()
        ),
    )
    # Reconstruct the collision-bearing prefix of each original page. Measure
    # floor height beneath each central intersection independently.
    axis = [r for r in table if r[1] == "axis"]
    ground = physical(axis)
    assert len(ground) == len(axis)
    contacts = []
    for i, r in enumerate(axis):
        sid, _, piece, face, s, x, z, y, _, _, lo, hi = r
        level, deck = ground[i]
        contacts.append([sid, s, piece, face, x, z, y, lo, hi, deck, level, y - level])
    export(
        "contacts.csv",
        "route s piece triangle east north elevation min_above_design max_above_design deck floor centre_above_floor",
        sorted(contacts),
    )
    records = []
    for idx in sorted({r[0] for r in table} | {-h["编号"] for h in H}):
        name = WALK[idx]["名"] if idx >= 0 else str(-idx) + "门前到门轴"
        hits = Counter(r[1] for r in table if r[0] == idx)
        candidates = [r for r in contacts if r[0] == idx]
        examples = (
            min(candidates, key=lambda row: abs(row[-1] - 1.51)) if candidates else []
        )
        records.append(
            [
                idx,
                name,
                *[
                    hits[label]
                    for label in ("field", "body", "head", "view", "eye", "axis")
                ],
                *examples[1:7],
                *examples[-3:],
            ]
            if examples
            else [
                idx,
                name,
                *[
                    hits[label]
                    for label in ("field", "body", "head", "view", "eye", "axis")
                ],
            ]
            + [""] * 9
        )
    export(
        "routes.csv",
        "route name field body head h151 h170 centre s piece triangle east north elevation deck floor centre_above_floor",
        records,
    )
    print(len(vertices), len(contacts), Counter(row[1] for row in table))
    for k in ("field", "axis", "body", "head", "view", "eye"):
        print(
            k,
            len({row[0] for row in table if row[1] == k and row[0] >= 0}),
            len({row[0] for row in table if row[1] == k and row[0] < 0}),
        )


if __name__ == "__main__":
    verify_clearance() if strict else main()
