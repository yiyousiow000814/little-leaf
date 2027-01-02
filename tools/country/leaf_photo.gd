extends SceneTree
## Wait for the buildings and trees in the foreground before recording a comparison.
func _initialize():
	call_deferred("run")

func run():
	var dir=OS.get_environment("CAFE_OUT")
	var area=OS.get_cmdline_user_args()[0]
	var views=JSON.parse_string(FileAccess.get_file_as_string(dir.path_join(area+".views")))
	dir=dir.path_join(area)
	DirAccess.make_dir_recursive_absolute(dir)
	var world=preload("res://terrain/world.tscn").instantiate()
	world.manual=true
	root.add_child(world)
	world.set_process(false)
	world.sky.rate=0.
	world.sky.hour=12.6
	var cam=world.cam
	cam.near=.041

	for key in views:
		var row=views[key]
		var eye=Vector3(row[0],row[1],row[2])
		var target=Vector3(row[3],row[4],row[5])
		root.size=Vector2i(320,200)
		cam.fov=row[6]
		world.sky.hour=row[7] if row.size()>7 else 12.6
		var street=row.size()>9 and row[8]=="street"
		if street:
			var h=world.height_at(eye.x,eye.z)
			eye.y+=h
			target.y+=h
			world.sky.rain=row[9]
		cam.look_at_from_position(eye,target)
		world.walk.foot=eye-Vector3.UP*1.7
		world.atmosphere(1.)
		world.update_lod(true)
		var atlas=world.get_node("places")
		var pending=[]
		for j in 480:
			if j%10==0:
				world.update_lod()
				if j>=60:
					pending.clear()
					for id in atlas.wanted:
						if id<0 or atlas.active.has(id):continue
						var box:AABB=atlas.cells[id][0]
						if target.distance_to(target.clamp(box.position,box.end))<74.:pending.append(id)
					if not pending.size():break
			await process_frame
		if pending.size():print("PENDING ",key," ",pending)
		root.size=Vector2i(1200,675) if row.size()>7 else Vector2i(800,500)
		for j in 6:await process_frame
		await RenderingServer.frame_post_draw
		print(key," ",cam.position," to ",target)
		if root.get_texture().get_image().save_jpg(dir.path_join(key+".jpg"),.96)!=OK:
			quit(1)
			return
	world.queue_free()
	for i in 4:await process_frame
	quit()
