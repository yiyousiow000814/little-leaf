extends SceneTree
func _initialize():
	start.call_deferred()
func start():
	for i in (3 if FileAccess.file_exists(OS.get_environment("DUO")+"/2粗模.glb") else 2):
		var state=GLTFState.new()
		var loader=GLTFDocument.new()
		var dir=OS.get_environment("DUO")+"/"+str(i)
		assert(loader.append_from_file(dir+"粗模.glb",state)==OK)
		var ref=loader.generate_scene(state)
		root.add_child(ref)
		var bounds=FileAccess.open(dir+"boxes.txt",FileAccess.WRITE)
		for node in ref.find_children("*","MeshInstance3D",true,false):
			var b=node.global_transform*node.get_aabb()
			bounds.store_line("%.3f %.3f %.3f %.3f %.3f %.3f"%[b.position.x,b.position.y,b.position.z,b.end.x,b.end.y,b.end.z])
		bounds.close()
		ref.free()
	quit()
