extends SceneTree

func _initialize():
	call_deferred("snap")

func snap():
	var stage=load("res://terrain/world.tscn").instantiate()
	root.add_child(stage)
	current_scene=stage
	stage.set_process(false)
	var dst=OS.get_environment("CAFE_OUT")
	var points={
		"bridge": [Vector3(23265.1,34.544,14300.1),Vector3(-1.1,4.2,3.2)],
		"side": [Vector3(23275.4,33.35,14295.),Vector3(2.4,4.7,4.4)],
		"deck": [Vector3(23269.3,33.34,14297.3),Vector3(8.1,1.38,-6.4)],
		"south": [Vector3(23269.3,33.4,14297.3),Vector3(-3.,2.,15.)],
		"north": [Vector3(23269.3,33.4,14297.3),Vector3(2.9,1.9,-15.)],
		"center": [Vector3(23269.3,33.4,14297.3),Vector3(-.2,25.,1.)],
		"dongcha": [Vector3(10978.13,82.93,6908.36),Vector3(-.4,9.,4.)],
		"luoyu": [Vector3(6652.33,78.22,7043.18), Vector3(-.4,9.,4.)],
		"onsen": [Vector3(23066.7,70.764,7027.1), Vector3(-.55,10.,5.2)],
		"maple1": [Vector3(24248.1,28.94,7113.73), Vector3(-.4,9.,4.)],
		"maple2": [Vector3(24590.1,25.14,7126.66),Vector3(-.4,9.,4.)],
		"antler": [Vector3(27009.51,30.69,9365.26),Vector3(-.4,9.,4.)],
	}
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
		for f in 30:await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_jpg(dst.path_join(tag+'.jpg'),.961)
		print('SAVED ',tag)
	stage.queue_free()
	for f in 6:await process_frame
	quit()
