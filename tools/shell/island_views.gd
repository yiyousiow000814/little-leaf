extends SceneTree
func _initialize():
	call_deferred("shoot")

func shoot():
	var view=SubViewport.new()
	view.size=Vector2i(3200,3200)
	view.render_target_update_mode=SubViewport.UPDATE_ALWAYS
	root.add_child(view)
	var island=load("res://shell/island.tscn").instantiate()
	view.add_child(island)
	island.set_process(false)
	var folder=OS.get_environment("CAFE_OUT")
	if folder.is_empty():
		push_error("Set CAFE_OUT for the captured views.")
		quit(2)
		return
	var dest=folder.path_join(OS.get_environment("PASS_NAME"))
	DirAccess.make_dir_recursive_absolute(dest)
	var shots=JSON.parse_string(FileAccess.get_file_as_string(get_script().resource_path.get_base_dir().path_join("island_views.json")))
	for key in shots:
		var shot=shots[key]
		if not OS.get_environment("ONLY").is_empty() and not key in OS.get_environment("ONLY").split(","):continue
		view.size=Vector2i(2600,2600) if key=="Island" else Vector2i(1536,960)
		var cam=island.cam
		var a=shot[0]
		var b=shot[1]
		cam.look_at_from_position(Vector3(a[0],a[1],a[2]),Vector3(b[0],b[1],b[2]),Vector3.FORWARD if key=="Island" else Vector3.UP)
		if shot[2]>0:cam.set_orthogonal(shot[2],.18,2500.)
		else:cam.set_perspective(-shot[2],.035,1500.)
		island.update_lod(true)
		island.atelier_view(false,int(shot[3]))
		island.weather(0.)
		for i in 4:await RenderingServer.frame_post_draw
		var pic=view.get_texture().get_image()
		var err=pic.save_jpg(dest+"/"+key+".jpg",.955)
		print(key," ",err)
		if err!=OK:
			quit(1)
			return
	quit()
