extends SceneTree
func _initialize():
	call_deferred('snap')

func snap():
	var stage=load('res://terrain/world.tscn').instantiate()
	root.add_child(stage)
	current_scene=stage
	stage.set_process(false)
	var dst=OS.get_environment('CAFE_OUT')
	var points={'high58':[Vector3(24613.42,29.,13555.11),Vector3(-32.,-2.,-23.)],
	'high59':[Vector3(24291.3,39.,13834.2),Vector3(32.,52.,30.)],
	'path177':[Vector3(7017.29,79.43,6223.47),Vector3(-4.,5.,7.)],
	'highstep':[Vector3(24370.,39.,13770.),Vector3(14.,35.,47.)],
	'close':[Vector3(24279.,42.3,13843.9),Vector3(-8.,10.,9.)],
	'road130':[Vector3(12836.63,26.,8692.93),Vector3(-21.,7.,-5.)],
	'road137':[Vector3(9529.38,97.47,5808.73),Vector3(19.,7.,2.)]}
	for tag in points:
		var target = points[tag][0]
		var eye=target+points[tag][1]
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
