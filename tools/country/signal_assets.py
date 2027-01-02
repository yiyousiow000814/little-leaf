"""Build the approved close models and their signal-specific silhouette LODs.
Requires numpy, scipy and fast-simplification 0.2.0. Run at repository root.
"""

import argparse
import io
import json
import struct
import subprocess
import zlib
from pathlib import Path

import fast_simplification
import numpy as np
from scipy.spatial import cKDTree

BASE = "f8a58fa9:docs/design/world/codex/共用/红绿灯"
ASSETS = Path("game/terrain/signals")
# #740 B21 v2 approved source. Integrate the five verified supports; #740 explicitly confirmed the White Crane cap is embedded at the actual eave.
B21_BASE = "0fe5057ae3fbee35075bb8181c4c55dbbcbe3e85:docs/design/world/codex/共用/红绿灯"
B21_MATERIALS = {
    "白鹤城": "黑木",
    "白鹤城_行人": "黑木",
    "星川_横臂": "暗钢",
    "小叶镇": "绿铁",
    "小叶镇_行人": "绿铁",
}


def original(path):
    return subprocess.check_output(["git", "show", BASE + "/" + path])


def extract(raw):
    assert raw[:4] == b"glTF"
    size = struct.unpack_from("<I", raw, 12)[0]
    doc = json.loads(raw[20 : 20 + size])
    data = raw[28 + size :]
    assert len(doc["meshes"]) == 1 and doc["nodes"] == [{"name": "signal", "mesh": 0}]

    def stream(idx):
        a = doc["accessors"][idx]
        buf = doc["bufferViews"][a["bufferView"]]
        dtype = np.dtype({5126: "<f4", 5123: "<u2", 5125: "<u4"}[a["componentType"]])
        assert not buf.get("byteStride") and not a.get("byteOffset")
        return np.frombuffer(
            data,
            offset=buf["byteOffset"],
            count=buf["byteLength"] // dtype.itemsize,
            dtype=dtype,
        ).reshape(a["count"], -1)

    for pr in doc["meshes"][0]["primitives"]:
        nm = doc["materials"][pr["material"]]["name"]
        a = pr["attributes"]
        yield (
            nm,
            stream(a["POSITION"]),
            stream(a["NORMAL"]),
            stream(a["COLOR_0"]),
            stream(pr["indices"]).reshape(-1, 3),
        )


# Triangle allotments are per named material in GLB order. The active shapes
# and the silhouette of each support have separate budgets. In particular the
# double head has two complete sets of stars and no shorter horizontal arm.
BUDGETS = {
    "小叶镇": [620, 201, 204, 82, 472, 82, 82, 60, 60, 24],
    "小叶镇_行人": [820, 244, 142, 110, 425, 110, 34],
    "枫林城": [96, 263, 476, 345, 98, 110, 82, 82, 82, 78, 78, 24],
    "灯河港": [48, 667, 474, 68, 170, 170, 170, 60, 60, 24],
    "星川": [365, 490, 310, 155, 155, 155, 60, 60, 32],
    "星川_横臂": [580, 450, 275, 154, 154, 154, 42, 42, 24],
    "云端城市": [460, 115, 55, 180, 400, 120, 120, 120, 165, 50, 50, 24],
    "剧场街": [
        485,
        40,
        46,
        150,
        90,
        62,
        115,
        40,
        67,
        46,
        62,
        115,
        40,
        46,
        62,
        115,
        40,
        155,
        44,
        44,
        22,
    ],
    "白鹤城": [54, 680, 124, 30, 495, 2, 2, 2, 135, 150, 44, 44, 24],
    "沙漠绿洲": [135, 455, 358, 178, 54, 178, 54, 178, 54, 155, 50, 50, 24],
}


