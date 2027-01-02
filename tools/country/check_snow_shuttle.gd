extends "check_maple_shuttle.gd"
func run():
	clearance.shape=BoxShape3D.new()
	clearance.shape.size=Vector3(.60,1.36,.44)
	clearance.collision_mask=8|16|1
	world=preload("res://terrain/world.tscn").instantiate()
	world.manual=true
	root.add_child(world)
	world.set_process(false)
	walk=world.walk
	var eye=Vector3(6906.55,32.39,1283.98)
	world.cam.position=eye
	world.update_lod(true)
	for i in 300:
		if i%6==0:world.update_lod()
		await process_frame
		if i%15==0:
			walk.foot=eye-Vector3.UP*1.61
			walk.refresh()
			for item in get_nodes_in_group("walkable_shuttles"):
				if item.global_position.distance_to(eye)<5.:bus=item
			if bus and i>60:break
	if not bus:
		printerr("No bus loaded")
		quit(1)
		return
	pose=bus.global_transform
	await physics_frame
	await physics_frame
	print("LOADED ",pose)
	walk.foot=pose*Vector3(-1.89,0.,0.)
	walk.foot.y=walk.ground(walk.foot)
	print("START ",pose.affine_inverse()*walk.foot)
	assert(walk.barrier(pose*Vector3(-1.086,.3,0.)))
	for i in 13:bus.approach(walk.foot,.08)
	await physics_frame
	await physics_frame
	assert(bus.amount==1.)
	assert(traverse(0.,0.))
	assert(traverse(-.21,.605))
	walk.toggle_grip()
	assert(walk.holding!=null and walk.grip_local.y<1.9)
	walk.toggle_grip()
	print("POLE OK")
	for seat in bus.seats:
		assert(traverse(0.,seat[2]))
		assert(traverse(.088*signf(seat[0]),seat[2],false))
		walk.toggle_seat()
		assert(walk.sitting!=null)
		for i in 31:walk.move_view(.016)
		walk.toggle_seat()
		for i in 31:walk.move_view(.016)
		assert(traverse(0.,seat[2],false))
	assert(traverse(0.,0.))
	assert(traverse(-1.89,0.))
	assert(bus.seats.size()==12)
	print("SNOW PASS ",bus.seats.size())
	walk.leave()
	world.queue_free()
	for i in 4:await process_frame
	quit()
