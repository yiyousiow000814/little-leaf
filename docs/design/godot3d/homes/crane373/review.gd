extends SceneTree
func _initialize():
	call_deferred('snap')

func snap():
	var args=OS.get_cmdline_user_args()
	var wide=args.has('world')
	var stage=load('res://terrain/world.tscn' if wide else 'res://town/crane.tscn').instantiate()
	root.add_child(stage)
	current_scene=stage
	stage.set_process(false)
	var dst=OS.get_environment('CAFE_OUT')
	var data=JSON.parse_string(FileAccess.get_file_as_string('res://terrain/crossings/index.json'))
	var p=data.barriers.cross_56[1][0]
	var target=Vector3(25497.,16.56,11612.)
	for i in range(3):
		var eye=Vector3(p[0],p[2]+2.2,p[1])+Basis(Vector3.UP,-p[3])*Vector3(p[4]*.67,0.,9.)
		if i==0:eye=target+Vector3(-6.8,2.3,7.)
		if i==1:eye=target+Vector3(-.2,25.,1.)
		if i==2:eye=target+Vector3(15.3,2.1,3.5)
		stage.cam.look_at_from_position(eye,target)
		stage.cam.near=.16
		stage.cam.fov=58.
		if wide:
			stage.atmosphere(0.)
			stage.update_lod(true)
			var places=stage.get_node('places')
			for retry in 80:
				places.focus(eye)
				if places.active.size()==places.wanted.size():break
				for t in 8:await process_frame
		for f in 12:await RenderingServer.frame_post_draw
		var filename=args[0]+args[1]+str(i)+'.jpg'
		root.get_texture().get_image().save_jpg(dst.path_join(filename),.953)
		print('SAVED ',filename)
	stage.queue_free()
	for f in 6:await process_frame
	quit()
