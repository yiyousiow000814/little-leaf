"""Blender 4.5.9 • one orthographic render per heading, all 55 designs."""
import bpy, sys
from pathlib import Path
from math import radians,sqrt
from mathutils import Vector
root=Path(bpy.path.abspath("//"))/"frames"
root.mkdir(exist_ok=True)
scene=bpy.context.scene
cam=scene.camera
scene.render.use_persistent_data=True
prefs=bpy.context.preferences.addons["cycles"].preferences
try:
    prefs.compute_device_type="OPTIX"
    prefs.get_devices()
    for device in prefs.devices:device.use=device.type=="OPTIX"
    if any(d.use for d in prefs.devices):
        scene.cycles.device="GPU"
        scene.cycles.denoiser="OPTIX"
        scene.cycles.denoising_use_gpu=True
except TypeError:pass
models=sorted((c for c in scene.collection.children if c.name[:2].isdigit()),key=lambda c:c.name)
# Bake the parked seat. The Occupied key is for checking a seated animal.
for obj in bpy.data.objects:
    if obj.type=='MESH' and obj.data.shape_keys and "Occupied" in obj.data.shape_keys.key_blocks:
        obj.data.shape_keys.key_blocks["Occupied"].value=0
# Flatten modifier stacks only in memory for faster batch renders.
for model in models:model.hide_viewport=False
bpy.context.view_layer.update()
bpy.ops.object.select_all(action="DESELECT")
for model in models:
    for obj in model.objects:
        if not obj.name.startswith(("Shadow","Contact")):obj.select_set(True)
bpy.context.view_layer.objects.active=next(iter(bpy.context.selected_objects))
bpy.ops.object.convert(target="MESH")
bpy.ops.object.select_all(action="DESELECT")
for model in models:
    meshes=[o for o in model.objects if not o.name.startswith(("Shadow","Contact"))]
    with bpy.context.temp_override(active_object=meshes[0],selected_editable_objects=meshes):
        bpy.ops.object.join()


columns,rows=8,7
right=Vector((1,1,0)).normalized()
up=Vector((-1,1,0)).normalized()
cars=[]
for index,model in enumerate(models):
    scene.collection.children.unlink(model)
    model.hide_render=False
    model.hide_viewport=False
    car=bpy.data.objects.new(model.name,None)
    car.instance_type="COLLECTION"
    car.instance_collection=model
    scene.collection.objects.link(car)
    car.location=(right*((index%columns-(columns-1)/2)*184)+up*(((rows-1)/2-index//columns)*320))/(39*sqrt(2))
    cars.append(car)
(root/'order.txt').write_text('\n'.join(c.name.split(' | ')[1] for c in models))
cam.location*=4
cam.data.clip_end=200
cam.data.ortho_scale=184*columns/(39*sqrt(2))
cam.data.shift_y=30/(184*columns)
# Keep the same angular size of the softboxes across the whole plate.
for obj in bpy.data.objects:
    if obj.type=="LIGHT":
        obj.location*=60
        obj.data.size*=60
        obj.data.energy*=3600
scene.render.resolution_x=552*columns
scene.render.resolution_y=480*rows
scene.render.image_settings.compression=15
for index in [180,182,181,183,*range(180)]:
    if "--proof" in sys.argv and index<180:continue
    if "--resume" in sys.argv and (root/f'{index}.png').exists():continue
    road=index>=180
    angle=45+90*(index-180) if road else index*2
    for car in cars:car.rotation_euler.z=radians(45-angle)
    scene.cycles.samples=20 if road else 10
    scene.render.resolution_percentage=100 if road else 50
    scene.render.filepath=str(root/f"{index}.png")
    bpy.ops.render.render(write_still=True)
