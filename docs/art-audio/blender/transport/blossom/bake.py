"""Run in Blender 4.5 with Blossom.blend open. Output adjacent to the blend."""
from pathlib import Path
from math import radians
import sys
import bpy

root = Path(bpy.path.abspath("//")) / "frames"
root.mkdir(exist_ok=True)
scene = bpy.context.scene
scene.render.use_persistent_data = True
prefs = bpy.context.preferences.addons["cycles"].preferences
try:
    prefs.compute_device_type = "OPTIX"
    prefs.get_devices()
    for device in prefs.devices:
        device.use = device.type == "OPTIX"
    if any(d.use for d in prefs.devices):
        scene.cycles.device = "GPU"
except TypeError:
    pass

models = ["01 | Blossom", "02 | Heather", "03 | Brioche", '04 | Cherry', '05 | Harvest', '06 | Mochi', '07 | Juniper', '08 | Buttercab', '09 | Tide']
for key in models:
    collection = bpy.data.collections[key]
    scene.collection.children.unlink(collection)
    collection.hide_render = False
    collection.hide_viewport = False
car = bpy.data.objects.new("Heading", None)
car.instance_type = "COLLECTION"
scene.collection.objects.link(car)
paint = bpy.data.materials["Paint"].node_tree.nodes["Principled BSDF"]
for model, name, color in [(0, "Honey", "e3b076"), (0, "Mist", "80aaba"),
                           (1, "Heather", "8faa8e"), (2, "Brioche", "d98c74"),
                           (3, "Cherry", None),
                           (4, "Harvest", None),
                           (5, "Mochi", None),
                           (6, "Juniper", None),
                           (7, "Buttercab", None),
                           (8, "Tide", None)]:
    if "--new" in sys.argv and model < 3:
        continue
    car.instance_collection = bpy.data.collections[models[model]]
    if color:
        paint.inputs["Base Color"].default_value = tuple(
            (int(color[i:i+2], 16) / 255)**2.2 for i in (0, 2, 4)
        ) + (1,)
    for index in [9, 27] + [i for i in range(37) if i not in (9, 27)]:
        if "--proof" in sys.argv and index not in (9, 27):
            continue
        car.rotation_euler.z = radians(45 - index * 5)
        road = index in (9, 27)
        scene.cycles.samples = 24 if road else 12
        scene.render.resolution_percentage = 100 if road else 50
        scene.render.filepath = str(root / f"{name}{index}.png")
        bpy.ops.render.render(write_still=True)
