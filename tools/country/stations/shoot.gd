extends SceneTree
func _initialize():call_deferred("run")
func run():
	var dir=OS.get_environment("CAFE_OUT")
	var views=JSON.parse_string(FileAccess.get_file_as_string(get_script().resource_path.get_base_dir().path_join("views.json")))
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
	for key in views:
		world.sky.hour = 20.5 if key.begins_with("night") else 14.2
		var row=views[key]
		var eye=Vector3(row[0],row[1],row[2])
		var target=Vector3(row[3],row[4],row[5])
		if key.ends_with("0"):root.size=Vector2i(384,240)
		cam.fov=row[6]
		print("VIEW ",cam.keep_aspect," ",cam.fov)
		cam.look_at_from_position(eye,target)
		world.atmosphere(1.)
		world.update_lod(true)
		world.walk.foot=eye-Vector3.UP*1.7
		for j in ((100 if first else 60) if key.ends_with("0") else 7):
			if j%6==0:world.update_lod()
			await process_frame
		var places=world.get_node("places")
		for k in 470:
			if k%25==0:places.focus(eye)
			var pending=0
			for item in places.wanted:
				if not places.active.has(item) and not (item>=0 and places.active.has(~item)):pending+=1
			if pending==0 or k==469:
				print("PENDING ",key," ",pending," +",k)
				break
			await process_frame
		first=false
		root.size=Vector2i(1920,1080)
		if key=="street":
			world.walk.refresh()
			await physics_frame
			await physics_frame
			var floor_y=world.walk.ground(world.walk.foot)
			if abs(floor_y-eye.y)<5.:cam.position.y=floor_y+1.7
		for j in 12:await process_frame
		await RenderingServer.frame_post_draw
		print(key," ",cam.position," to ",target," distance ",cam.position.distance_to(target))
		root.get_texture().get_image().save_jpg(dir.path_join(key+".jpg"),.97)
	world.queue_free()
	for i in 4:await process_frame
	quit()
