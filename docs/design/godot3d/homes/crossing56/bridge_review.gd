extends SceneTree
func _initialize():
	call_deferred('snap')

func snap():
	var stage=load('res://terrain/world.tscn').instantiate()
	root.add_child(stage)
	current_scene=stage
	stage.set_process(false)
	var dst=OS.get_environment('CAFE_OUT')
	var points={'bridge':Vector3(23265.1,34.544,14300.1),
	'onsen':Vector3(23066.7,70.764,7027.1)}
	for tag in points:
		var target = points[tag]
		var eye=target+(Vector3(-1.1,4.2,3.2) if tag=="bridge" else Vector3(-.55,10.,5.2))
		stage.cam.look_at_from_position(eye,target)
		stage.cam.near=.09
		stage.cam.fov=62.
		stage.atmosphere(0.)
		stage.update_lod(true)
		var places=stage.get_node('places')
		for retry in 80:
			places.focus(eye)
			if places.active.size()==places.wanted.size():break
			for t in 8:await process_frame
		for f in 22:await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_jpg(dst.path_join(tag+'.jpg'),.953)
		print('SAVED ',tag)

	stage.queue_free()
	for f in 6:await process_frame
	quit()
