"""Extract static Blender sets and movable objects from the local Little Leaf mesh export."""
import hashlib
import json
import io
from pathlib import Path
import struct
import sys
import zlib

import numpy as np

SOURCE_SHA256 = "91e2c9d3aba22bc880b6f2ec042df8ce85425e49eb92c407699d54238b1f33fe"
PARTS = set(b"grounds floor rear west meal book bell".split())


VERTEX = np.dtype([("p", "<f4", 3), ("n", "<f4", 3), ("rgb", "u1", 3)])


def colors(name, vertices, pos):
    """Bake the approved fixed light direction into sRGB vertex colors."""
    n = vertices["n"][:, [0, 2, 1]]
    rgb = vertices["rgb"] / 255.0
    light = .895 + .105 * np.maximum(n[:, 1], 0) + .04 * n[:, 2] - .035 * n[:, 0]
    if name == b"grounds":
        for original, target in (([185, 206, 148], [198, 214, 172]), ([128, 147, 142], [139, 158, 152])):
            mask = np.all(vertices["rgb"] == original, axis=1)
            rgb[mask] = np.array(target) / 255
            light[mask] = 1
        sidewalk = (pos[:, 0] < 0) & (pos[:, 0] > -180) & (pos[:, 1] < 0) & (rgb[:, 0] > .85)
        rgb[sidewalk] = np.array([226, 227, 203]) / 255
    elif name == b"floor":
        rgb[(rgb[:, 0] > .91) & (rgb[:, 1] > .76)] = np.array([238, 215, 178]) / 255
    elif name in (b"west", b"rear"):
        pale = rgb[:, 0] > .8
        light[pale] = .992 if name == b"rear" else .95
        rgb[np.all(vertices["rgb"] == [219, 226, 201], axis=1)] = np.array([224, 231, 207]) / 255
        light[~pale] = .97
    return np.column_stack((np.clip(rgb * light[:, None], 0, 1), np.ones(len(pos))))


def convert(source, destination, originals):
    data = source.read_bytes()
    if hashlib.sha256(data).hexdigest() != SOURCE_SHA256:
        raise ValueError("Unexpected mesh revision. Check units, pivots and palette before updating.")
    stream = io.BytesIO(data)
    magic, count = struct.unpack("<4sI", stream.read(8))
    if magic != b"LLM1":
        raise ValueError("Expected Little Leaf mesh export")
    remaining = PARTS.copy()
    output = io.BytesIO()
    pinned = json.loads(Path(__file__).with_name("sources.json").read_text())
    if json.loads(originals.with_suffix(".json").read_text()) != pinned:
        raise ValueError("Blender source revisions or frames differ from the audited set")
    # Check and ship rig animation with the exact mesh set that produced it.
    motion = originals.with_suffix(".motion.json").read_bytes()
    recipe = json.loads(motion)
    expected_contacts = dict(tables=5, chair=5, lamp=2, plant=2, bookcase=7,
                             record_player=5, retro_table=2, retro_chair=5)
    if {k: len(v) for k, v in recipe["contacts"].items()} != expected_contacts:
        raise ValueError("Missing or extra Blender floor contacts")
    for contacts in recipe["contacts"].values():
        for x, z, w, h, alpha in contacts:
            if not np.isfinite([x, z, w, h, alpha]).all() or min(w, h, alpha) <= 0 or alpha > 1:
                raise ValueError("Invalid floor contact size, position or opacity")
    if (len(recipe["label"]) != 36
            or not np.allclose(recipe["label"], -np.arange(36)*np.pi/18, atol=1e-6)
            or not np.allclose(recipe["spindle"], [-.059, 0, -.017])):
        raise ValueError("Wrong record label animation or pivot")
    meshes = np.load(originals)
    keys = sorted(k for k in meshes if not k.endswith('_idx'))
    expected = set("sink water glassLift waterSwitch tables chair plant lamp bookcase stove pot potCap plate lid tumbler crystal liquid surface silver record_label record_player retro_table retro_chair".split())
    if set(keys) != expected:
        raise ValueError(expected.symmetric_difference(keys))
    output.write(struct.pack("<I", len(PARTS)+len(keys)))
    for _ in range(count):
        label, n, m = struct.unpack("<24sII", stream.read(32))
        name = label.rstrip(b"\0")
        if name not in remaining:
            stream.seek(n * VERTEX.itemsize + m * 4, 1)
            continue
        remaining.remove(name)
        vertices = np.frombuffer(stream.read(n * VERTEX.itemsize), dtype=VERTEX)
        triangles = np.frombuffer(stream.read(m * 4), dtype='<u4').reshape(-1,3)
        if name == b"floor":
            # Drop only the old mock station slab and emblem. The live
            # floor geometry now comes from the original cook-tile painter.
            remove = np.isin(vertices["rgb"][:,0], [166,255])
            assert np.all((vertices["p"][remove,:2] >= [800,200]) & (vertices["p"][remove,:2] <= [900,300]))
            keep, indices = np.unique(triangles[~remove[triangles].any(1)],return_inverse=True)
            vertices, triangles = vertices[keep], indices.astype('<u4')
            n,m = len(vertices),triangles.size
        # 100 units per tile, Z-up to Y-up. Match the live Godot actor scale.
        pos = vertices["p"][:, [0, 2, 1]] * .5515432893
        if name == b"floor":
            pos[:, 1] = np.maximum(-.8, pos[:, 1])
        output.write(struct.pack("<I", len(name)) + name + struct.pack("<II", n, m))
        output.write(pos.astype("<f4").tobytes())
        output.write(colors(name, vertices, pos).astype("<f4").tobytes())
        output.write(triangles.tobytes())
    if remaining:
        raise ValueError(f"Missing mesh parts: {remaining}")
    for key in keys:
        name = key.encode()
        verts, idx = meshes[key], meshes[key+'_idx']
        if not np.isfinite(verts).all() or idx.size%3 or idx.min()<0 or idx.max()>=len(verts):
            raise ValueError(key)
        output.write(struct.pack('<I',len(name))+name+struct.pack('<II',len(verts),idx.size))
        output.write(verts[:,:3].astype('<f4').tobytes())
        output.write(verts[:,3:].astype('<f4').tobytes())
        output.write(idx.astype('<i4').tobytes())
    blob = output.getvalue()
    destination.with_name("motion.json").write_bytes(motion)
    destination.write_bytes(struct.pack("<I", len(blob)) + zlib.compress(blob, 9))


if __name__ == "__main__":
    convert(Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]))