def thin(style, piece, count):
    name, v, n, c, t = piece
    if len(t) <= count:
        return piece
    # Join the duplicated seams before simplification so the glass and the
    # bolt-on pieces don't open holes at smooth/hard normal boundaries.
    maple_slats = style == "枫林城" and name == "木"
    if maple_slats:
        # Coalesce tiny roof joints and coincident inner faces in the distant
        # cedar slats. Retain a source vertex for each cluster, not a grid point.
        _, first, remap = np.unique(
            (v / 0.02).round(), axis=0, return_index=True, return_inverse=True
        )
        points = v[first]
    else:
        points, remap = np.unique(v.round(6), axis=0, return_inverse=True)
    inds = remap.reshape(-1)[t]
    if maple_slats:
        inds = inds[np.unique(np.sort(inds, axis=1), return_index=True, axis=0)[1]]
    a, b, d = points[inds].transpose(1, 0, 2)
    inds = inds[np.linalg.norm(np.cross(b - a, d - a), axis=1) > 1e-12]
    # Long, narrow shaft sections have little projected area in the simplifier's
    # local metric. Keep their complete rings, even when very distant.
    mask = (
        np.ptp(points[inds, 1], axis=1) > 0.45
        if name in ("白瓷", "旧黄铜", "面具木", "绿铁", "木", "青铁")
        else np.zeros(len(inds), bool)
    )
    # These rims connect adjacent pieces. Leaving them to the error metric
    # alone can detach the finial, or lose the thin star base plate.
    y = points[inds, 1]
    if maple_slats:
        mask |= y.max(1) > 3.96
    if style == "枫林城" and name == "旧铜":
        mask |= y.max(1) > 3.978
    if style == "星川_横臂" and name == "暗钢":
        mask |= (y.min(1) == 0.0) & (y.max(1) < 0.017)
    if style == "剧场街" and name == "面具木":
        mask |= (y.min(1) < 4.169) & (y.max(1) > 4.169)
    if style == "沙漠绿洲_行人" and name == "旧黄铜":
        mask |= (y.min(1) < 2.575) & (y.max(1) > 2.575)
    remaining = inds[~mask]
    used, reindexed = np.unique(remaining, return_inverse=True)
    points2, faces = fast_simplification.simplify(
        points[used].astype(float),
        reindexed.reshape(-1, 3).astype(np.int32),
        target_count=max(8, min(count - int(mask.sum()), len(remaining))),
    )
    keep, untouched = np.unique(inds[mask], return_inverse=True)
    faces = np.vstack((faces, untouched.reshape(-1, 3) + len(points2)))
    points = np.vstack((points2, points[keep]))
    if not len(faces):
        raise ValueError((name, count))
    points = np.clip(points, v.min(0), v.max(0))
    # Carry over the procedural UVs in COLOR, including the displacement
    # channels for eyelids, the sand height and the raised star centre.
    dist, idx = cKDTree(v).query(points, k=4)
    weights = 1 / np.maximum(dist, 1e-7) ** 2
    weights /= weights.sum(1, keepdims=True)
    colors = (weights[:, :, None] * c[idx]).sum(1)
    nearest = n[idx[:, 0]]
    return name, points, nearest, colors, faces


def reduce_model(style, model):
    if style.endswith("_行人") and style not in BUDGETS:
        budgets = [max(32, int(len(t) * 0.28)) for _, _, _, _, t in model]
    else:
        budgets = BUDGETS[style]
    result = [thin(style, part, n) for part, n in zip(model, budgets, strict=True)]
    assert sum(len(t) for _, _, _, _, t in result) <= 1992
    top = 0.0
    for lo, hi in sorted(
        (float(p.min()), float(p.max())) for _, v, _, _, t in result for p in v[t, 1]
    ):
        assert lo <= top + 0.0002, (style, lo, top)
        top = max(hi, top)
    return result


def embed(piece):
    name, v, n, col, t = piece
    if v[:, 1].min() > 0:
        return piece
    # Use this LOD's actual footprint, without changing any existing vertices.
    # The two rectangular pedestal styles also have a centre vertex in the cap.
    rim = v[v[:, 1] == 0.0]
    rim = rim[np.unique(rim.round(6), axis=0, return_index=True)[1]]
    pivot = (rim.max(0) + rim.min(0)) * 0.5
    rim = rim[np.linalg.norm(rim - pivot, axis=1) > 0.001]
    ring = rim[np.argsort(np.arctan2(rim[:, 2] - pivot[2], rim[:, 0] - pivot[0]))]
    sides = []
    normals = []
    tris = []
    for a, b in zip(ring, np.roll(ring, -1, axis=0), strict=True):
        i = len(v) + len(sides)
        normal = np.cross(b - a, [0.0, -1.0, 0.0])
        assert np.dot(normal, a - pivot) > 0
        normals.extend([normal / np.linalg.norm(normal)] * 4)
        sides.extend([a, b, b - [0.0, 0.05, 0.0], a - [0.0, 0.05, 0.0]])
        tris.extend([[i, i + 1, i + 2], [i, i + 2, i + 3]])
    assert np.allclose(col, col[0])
    return (
        name,
        np.vstack([v, sides]),
        np.vstack([n, normals]),
        np.vstack([col, np.tile(col[0], (len(sides), 1))]),
        np.vstack([t, tris]),
    )


def encode_model(model):
    meta = []
    vertices = io.BytesIO()
    for material, v, n, col, tri in model:
        assert len(v) == len(n) == len(col) and len(tri) > 0 and tri.max() < len(v)
        assert all(np.isfinite(a).all() for a in (v, n, col))
        for channel in (v, n, col):
            vertices.write(channel.astype("<f4").tobytes())
        # Godot reverses the winding of glTF triangles at import.
        vertices.write(tri[:, [0, 2, 1]].astype("<i4").tobytes())
        meta.append([material, len(v), len(tri)])
    return meta, zlib.compress(vertices.getvalue(), 6), vertices.tell()


def unpack_model(block, meta, size):
    data = zlib.decompress(block)
    assert len(data) == size
    offset = 0
    for tag, n, t in meta:
        v = np.frombuffer(data, "<f4", n * 3, offset).reshape(-1, 3)
        offset += n * 12
        normal = np.frombuffer(data, "<f4", n * 3, offset).reshape(-1, 3)
        offset += n * 12
        col = np.frombuffer(data, "<f4", n * 4, offset).reshape(-1, 4)
        offset += n * 16
        tri = np.frombuffer(data, "<i4", t * 3, offset).reshape(-1, 3)
        offset += t * 12
        yield tag, v, normal, col, tri[:, [0, 2, 1]]
    assert offset == len(data)


