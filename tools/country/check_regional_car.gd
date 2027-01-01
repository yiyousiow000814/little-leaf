extends SceneTree
## Replay boarding at a real surveyed parking spot, including the LOD transition.
func _initialize():
	call_deferred("run")

func snap(key):
	if DisplayServer.get_name()=="headless":return
	for j in 5:await process_frame
	await RenderingServer.frame_post_draw
	var dir=OS.get_environment("CAFE_OUT").path_join("worldhomes/regional")
	DirAccess.make_dir_recursive_absolute(dir)
	root.get_texture().get_image().save_jpg(dir.path_join(key+".jpg"),.97)

func run():
	var args=OS.get_cmdline_user_args()
	var code=args[0]
	var at=Vector3(float(args[1]),float(args[2]),float(args[3]))
	var world=preload("res://terrain/world.tscn").instantiate()
	world.manual=true
	root.add_child(world)
	world.set_process(false)
	world.sky.rate=0.
	world.sky.hour=14.
	var walk=world.walk
	var driver=world.driver
	var cam=world.cam
	cam.near=.035
	cam.look_at_from_position(at+Vector3(2,2,2),at)
	walk.enter(cam.global_position)
	world.atmosphere(1.)
	for j in 96:
		if j%5==0:world.update_lod()
		await process_frame
	walk.refresh()
	for j in 5:await physics_frame
	var choices=get_nodes_in_group("leaf_drivable").filter(func(c):return c.origin_kit==code and c.global_position.distance_to(at)<.48)
	if choices.size()!=1:
		print("missing ",code," ",at," ",choices.size())
		quit(1)
		return
	var car=choices[0]
	assert(car.tier==1)
	walk.foot=driver.stand(car)
	walk.foot.y=walk.ground(walk.foot)
	walk.spawn_retry=0.
	driver.action()
	print(code," ",at," foot ",walk.foot," phase ",driver.phase," denied ",driver.denied)
	if driver.phase!=driver.BOARD:
		var space=world.get_world_3d().direct_space_state
		var dims=driver.SIZES[code]
		driver.probe.shape.size=Vector3(dims.w,dims.y-.28,1.24)
		for hit in space.intersect_shape(driver.probe,4):
			print("sweep ",hit.collider.get_path())
		if walk.barrier(walk.foot):
			for hit in space.intersect_shape(walk.probe,4):print("foot ",hit.collider.get_path())
		cam.look_at_from_position(car.to_global(Vector3(.1,6.,.2)),car.global_position)
		await snap(code+"blocked"+str(roundi(at.x)))
		quit(2)
		return
	car.set_process(false)
	assert(car.tier==0)
	cam.look_at_from_position(car.to_global(Vector3(3.1,1.72,2.27)),car.to_global(Vector3(.2,.86,0.)))
	for i in 95:
		car._process(1./60.)
		driver.tick(1./60.,Vector3.ZERO,false)
		if i==37:await snap(code+"open")
	assert(driver.phase==driver.ROAD and car.openings.y==0.)
	var eye=car.assembler.v3(car.kit["数"]["点"]["驾驶时眼睛_175"])
	cam.fov=76.
	cam.look_at_from_position(car.to_global(eye),car.to_global(eye+Vector3(-.25,-.31,-1)))
	await snap(code+"cab")
	for j in 12:driver.tick(1./60.,Vector3.FORWARD,false)
	for j in 20:driver.tick(1./60.,Vector3.ZERO,true)
	print("travel ",driver.distance)
	driver.action()
	assert(driver.phase==driver.ALIGHT)
	for i in 95:
		car._process(1./60.)
		driver.tick(1./60.,Vector3.ZERO,false)
	assert(not driver.active() and not car.occupied and car.tier==1)
	print("PASS ",code," board stop alight ",walk.foot)
	quit()
