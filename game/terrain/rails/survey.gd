extends SceneTree

# Headless validates every page and unload. With a render backend use
# RAIL_VIEWS and RAIL_OUT to revisit selected cameras in the shared world.
func _initialize():
	run.call_deferred()

func vec(p):
	return Vector3(p[0], p[1], p[2])

func run():
	var path := OS.get_environment("RAIL_VIEWS")
	var out := OS.get_environment("RAIL_OUT")
	if DisplayServer.get_name() == "headless" or path.is_empty() or out.is_empty():
		var rails = load("res://terrain/rails/main.gd").new()
		root.add_child(rails)
		for i in rails.pages.size():
			var body = rails.read_page(i)
			assert(body.get_child_count() >= 1)
			assert(body.get_child(0).mesh.get_surface_count() == 1)
			body.free()
		rails.focus(Vector3(25760,23.91,10350))
		assert(rails.active.size() > 0)
		rails.focus(Vector3(-4000,0,-4000))
		assert(rails.active.is_empty())
		print("Validated ",rails.pages.size()," rail pages and unloaded all.")
		rails.queue_free()
		await process_frame
		quit()
		return
	var views = JSON.parse_string(FileAccess.get_file_as_string(path))
	DirAccess.make_dir_recursive_absolute(out)
	var world = load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.set_process(false)
	var layer = world.get_node("places")
	var ids = OS.get_environment("RAIL_IDS")
	if ids.is_empty():
		ids = "3,40,101,207,328,331,334,337,340"
	for id in ids.split(",",false):
		var shot = views[int(id)]
		var eye = vec(shot[1])
		world.cam.look_at_from_position(eye,vec(shot[2]))
		world.cam.near = .5
		world.cam.fov = 54.
		world.update_lod(true)
		world.atmosphere(5.)
		for i in 360:
			await process_frame
			if i % 12 == 11:
				layer.focus(eye)
				if layer.active.size() == layer.wanted.size():
					break
		await RenderingServer.frame_post_draw
		print("Rail shot ",id," ",shot[0]," ",layer.active.size(),"/",layer.wanted.size())
		root.get_texture().get_image().save_jpg(out.path_join("rail"+id+".jpg"), .94)
	world.queue_free()
	await process_frame
	await process_frame
	quit()
