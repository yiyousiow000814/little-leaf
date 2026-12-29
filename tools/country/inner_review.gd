extends SceneTree
func _initialize():call_deferred("run")
func run():
	var world=load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.set_process(false)
	var cam=world.cam
	cam.fov=55.
	cam.near=.047
	var poses=JSON.parse_string(FileAccess.get_file_as_string(ProjectSettings.globalize_path("res://../docs/design/godot3d/homes/station12/poses.json")))
	var rooms=world.get_node("rooms")
	for key in poses:
		var p=poses[key]
		var door=Vector3(p[3],p[4]-.02,p[5])
		var into=(door-Vector3(p[0],door.y,p[2])).normalized()
		var start=door+into*.91
		cam.look_at_from_position(start,start+into)
		world.update_lod(true)
		for j in (140 if key=="17655" else 28):await process_frame
		var home=rooms.active["leaf"]
		var hinges=home.hinges.get(key,[])
		if not hinges:
			print("Missing ",key)
			continue
		var chosen=hinges[0]
		var distance=INF
		for h in hinges:
			var test=h.global_position.distance_to(start)
			if test<distance:
				chosen=h
				distance=test
		var hinge=chosen.get_parent()
		var w=chosen.get_child(0).scale.x
		var side=signf(hinge.to_local(start).z)
		var grip=hinge.to_global(Vector3(w-.108,1.,side*.08))
		var view=hinge.to_global(Vector3(w-.31,1.13,side*.62))
		cam.look_at_from_position(view,grip)
		for j in 36:
			await process_frame
			chosen.rotation.y=0.
			chosen.set_meta("swing",0.)
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_jpg(OS.get_environment("CAFE_OUT").path_join(key+".jpg"),.97)
		print(key," ",w," ",side)
	world.free()
	quit()
