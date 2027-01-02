extends SceneTree
## Match the physical door view before and after, on the connected world.
func _initialize():call_deferred("run")

func run():
	var out=OS.get_environment("CAFE_OUT")
	var poses=JSON.parse_string(FileAccess.get_file_as_string(out+"/poses.json"))
	var world=load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.set_process(false)
	var cam=world.cam
	cam.fov=73.
	cam.near=.05
	for key in poses:
		var row=poses[key]
		cam.look_at_from_position(Vector3(row[0],row[1],row[2]),Vector3(row[3],row[4],row[5]))
		world.update_lod(true)
		for j in (100 if key=="456" else 62):await process_frame
		await RenderingServer.frame_post_draw
		var id=key.get_slice("-",0)
		var subject=root.find_child("Interior_"+id,true,false)
		if not subject:
			push_error("No home: "+id)
		else:
			print("Check ",key," ",subject.get_child_count()," children ",subject.get_meta("decor","original"))
		root.get_texture().get_image().save_jpg(out.path_join(key+".jpg"),.95)
	world.free()
	quit()
