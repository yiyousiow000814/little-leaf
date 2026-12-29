extends SceneTree
## Compare #740 hanging-home thresholds against the real game atlas.
## This intentionally never adds the preview geometry to the world.

func _initialize():
	call_deferred("run")

func run():
	var folder := OS.get_environment("CAFE_OUT")
	DirAccess.make_dir_recursive_absolute(folder)
	var world = load("res://terrain/world.tscn").instantiate()
	world.manual = true
	root.add_child(world)
	world.set_process(false)
	var places = world.get_node("places")
	var houses := []
	for cell in places.cells:
		if cell[1] == 0:
			houses.append(cell[0])
	var rows = JSON.parse_string(FileAccess.get_file_as_string("res://terrain/places/arbor/support.json"))
	var out = FileAccess.open(folder.path_join("atlas.csv"), FileAccess.WRITE)
	out.store_line("house,map_x,map_y,floor_m,nearest_house_box_m")
	var matched := 0
	for key in rows:
		var p = rows[key].origin
		var eye := Vector3(p[0],p[2],p[1])
		var distance := INF
		for box in houses:
			distance = minf(distance,eye.distance_to(eye.clamp(box.position,box.end)))
		if distance < .1:
			matched += 1
		out.store_line("%s,%.2f,%.2f,%.2f,%.3f" % [key, p[0],p[1],p[2],distance])
	out.close()
	print("Atlas all house cells ",houses.size()," hanging thresholds within 10 cm ",matched,"/",rows.size())
	if DisplayServer.get_name()!="headless":
		for key in ["1093","1122"]:
			var p = rows[key].origin
			var target := Vector3(p[0],p[2],p[1])
			world.cam.look_at_from_position(target+Vector3(28,14,-42),target,Vector3.UP)
			world.update_lod(true)
			for i in 140:
				world.atmosphere(4.)
				world.update_lod()
				await process_frame
			await RenderingServer.frame_post_draw
			var image := root.get_texture().get_image()
			if image.save_png(folder.path_join(key+"-world.png")) != OK:
				quit(1)
				return
	world.queue_free()
	for i in 3: await process_frame
	quit()
