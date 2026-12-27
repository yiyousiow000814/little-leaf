extends SceneTree

func _initialize():
	shoot.call_deferred()

func shoot():
	var scene=load("res://shell/island.tscn").instantiate()
	root.add_child(scene)
	scene.set_process(false)
	var folder=OS.get_environment("CAFE_OUT").path_join("Rooms")
	DirAccess.make_dir_recursive_absolute(folder)
	var data=JSON.parse_string(FileAccess.get_file_as_string("res://shell/homes.json"))
	for id in data.families:
		var ref=data.sites[id]
		var origin=Vector3(ref[0][0],ref[0][2],ref[0][1])
		var along=Vector3(sin(ref[1]),0,-cos(ref[1]))
		var right=Vector3(cos(ref[1]),0,sin(ref[1]))
		var aim=origin+along*4.1
		for row in data.families[id]:
			if row[0]=="work":aim=origin+right*row[1]-along*row[2]
		for i in 2:
			var eye=origin+along*1.02+Vector3.UP*1.59
			var target=aim+Vector3.UP*1.14
			if i==0:
				target=origin+along*4.85+Vector3.UP*1.03
				eye=origin+along*.29+Vector3.UP*1.75
			else:
				eye+=right*(.39 if right.dot(aim-origin)<0. else -.39)
				scene.atelier_view(false,1)
			scene.cam.set_perspective(72. if i==0 else 64.,.035,1500.)
			scene.cam.look_at_from_position(eye,target)
			scene.update_lod(true)
			for j in 3:await RenderingServer.frame_post_draw
			var pic=root.get_texture().get_image()
			if pic.save_jpg(folder+"/"+id+str(i)+".jpg",.947)!=OK:quit(1);return
			scene.atelier_view(false,0)
		print(id)
	quit()
