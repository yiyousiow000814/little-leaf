extends SceneTree
func _initialize():call_deferred("run")
func run():
	var dir=OS.get_environment("CAFE_OUT")
	var views=JSON.parse_string(FileAccess.get_file_as_string(dir.path_join("poses.json")))
	root.size=Vector2i(480,300)
	var world=preload("res://terrain/world.tscn").instantiate()
	world.manual=true
	root.add_child(world)
	world.set_process(false)
	world.sky.rate=0.
	world.sky.hour=12.6
	var cam=world.cam
	cam.near=.041
	var first=true
	if not views or dir.is_empty():
		push_error("Provide CAFE_OUT with terminal91/poses.json")
		quit(1)
		return
	for key in views:
		var row=views[key]
		var eye=Vector3(row[0],row[1],row[2])
		var target=Vector3(row[3],row[4],row[5])
		root.size=Vector2i(384,240)
		cam.fov=row[6]
		print("VIEW ",cam.keep_aspect," ",cam.fov)
		cam.look_at_from_position(eye,target)
		world.atmosphere(1.)
		world.update_lod(true)
		world.walk.foot=eye-Vector3.UP*1.7
		for j in (132 if first else 54):
			if j%6==0:world.update_lod()
			await process_frame
		first=false
		root.size=Vector2i(1440,900)
		for j in 7:await process_frame
		await RenderingServer.frame_post_draw
		print(key," ",cam.position," to ",target," distance ",cam.position.distance_to(target))
		if root.get_texture().get_image().save_jpg(dir.path_join(key+".jpg"),.97)!=OK:
			quit(1)
			return
	world.queue_free()
	for i in 4:await process_frame
	quit()
