extends SceneTree
## Headless integration check. Visit a real building in each place, then unload.
func _initialize():
	call_deferred("capture" if OS.get_cmdline_user_args().has("--capture") else "run")

func run():
	var layer = preload("res://terrain/places/main.gd").new()
	root.add_child(layer)
	var checked := 0
	for slug in layer.districts:
		var area = layer.districts[slug]
		var at = area[1]
		var cell = layer.cells[at]
		assert(cell[1] == 0)
		var eye = cell[0].get_center() + Vector3.UP * 15.
		var start = Time.get_ticks_msec()
		var done := false
		for tick in 900:
			if tick % 10 == 0:
				layer.focus(eye)
				if layer.active.has(at) and layer.active.size() == layer.wanted.size():
					done = true
					break
			await process_frame
		if not done or not layer.active[at].get_child_count():
			push_error("Incomplete stream " + slug)
			quit(1)
			return
		checked += 1
		print(slug, "  ", layer.active.size(), " cells in ", Time.get_ticks_msec()-start, " ms")
	layer.focus(Vector3.ZERO)
	await process_frame
	assert(checked == 57 and layer.active.is_empty() and layer.wanted.is_empty())
	print("Visited ", checked, " districts, empty-sea unload OK")
	quit()

# Reuse the world scene and its lighting, without spawning a district camera.
func capture():
	var folder = OS.get_environment("PLACE_OUT")
	if not DirAccess.dir_exists_absolute(folder):
		push_error("Set PLACE_OUT to the screenshot directory")
		quit(1)
		return
	var world = load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.set_process(false)
	var layer = world.get_node("places")
	var shots = [
		["crane", Vector3(25592.,76.,11868.), Vector3(25580.,35.,11798.)],
		["snow", Vector3(11550.,360.,3010.), Vector3(11494.,325.,2982.)],
		["star", Vector3(25712.,96.,10985.), Vector3(25607.,15.,10915.)],
		["wheat", Vector3(7391.,97.,8388.), Vector3(7444.,77.,8407.)]
	]
	for shot in shots:
		world.cam.look_at_from_position(shot[1], shot[2])
		world.cam.near = .6
		world.cam.fov = 54.
		world.update_lod(true)
		world.atmosphere(5.)
		for i in 400:
			await process_frame
			if i % 12 == 11:
				layer.focus(shot[1])
				if layer.active.size() == layer.wanted.size():
					break
		if layer.active.size() != layer.wanted.size():
			quit(1)
			return
		await RenderingServer.frame_post_draw
		var path = folder.path_join(shot[0]+".jpg")
		if root.get_texture().get_image().save_jpg(path, .94) != OK:
			quit(1)
			return
		print("Saved ", shot[0], "  ", layer.active.size(), " cells")
	quit()
