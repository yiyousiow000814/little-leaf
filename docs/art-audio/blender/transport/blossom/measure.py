import bpy, json
from pathlib import Path
bounds = {}
for group in ['01 | Blossom','02 | Heather','03 | Brioche', '04 | Cherry', '05 | Harvest', '06 | Mochi', '07 | Juniper', '08 | Buttercab', '09 | Tide']:
    collection = bpy.data.collections[group]
    collection.hide_viewport = False
    bpy.context.view_layer.update()
    depsgraph = bpy.context.evaluated_depsgraph_get()
    vertices = []
    for obj in collection.objects:
        if obj.name.startswith(('Shadow','Contact')):
            continue
        mesh = obj.evaluated_get(depsgraph)
        vertices.extend(mesh.matrix_world @ v.co for v in mesh.data.vertices)
    bounds[group] = [round(max(abs(v[i]) for v in vertices),6) for i in range(3)]
Path(__file__).with_name("bounds.json").write_text(json.dumps(bounds,indent=2))
