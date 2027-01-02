"""Build B28 exact selected support/fitting faces from pinned near GLB ordinals.
The manifest locks every source blob, per-model geometry hash and bank hash.
No material, transform, or non-selected triangles are changed.
"""
import hashlib
import json
import struct
from pathlib import Path
from boat_ferry_rail_faces import read_glb, accessor

MANIFEST = Path(__file__).with_name("boat_collision_source.json")

def build(source, output):
    spec = json.loads(MANIFEST.read_text())
    result = bytearray(b"B28C" + struct.pack("<2I", 1, len(spec["rows"])))
    for r in spec["rows"]:
        data = source(r["name"] + ".glb")
        assert hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest() == r["source_blob"]
        j, bin_ = read_glb(data)
        near = next(n for n in j["nodes"] if n.get("name") == "近")
        hull = next(j["nodes"][i] for i in near["children"] if j["nodes"][i].get("name") == "船身")
        assert hull.get("translation") == [0, 0, 0] and not any(k in hull for k in ("rotation", "scale", "matrix"))
        primitives = j["meshes"][hull["mesh"]]["primitives"]
        cache = {}
        block = bytearray()
        for p, f in r["source_faces"]:
            if p not in cache:
                pr = primitives[p]
                assert pr.get("mode", 4) == 4
                cache[p] = (accessor(j, bin_, pr["attributes"]["POSITION"]), accessor(j, bin_, pr["indices"]))
            v, ix = cache[p]
            assert 3*f+2 < len(ix)
            for a in ix[3*f:3*f+3]:
                block += struct.pack("<3f", *v[a[0]])
        assert len(block) == r["count"]*36
        assert hashlib.sha256(block).hexdigest() == r["sha256"]
        result += struct.pack("<2I", r["id"], r["count"]) + block
    assert hashlib.sha256(result).hexdigest() == spec["sha256"]
    output.write_bytes(result)
