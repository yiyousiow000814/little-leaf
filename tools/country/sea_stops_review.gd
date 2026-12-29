extends SceneTree
## Match the shelter view before and after, on the connected world.
func _initialize():call_deferred("run")

func run():
	var out=OS.get_environment("CAFE_OUT")
	var poses=JSON.parse_string(FileAccess.get_file_as_string(out+"/poses.json"))
	var world=load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.set_process(false)
	var cam=world.cam
	cam.fov=57.
	cam.near=.05
	for key in poses:
		var row=poses[key]
		cam.look_at_from_position(Vector3(row[0],row[1],row[2]),Vector3(row[3],row[4],row[5]))
		world.update_lod(true)
		for j in 70:await process_frame
		var places=world.get_node("places")
		var waited=0
		while places.waiting_at(cam.global_position) and waited<780:
			waited+=1
			await process_frame
		if places.waiting_at(cam.global_position):push_error("timeout")
		print(key," ",waited)
		for j in 6:await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_jpg(out.path_join(key+".jpg"),.95)
	world.free()
	quit()
