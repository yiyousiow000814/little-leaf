extends SceneTree

func _initialize():
	call_deferred("run")

func snap(key):
	if DisplayServer.get_name()=="headless":return
	for j in 4:await process_frame
	await RenderingServer.frame_post_draw
	var dir=OS.get_environment("CAFE_OUT").path_join("worldhomes/drive")
	DirAccess.make_dir_recursive_absolute(dir)
	root.get_texture().get_image().save_jpg(dir.path_join(key+".jpg"),.97)

func run():
	var world=preload("res://terrain/world.tscn").instantiate()
	world.manual=true
	root.add_child(world)
	world.set_process(false)
	world.sky.rate=0.
	world.sky.hour=14.
	var walk=world.walk
	var driver=world.driver
	var street=world.get_node("LeafCar")
	var cam=world.cam
	var where=Vector3(8953.54,62.54,7098.08)
	cam.look_at_from_position(where,street.position+Vector3.UP)
	walk.enter(where)
	world.atmosphere(1.)
	for j in 87:
		if j%5==0:world.update_lod()
		await process_frame
	walk.refresh()
	for j in 5:await physics_frame
	walk.move(.04,Vector3.ZERO)
	var car=street.car
	print("B35 enter ",walk.foot," vs ",driver.stand(car)," road ",world.height_at(street.position.x,street.position.z))
	car.set_process(false)
	await snap("walk")
	var block=StaticBody3D.new()
	var box=CollisionShape3D.new()
	box.shape=BoxShape3D.new()
	box.shape.size=Vector3(.3,1.5,.24)
	block.add_child(box)
	world.add_child(block)
	block.global_position=car.to_global(Vector3(1.34,.75,-.2))
	await physics_frame
	driver.action()
	assert(not driver.active() and driver.denied>0.)
	block.free()
	await physics_frame
	driver.action()
	print("B35 phase ",driver.phase," denied ",driver.denied)
	assert(driver.phase==driver.BOARD)
	for i in 90:
		if driver.phase==driver.ROAD:break
		car._process(1./60.)
		driver.tick(1./60.,Vector3.FORWARD,false)
	assert(driver.phase==driver.ROAD and car.openings.y==0. and driver.distance==0.)
	await snap("start")
	print("B35 road ",car.global_position)
	for i in 160:
		car._process(1./60.)
		driver.tick(1./60.,Vector3(-.16 if i<40 else .0,0,-1),false)
		if i==45:
			driver.action()
			assert(driver.phase==driver.ROAD)
		if i==125:await snap("road")
	assert(driver.distance>8.)
	for i in 75:driver.tick(1./60.,Vector3.ZERO,true)
	assert(driver.speed==0.)
	await snap("stop")
	var before=car.global_position
	for i in 40:driver.tick(1./60.,Vector3.BACK,false)
	for i in 35:driver.tick(1./60.,Vector3.ZERO,true)
	assert((car.global_position-before).dot(car.global_basis.z)>.5)
	block=StaticBody3D.new()
	box=CollisionShape3D.new()
	box.shape=BoxShape3D.new()
	box.shape.size=Vector3(2.1,1.6,.14)
	block.add_child(box)
	world.add_child(block)
	block.global_transform=car.global_transform.translated_local(Vector3(0,.8,-1.94))
	await physics_frame
	before=car.global_position
	for j in 30:driver.tick(1./60.,Vector3.FORWARD,false)
	assert(driver.speed==0. and car.global_position.distance_to(before)<.21)
	block.free()
	await physics_frame
	driver.action()
	assert(driver.phase==driver.ALIGHT)
	for i in 90:
		car._process(1./60.)
		driver.tick(1./60.,Vector3.ZERO,false)
		if i==39:await snap("door")
	assert(not driver.active() and car.openings.y==0.)
	street._process(.01)
	assert(driver.nearby()==car and not walk.barrier(walk.foot))
	await snap("exit")
	print("B35 PASS ",driver.distance," metres, brake, reverse, alight ",walk.foot)
	quit()
