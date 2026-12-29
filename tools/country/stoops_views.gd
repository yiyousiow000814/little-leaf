extends SceneTree

func _initialize():
	call_deferred("capture")

func capture():
	var world=load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.set_process(false)
	var out = OS.get_environment("CAFE_OUT")
	var entries=JSON.parse_string(FileAccess.get_file_as_string("res://terrain/places/stoops.json"))
	for slug in ["cedar","coconut"]:
		for row in entries[slug]:
			if row[0] not in ["12907","2395","12056"]:
				continue
			var rot = Basis(Vector3.UP, -float(row[3]))
			var base=Vector3(row[1],row[8],row[2])
			var eye=base+rot*Vector3(1.06,1.57,3.04)
			world.cam.look_at_from_position(eye,base+rot*Vector3(0,.22,.4))
			world.walk.enter(eye)
			world.cam.position=eye
			world.atmosphere(6.)
			for i in 125:
				await process_frame
			await RenderingServer.frame_post_draw
			root.get_texture().get_image().save_jpg(out.path_join(row[0]+".jpg"),.952)
			print("saved ", row[0])
	world.free()
	quit()
