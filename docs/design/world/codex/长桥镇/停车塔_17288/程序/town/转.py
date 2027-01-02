import bpy,sys
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=sys.argv[1])
for i in bpy.data.images:i.pack() if not i.packed_file else 0
for o in bpy.data.objects:print(o.type,o.name,tuple(round(v,2) for v in o.dimensions))
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[2])
