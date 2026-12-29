extends SceneTree

func _initialize():
	call_deferred("run")

func run():
	var world = Node3D.new()
	root.add_child(world)
	var cr = preload("res://terrain/crossings/main.gd").new()
	cr.name = "crossings"
	world.add_child(cr)
	var props = preload("res://terrain/cover/props.gd").new()
	if OS.get_cmdline_user_args().size()>0:
		props.source_path = OS.get_cmdline_user_args()[0]
	world.add_child(props)
	var total := 0
	for page in props.pages.values():
		var node = props._instantiate_page(page)
		for batch in node.get_children():
			assert(batch.multimesh.mesh.get_surface_count()>0)
			total += batch.multimesh.instance_count
		node.free()
	var data = JSON.parse_string(FileAccess.get_file_as_string(props.source_path+".json"))
	print("A8 verified ",total," instances, ",props.pages.size()," pages")
	world.free()
	quit(0 if total > 0 and total+data.skipped.size()==data.requested else 1)
