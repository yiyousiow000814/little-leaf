extends SceneTree
## Capture the streamed game at each recorded entrance. Keep the camera and ID in the log.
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
	var prev=Vector3.INF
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
		for j in (85 if prev.distance_to(eye)>100 else 20):
			if j%5==0:world.update_lod()
			await process_frame
		if street:
			world.walk.refresh()
			for j in 4:await physics_frame
			var h=world.walk.ground(eye-Vector3.UP*row[1])
			target.y+=h+row[1]-eye.y
			eye.y=h+row[1]
			cam.look_at_from_position(eye,target)
			world.atmosphere(1.)
		if row.size() > 9 and row[8] == "B35":
			var car = world.get_node("LeafCar").car
			car.goal = Vector4(0,1,0,1)
			car.drive(0, deg_to_rad(row[9]))
			for tick in 180:
				if car.openings == car.goal: break
				await process_frame
			if car.openings != car.goal:
				quit(1)
				return
		if row.size()>9 and row[8] in ["shut","half","open"]:
			for s in get_nodes_in_group("mai_shutters"):
				if s.owner_id==row[9]:
					s.fraction=0. if row[8]=="shut" else (.5 if row[8]=="half" else 1.)
					s.pose()
		if row.size()>9 and row[8]=="star_board":
			var bus=world.get_node("boats").afloat[248].cabin
			bus._set_group("右",true)
			for j in 65:await physics_frame
			assert(bus.doors[2].phase==1.)
		var chart
		if row.size()>9 and row[8]=="chart":
			chart=preload("house_chart.gd").install(world,row[9])
		prev=eye
		root.size=Vector2i(1200,675) if row.size()>7 else Vector2i(800,500)
		for j in 6:await process_frame
		await RenderingServer.frame_post_draw
		print(key," ",cam.position," to ",target)
		if chart:
			root.get_texture().get_image().save_png(dir.path_join(key+".png"))
			chart.queue_free()
		if root.get_texture().get_image().save_jpg(dir.path_join(key+".jpg"),.96)!=OK:
			quit(1)
			return
	world.queue_free()
	for i in 4:await process_frame
	quit()
