"""Fit pavement to reported doorstep conflicts. Defaults to the frozen walktwo survey."""

import functools
import json
import struct
from collections import defaultdict
from pathlib import Path

import numpy as np
import places as core
import shapely as sh


def streams(slug):
    p = core.ROOT / "town" / slug / "earth.json"
    if not p.is_file():
        p = core.ROOT / "wheat" / ("" if slug == "wheat" else slug) / "village.json"
    for layer, path, names, head in core.sources(p, core.read_json(p)):
        if layer not in ("streets", "earth", "village"):
            continue
        with path.open("rb") as f:
            for _ in range(head):
                core.read(f, False)
            for key, ref in names:
                offset = f.tell()
                useful = (
                    layer == "streets"
                    or key in core.ROAD
                    or key.startswith(("Lane_", "Walk_", "Drive"))
                )
                v = core.read(f, useful)
                for _ in range(2 if head else 3):
                    core.read(f, False)
                if useful and key in PAVEMENT:
                    yield (
                        path.relative_to(core.ROOT).as_posix(),
                        offset,
                        key,
                        v.reshape(-1, 3, 3),
                    )


def incidents(folder):
    if not folder:
        by_slug = defaultdict(list)
        for slug, hid, x, y, z, dx, dz in json.loads(
            Path(__file__).with_name("street_sills.json").read_bytes()
        ):
            by_slug[slug].append([slug, hid, "street", x, y, z, dx, dz])
        yield from sorted(by_slug.items())
        return
    for file in sorted(Path(folder).glob("*.rows")):
        rows = [
            json.loads(s) for s in file.read_text("utf8").splitlines() if "street" in s
        ]
        if rows:
            yield file.stem, rows


TARGET = core.ROOT / "terrain/places/street_fix.bin"
PAVEMENT = {
    "Asphalt",
    "Paving",
    "Cobbles",
    "Sidewalk",
    "Path",
    "Kerb",
    "Marking",
    "OldPavers",
    "Gutter",
    "Drain",
    "Tactile",
    "Curb",
    "SandRoad",
    "Walk",
    "Foot",
    "Border",
}


LOCKED = {
    "Asphalt",
    "SandRoad",
    "OldPavers",
    "Marking",
    "Cobbles",
    "Drain",
    "Gutter",
    "Tactile",
}


def locked_surfaces(parts):
    # Restrict by the actual edges of road triangles, not the distance to
    # the nearest corner. Hold markings and drainage at their old heights.
    keep = [v for _, _, k, v in parts if k in LOCKED]
    return sh.STRtree(sh.polygons(np.concatenate(keep)[:, :, [0, 2]])) if keep else None


