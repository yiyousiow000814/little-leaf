import bpy, json
from pathlib import Path
bounds = {}
groups = sorted(c.name for c in bpy.context.scene.collection.children if c.name[:2].isdigit())
for group in groups:
    bpy.data.collections[group].hide_viewport = False
bpy.context.view_layer.update()
depsgraph = bpy.context.evaluated_depsgraph_get()
for group in groups:
    collection = bpy.data.collections[group]
    vertices = []
    for obj in collection.objects:
        if obj.name.startswith(('Shadow','Contact')):
            continue
        mesh = obj.evaluated_get(depsgraph)
        vertices.extend(mesh.matrix_world @ v.co for v in mesh.data.vertices)
    bounds[group] = [round(max(abs(v[i]) for v in vertices),6) for i in range(3)]
Path(__file__).with_name("bounds.json").write_text(json.dumps(bounds,indent=2))
