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

models = sorted(c.name for c in scene.collection.children if c.name[:2].isdigit())
for key in models:
    collection = bpy.data.collections[key]
    scene.collection.children.unlink(collection)
    collection.hide_render = False
    collection.hide_viewport = False
car = bpy.data.objects.new("Heading", None)
car.instance_type = "COLLECTION"
scene.collection.objects.link(car)
paint = bpy.data.materials["Paint"].node_tree.nodes["Principled BSDF"]
paints = [(0, "Honey", "e3b076"), (0, "Mist", "80aaba")]
paints += [(i, model.split(" | ")[1], None) for i, model in enumerate(models) if i]
only = set(sys.argv[sys.argv.index("--")+1:]) - {"--proof", "--turns"} if "--" in sys.argv else set()
for model, name, color in paints:
    if only and name not in only:
        continue
    car.instance_collection = bpy.data.collections[models[model]]
    if color:
        paint.inputs["Base Color"].default_value = tuple(
            (int(color[i:i+2], 16) / 255)**2.2 for i in (0, 2, 4)
        ) + (1,)
    # Complete orbit, plus the four full-resolution street and bay views.
    for index in range(184):
        road = index >= 180
        if ("--proof" in sys.argv and not road) or ("--turns" in sys.argv and road):
            continue
        angle = (45, 135, 225, 315)[index - 180] if road else index * 2
        car.rotation_euler.z = radians(45 - angle)
        scene.cycles.samples = 24 if road else 12
        scene.render.resolution_percentage = 100 if road else 50
        scene.render.filepath = str(root / f"{name}{index}.png")
        bpy.ops.render.render(write_still=True)
