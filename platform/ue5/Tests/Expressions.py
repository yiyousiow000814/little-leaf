"""Check all UE face and brush morphs against the original GLBs, in vertex order."""
from pathlib import Path
import struct
import sys
import numpy as np

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "Tools"))
from Cast import read

roles = dict(cook="rabbit", cashier="rabbit", guest="rabbit", wash="bear", waiter="fox")
reference = root/"Saved/FxReference/game/assets/furniture/kitchen/crew"
if reference.is_dir():
    for species in set(roles.values()):
        assert (root/"Art/Original"/(species+".glb")).read_bytes() == (reference/(species+".glb.bin")).read_bytes(), species
    print("PASS Godot rabbit, bear and fox source files byte for byte")
expected = {actor+"Face" for actor in roles} | {"waiterTail"}
with (root/"Content/Leaf/Expressions.bin").open("rb") as data:
    assert struct.unpack("<4sI", data.read(8)) == (b"MOR1", len(expected))
    for _ in range(len(expected)):
        name, n, count = struct.unpack("<24sII", data.read(32))
        tag = name.rstrip(b"\0").decode()
        expected.remove(tag)
        tail = tag.endswith("Tail")
        source, acc, _ = read(root/"Art/Original"/(roles[tag[:-4]] + ".glb"))
        name = "Brush" if tail else "Expression"
        mesh, = [m for m in source["meshes"] if m["name"] == name]
        part, = mesh["primitives"]
        vertices = np.unique(acc(part["indices"]))
        assert n == len(vertices)
        assert count == len(part["targets"]) == (21 if tail else 3)
        if not tail:
            assert mesh["extras"]["targetNames"] == ["Blink", "EarLeft", "EarRight"]
        for target in part["targets"]:
            converted = np.frombuffer(data.read(n*24), "<f4").reshape(n,6)
            assert np.isfinite(converted).all()
            for channel, offset, scale in (("POSITION",0,91*1.15**2/(39*2**.5)),("NORMAL",3,1)):
                actual = converted[:,offset:offset+3][:,[1,2,0]] * [-1,1,1] / scale
                original = acc(target[channel])[vertices] if channel in target else np.zeros_like(actual)
                np.testing.assert_allclose(actual,original,rtol=2e-6,atol=1e-8)
    assert not expected and not data.read(1)
print("PASS 5 original faces (blink, left/right ears) and 21 brush targets, positions and normals")
