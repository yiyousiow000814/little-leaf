"""Render from Willow.blend or Coaches.blend into its own directory. See README for padding."""
import sys
from math import sqrt

import bpy


def render(key):
    scene = bpy.context.scene
    if key in coaches:
        for name, part in coaches.items():
            group = bpy.data.collections[part]
            group.hide_render = group.hide_viewport = name != key
        scene.render.filepath = f"//{key}.png"
        bpy.ops.render.render(write_still=True)
        return
    for part, enabled in zip(("01 | Willow shuttle", "02 | Station - seating", "03 | Station - canopy & flag"),
                             (False, key in ("C-back", "C-whole"), key in ("C-front", "C-whole"))):
        group = bpy.data.collections[part]
        group.hide_render = group.hide_viewport = not enabled
    width, height, pivot_y, density = (992, 656, 386, 3)
    scene.render.resolution_x = width * density
    scene.render.resolution_y = height * density
    camera = scene.camera.data
    camera.ortho_scale = width / (39 * sqrt(2))
    camera.shift_y = (pivot_y - height / 2) / width
    scene.render.filepath = f"//{key}.png"
    bpy.ops.render.render(write_still=True)


prefs = bpy.context.preferences.addons["cycles"].preferences
if "OPTIX" in [item[0] for item in prefs.get_device_types(bpy.context)]:
    prefs.compute_device_type = "OPTIX"
    prefs.get_devices()
    for device in prefs.devices:
        device.use = device.type == "OPTIX"
    if any(device.use for device in prefs.devices):
        bpy.context.scene.cycles.device = "GPU"

coaches = {"Coach": "01 | Willow", "Woodland": "02 | Woodland", "Marmalade": "03 | Marmalade", "Lagoon": "04 | Lagoon"}
names = tuple(coaches) if "01 | Willow" in bpy.data.collections else ("C-whole", "C-back", "C-front")
for name in sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else names:
    if name not in names:
        raise ValueError(name)
    render(name)