def modify(v, doors, locks=None):
    """Grade continuously across material boundaries and tile edges.
    Preserve a fraction of kerb thickness and drainage camber. No face
    deletion or substitution of invisible collision geometry."""
    x, y, z = v.reshape(-1, 3).T
    h = y.copy()
    for r in doors:
        cx, level, cz, dx, dz = r[3:8]
        ix = np.flatnonzero(
            (abs(x - cx) < 4.5)
            & (abs(z - cz) < 4.5)
            & (y > level + 0.018)
            & (y < level + 3.8)
        )
        if not ix.size:
            continue
        X, Z = x[ix] - cx, z[ix] - cz
        side = abs(X * dx + Z * dz)
        depth = X * dz - Z * dx
        dist = np.hypot(
            np.maximum(0, side - 1.25), np.maximum(0, abs(depth + 0.7) - 1.35)
        )
        q = np.clip(1 - dist / 1.4, 0, 1)
        y0 = y[ix]
        cap = level + 0.018 + (y0 - level - 0.018) * 0.083
        h[ix] = np.minimum(h[ix], y0 + (cap - y0) * (q * q * (3 - 2 * q)))
    moved = np.flatnonzero(h != y)
    if not moved.size:
        return
    if locks is not None:
        points = sh.points(x[moved], z[moved])
        (order, _), distances = locks.query_nearest(
            points, all_matches=False, return_distance=True
        )
        moved = moved[order]
        q = np.clip((distances - 0.15) / 1.8, 0, 1)
        h[moved] = y[moved] + (h[moved] - y[moved]) * (q * q * (3 - 2 * q))
        moved = np.flatnonzero(h != y)
        if not moved.size:
            return
    ids = np.unique(moved // 3)
    data = v[ids].copy()
    data[:, :, 1] = h.reshape(-1, 3)[ids]
    assert np.isfinite(data).all()
    return ids.astype("<i4"), data


def make(folder):
    changes = defaultdict(dict)
    chunks = []
    cursor = 0
    # Survey fields per slug_id: maximum drop in metres, worst resulting
    # pitch on previously walkable faces (<18 deg), maximum angle change.
    # These decisions are also consumed by the terrain generator.
    risk = json.loads(Path(__file__).with_name("street_risk.json").read_bytes())
    for slug, rows in incidents(folder):
        rows = [
            r
            for r in rows
            if (score := risk.get(f"{slug}_{r[1]}"))
            and 0 < score[0] <= 0.6
            and score[1] <= 24
        ]
        if not rows:
            continue
        n = 0
        parts = list(streams(slug))
        locks = locked_surfaces(parts)
        for path, offset, material, v in parts:
            if material in LOCKED:
                continue
            low = v.min(axis=(0, 1))
            high = v.max(axis=(0, 1))
            doors = [
                r
                for r in rows
                if low[0] - 4.5 < r[3] < high[0] + 4.5
                and low[2] - 4.5 < r[5] < high[2] + 4.5
            ]
            if not doors:
                continue
            result = modify(v, doors, locks)
            if result is None:
                continue
            ids, data = result
            blob = ids.tobytes() + data.tobytes()
            changes[path][offset] = [cursor, len(ids), v.nbytes]
            chunks.append(blob)
            n += len(ids)
            cursor += len(blob)
        print(slug, len(rows), n, flush=True)
    header = json.dumps(changes, separators=(",", ":")).encode()
    tmp = TARGET.with_suffix(".tmp")
    tmp.write_bytes(struct.pack("<I", len(header)) + header + b"".join(chunks))
    tmp.replace(TARGET)
    load.cache_clear()


@functools.lru_cache(maxsize=1)
def load():
    if not TARGET.exists():
        return {}, b""
    blob = TARGET.read_bytes()
    end = 4 + struct.unpack_from("<I", blob)[0]
    index = json.loads(blob[4:end])
    bank = blob[end:]
    for filename in ("tactile_fix.bin", "crane_fix.bin"):
        warning = TARGET.with_name(filename)
        if warning.is_file():
            b = warning.read_bytes()
            head = 4 + struct.unpack_from("<I", b)[0]
            for name, records in json.loads(b[4:head]).items():
                group = index.setdefault(name, {})
                for pos, (i, n, size) in records.items():
                    assert pos not in group
                    group[pos] = [len(bank) + i, n, size]
            bank += b[head:]
    return index, bank


def base_patch(file, pos, v):
    index, bank = load()
    hit = index.get(file, {}).get(str(pos))
    if not hit:
        return v
    start, n, size = hit
    if size != len(v):
        raise ValueError((file, pos, size, len(v)))
    out = np.frombuffer(v, "<f4").reshape(-1, 9).copy()
    out[np.frombuffer(bank, "<i4", n, start)] = np.frombuffer(
        bank, "<f4", 9 * n, start + 4 * n
    ).reshape(-1, 9)
    return out.tobytes()


@functools.lru_cache(maxsize=1)
def reveals():
    path = TARGET.with_name("reveals.bin")
    if not path.is_file():
        return {}, b""
    blob = path.read_bytes()
    n = 4 + struct.unpack_from("<I", blob)[0]
    return json.loads(blob[4:n]), blob[n:]


def patch(file, pos, v):
    v = base_patch(file, pos, v)
    records, data = reveals()
    hit = records.get(file, {}).get(str(pos))
    if not hit:
        return v
    size, offset, count, kept = hit
    if len(v) != size * 36:
        raise ValueError((file, pos, len(v), size))
    return (
        b"".join(v[i * 36 : j * 36] for i, j in kept)
        + data[offset : offset + count * 36]
    )


if __name__ == "__main__":
    import sys

    make(sys.argv[1] if len(sys.argv) > 1 else None)
