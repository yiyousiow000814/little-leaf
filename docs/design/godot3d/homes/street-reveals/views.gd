extends SceneTree
func _initialize():
	call_deferred("go")
func go():
	var stage=load("res://terrain/world.tscn").instantiate()
	root.add_child(stage)
	current_scene=stage
	stage.set_process(false)
	var dst=OS.get_environment("CAFE_OUT")
	var data=JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("SILL_SURVEY")))
	var wanted=OS.get_cmdline_user_args()
	for r in data:
		if not wanted.has(r[1]):continue
		var target=Vector3(r[2],r[3],r[4])
		var dir=Vector3(-r[6],0,r[5])
		var side=Vector3(r[5],0,r[6])
		var eye=target+dir*5.4+side*1.5+Vector3.UP*4.5
		if r[1]=="1590": eye=target+dir*.72+side*3.15+Vector3.UP*2.92
		if r[1]=="11349":eye=target+dir*7.9+side*2.6+Vector3.UP*4.8
		stage.cam.look_at_from_position(eye,target+dir*.7+Vector3.UP*.47 if r[1]=="1590" else target+dir*1.5+Vector3.UP*.56)
		stage.cam.near=.16
		stage.cam.fov=58.
		stage.atmosphere(0.)
		stage.update_lod(true)
		var places=stage.get_node('places')
		for retry in 80:
			places.focus(eye)
			if places.active.size()==places.wanted.size():break
			for t in 8:await process_frame
		for f in 9:await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_jpg(dst.path_join("entry"+r[1]+".jpg"),.94)
		print("SAVED ",r[1])
	stage.queue_free()
	for f in 6:await process_frame
	quit()
