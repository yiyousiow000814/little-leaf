extends SceneTree
func _initialize():
	call_deferred("run")

func run():
	var folder = OS.get_environment("CAFE_OUT").path_join("Walk")
	for region in OS.get_cmdline_user_args():
		var shots = JSON.parse_string(FileAccess.get_file_as_string(folder.path_join(region+".json")))
		var town = load("res://town/"+region+".tscn").instantiate()
		root.add_child(town)
		town.preview=true
		await process_frame
		for row in shots:
			for q in town.rooms.index:
				if row[0]!=q[0]: continue
				var base=Vector3(q[1],q[2],q[3])
				var right=Vector3(q[4],0.,q[5])
				var back=Vector3(q[5],0.,-q[4])
				town.cam.position=base+right*row[1]+back*row[2]+Vector3.UP*1.52
				town.cam.look_at(base+right*row[3]+back*row[4]+Vector3.UP*.98)
				town.cam.fov=68
				town.nearby()
				town.rooms.focus(town.cam.position)
				for i in 10:await RenderingServer.frame_post_draw
				assert(town.rooms.occupants.has(row[0]))
				root.get_texture().get_image().save_jpg(folder.path_join(region+row[0]+".jpg"),.94)
				print(region," ",row)
		town.queue_free()
		await process_frame
	quit()
