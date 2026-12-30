extends SceneTree
## Replay a single street's eye-level review, without changing scene lighting.
func _initialize():call_deferred("run")

func run():
	var out=OS.get_environment("CAFE_OUT")
	var views=JSON.parse_string(FileAccess.get_file_as_string(out.path_join("poses.json")))
	var world=preload("res://terrain/world.tscn").instantiate()
	world.manual=true
	root.add_child(world)
	world.set_process(false)
	world.sky.rate=0.
	var cam=world.cam
	cam.near=.041
	var first=true
	for key in views:
		var row=views[key]
		world.sky.hour=float(row[7])
		cam.fov=float(row[6])
		cam.look_at_from_position(Vector3(row[0],row[1],row[2]),Vector3(row[3],row[4],row[5]))
		world.update_lod(true)
		for j in (420 if first else 130):
			if j%10==0:world.update_lod()
			await process_frame
		first=false
		await RenderingServer.frame_post_draw
		var subject=root.find_child("Interior_"+key.get_slice("-",0),true,false)
		print(key," ",cam.position," ",subject.get_meta("decor","base") if subject else "street")
		var error=root.get_texture().get_image().save_jpg(out.path_join(key+".jpg"),.967)
		if error:quit(2);return
	world.queue_free()
	for i in 6:await process_frame
	quit()
