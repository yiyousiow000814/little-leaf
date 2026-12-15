"""Render the single arc after handoff. The first seven frames are shared by all four views."""

from pathlib import Path as P
import bpy, json, os, hashlib
from mathutils import Vector as V
h = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
root = P(os.environ['STOCK']) / 'objects'
doc = json.loads((root / 'rim.json').read_bytes())
subject = root / 'Covered-Rim.blend'
assert h(subject) == doc['subject']
src = P(os.environ['STOCK']) / 'objects' / 'Little-Leaf-Simmer.blend'
assert h(src) == doc['source']
out = root / 'mist'
out.mkdir(exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(subject), load_ui=False, use_scripts=False)
s = bpy.context.scene
o = next((z for z in s.objects if z.type == 'MESH'))
mat = o.data.materials[0]
s.render.use_persistent_data = True
seq = [i for i in range(9, 16)]
for ff in seq:
    s.frame_set(ff)
    bpy.context.view_layer.update()
    entry = doc['legs'][str(ff)]
    t, k = (entry['turn'], entry['tick'])
    assert (o.matrix_world.translation - V(entry['anchorXYZ'])).length < 1e-05
    assert abs(mat.node_tree.nodes['Heat and movement gate'].outputs[0].default_value - entry['gate']) < 1e-05
    assert [z.name for z in o.data.shape_keys.key_blocks if z.value > 0.1] == [f'Release {k:+d} of 15']
    name = out / f'T{t}-{k + 8:02d}.png'
    s.render.filepath = str(name)
    bpy.ops.render.render(write_still=True)
