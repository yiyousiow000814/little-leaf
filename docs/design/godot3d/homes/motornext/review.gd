extends SceneTree
func _initialize():
	call_deferred('snap')

func snap():
	var stage=load('res://terrain/world.tscn').instantiate()
	root.add_child(stage)
	current_scene=stage
	stage.set_process(false)
	var dst=OS.get_environment('CAFE_OUT')
	var points={
	'west':[Vector3(10319.7,87.6,8379.),Vector3(-28.,1.,4.7)],
	'east':[Vector3(10319.7,87.6,8379.),Vector3(24.,3.2,-3.2)],
	'west-top':[Vector3(10319.7,87.6,8379.),Vector3(0.,60.,20.)],
	'west-lane':[Vector3(10329.7,87.9,8377.),Vector3(-11.,-.4,2.)],
	'north':[Vector3(25817.,16.,12887.),Vector3(17.,2.4,-28.)],
	'south':[Vector3(25813.,15.7,12893.),Vector3(-10.,.9,18.)],
	'south-top':[Vector3(25819.,16.,12886.),Vector3(-47.,28.,16.)],
	'track':[Vector3(24595.,27.3,13572.),Vector3(-17.,-.7,-21.)],
	'track-out':[Vector3(24595.,27.4,13572.),Vector3(11.,2.,16.)]}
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