def same_piece(a, b):
    return a[0] == b[0] and all(np.array_equal(x.astype(y.dtype), y) for x, y in zip(a[1:], b[1:], strict=True))


def bounds(model):
    points = np.concatenate([v.astype("<f4") for _, v, _, _, _ in model])
    return points.min(0), points.max(0)


def update_b21():
    """Apply the five verified GLB repairs to an existing 17-style bank.

    Keep the twelve other styles’ existing compressed near/far payloads literally
    unchanged. Also preserve the unaffected named surfaces of each repaired
    distant model so the update cannot alter unrelated silhouettes or bulbs.
    """
    target = ASSETS / "models.bin"
    raw = target.read_bytes()
    header_size = struct.unpack_from("<I", raw)[0]
    old_index = json.loads(raw[4 : 4 + header_size])
    old_payload = raw[4 + header_size :]
    assert len(old_index) == 34, "Unexpected signal library inventory"
    replacement = {}
    for style, changed_material in B21_MATERIALS.items():
        glb = subprocess.check_output(["git", "show", B21_BASE + "/模型/" + style + ".glb"])
        source = list(extract(glb))
        for lod, parts in [("near", source), ("far", reduce_model(style, source))]:
            key = style + "/" + lod
            start, count, size, old_meta = old_index[key]
            old = list(unpack_model(old_payload[start : start + count], old_meta, size))
            fresh = [embed(m) for m in parts]
            assert [x[0] for x in fresh] == [x[0] for x in old], (style, lod, "material order")
            assert changed_material in [x[0] for x in fresh]
            if lod == "near":
                # A v2 support repair must not alter the source envelope, base,
                # material names, or any unrelated named surface.
                assert all(np.array_equal(a, b) for a, b in zip(bounds(fresh), bounds(old), strict=True)), (style, "near bounds")
                for new, previous in zip(fresh, old, strict=True):
                    assert new[0] == changed_material or same_piece(new, previous), (style, new[0], "unexpected source change")
                verified = fresh
            else:
                verified = [new if new[0] == changed_material else previous for new, previous in zip(fresh, old, strict=True)]
                assert sum(len(m[4]) for m in verified) <= 1996, (style, "far budget")
                top = -0.05
                for lo, hi in sorted((float(p.min()), float(p.max())) for _, v, _, _, t in verified for p in v[t, 1]):
                    assert lo <= top + 0.0002, (style, "far y gap", lo, top)
                    top = max(hi, top)
            meta, compressed, raw_size = encode_model(verified)
            replacement[key] = (meta, compressed, raw_size)
            print("B21", style, lod, sum(x[2] for x in meta), "triangles", changed_material)
    index = {}
    payload = io.BytesIO()
    for key, (start, count, size, meta) in old_index.items():
        if key in replacement:
            meta, compressed, size = replacement[key]
        else:
            compressed = old_payload[start : start + count]
        index[key] = [payload.tell(), len(compressed), size, meta]
        payload.write(compressed)
    header = json.dumps(index, separators=(",", ":"), ensure_ascii=False).encode()
    tmp = target.with_suffix(".tmp")
    tmp.write_bytes(struct.pack("<I", len(header)) + header + payload.getvalue())
    tmp.replace(target)


def bake():
    index = {}
    payload = io.BytesIO()
    paths = (
        subprocess.check_output(["git", "ls-tree", "-rz", "--name-only", BASE])
        .decode()
        .split("\0")
    )
    for path in paths:
        if path.startswith(("sh/", "tex/")):
            dest = ASSETS / path
            dest.parent.mkdir(exist_ok=True, parents=True)
            if not dest.exists() or dest.read_bytes() != original(path):
                dest.write_bytes(original(path))
        if not path.endswith(".glb"):
            continue
        src = list(extract(original(path)))
        style = Path(path).stem
        for key, model in [("near", src), ("far", reduce_model(style, src))]:
            model = [embed(m) for m in model]
            assert key == "near" or sum(len(x[4]) for x in model) <= 1996
            meta, compressed, raw_size = encode_model(model)
            index[style + "/" + key] = [
                payload.tell(),
                len(compressed),
                raw_size,
                meta,
            ]
            payload.write(compressed)
            total = sum(s[2] for s in meta)
            print(style, key, total)
    header = json.dumps(index, separators=(",", ":"), ensure_ascii=False).encode()
    target = ASSETS / "models.bin"
    tmp = target.with_suffix(".tmp")
    tmp.write_bytes(struct.pack("<I", len(header)) + header + payload.getvalue())
    tmp.replace(target)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--b21-only", action="store_true", help="update only the five verified B21 v2 models in the current bank")
    if not parser.parse_args().b21_only:
        bake()
    update_b21()
