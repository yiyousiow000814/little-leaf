extends SceneTree
## Use the connected archipelago camera. Only the crossing test pushes a
## simulated approach signal. It never spawns or moves a train.
func _initialize():
	call_deferred("run")

func run():
	var world=load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	current_scene=world
	world.set_process(false)
	var kit=world.get_node("crossings")
	kit.set_process(false)
	var dst=OS.get_environment("CAFE_OUT")
	for id in [5,1,17,26,29,28,0,24,51,61,12,55,10,53,-1,-2,-3,-4]:
		var eye: Vector3
		var target: Vector3
		if id>=0:
			var data=kit.index.crossings[id]
			var key="cross_%02d"%id
			target=Vector3(data[3],data[8]+1.1,data[4])
			eye=target+Vector3(12.,5.,8.)
			if kit.index.barriers.has(key) and kit.index.barriers[key][1].size():
				var p=kit.index.barriers[key][1][0]
				eye=Vector3(p[0],p[2]+2.2,p[1])+Basis(Vector3.UP,-p[3])*Vector3(p[4]*.67,0.,9.)
		elif id==-1:
			target=Vector3(18342,11,6162)
			eye=target+Vector3(-21,10,48)
		elif id==-2:
			target=Vector3(19292,13,5583)
			eye=target+Vector3(48,12,-36)
		elif id==-4:
			target=Vector3(5315.16,world.height_at(5315.16,9164.06,true),9164.06)
			eye=target+Vector3(6.,13.,12.)
		else:
			target=Vector3(27430,39,12762)
			eye=target+Vector3(-80,16,-150)
		world.cam.look_at_from_position(eye,target)
		world.cam.near=.16
		world.cam.fov=58.
		world.atmosphere(0.)
		world.update_lod(true)
		var places=world.get_node("places")
		for retry in 80:
			places.focus(eye)
			if places.active.size()==places.wanted.size():break
			for i in 12:await process_frame
		assert(places.active.size()==places.wanted.size())
		if id>=0:
			kit.set_train_approaching(id,true)
			kit._process(6.04 if id==1 else (7.74 if id==17 else 9.46))
		for i in 9:await RenderingServer.frame_post_draw
		var file=dst.path_join("View%d.jpg"%id)
		assert(root.get_texture().get_image().save_jpg(file,.91)==OK)
		print("SAVED ",id)
	world.queue_free()
	for i in 5:await process_frame
	quit()
