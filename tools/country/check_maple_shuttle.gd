extends SceneTree
var world
var walk
var bus
var pose:Transform3D

func _initialize():call_deferred("run")

# Feet follow each tread separately. Probe the full shoulder and head
# width up to 1.96 m, above the risers, in addition to the walking capsule.
var clearance=PhysicsShapeQueryParameters3D.new()
func tall():
	clearance.transform=Transform3D(pose.basis,walk.foot+pose.basis.y*1.28)
	return world.get_world_3d().direct_space_state.intersect_shape(clearance,1).is_empty()

func traverse(x,z,check_height=true):
	var target=pose*Vector3(x,0.,z)
	var dist=Vector2(target.x-walk.foot.x,target.z-walk.foot.z).length()
	var start=walk.foot
	var steps=ceili(dist/.035)
	for i in range(1,steps+1):
		var diff=start.lerp(target,float(i)/steps)-walk.foot
		diff.y=0.
		if not walk.advance(diff):
			print("BLOCK ",pose.affine_inverse()*walk.foot," ground ",walk.ground(walk.foot+diff)-walk.foot.y)
			return false
		if check_height and not tall():
			print("HEAD OR SHOULDER ",pose.affine_inverse()*walk.foot)
			return false
	return true

func run():
	clearance.shape=BoxShape3D.new()
	clearance.shape.size=Vector3(.60,1.36,.44)
	clearance.collision_mask=8|16|1
	world=preload("res://terrain/world.tscn").instantiate()
	world.manual=true
	root.add_child(world)
	world.set_process(false)
	walk=world.walk
	var eye=Vector3(24800.,24.9,7159.93)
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
	walk.foot=pose*Vector3(-1.89,0.,-3.833)
	walk.foot.y=walk.ground(walk.foot)
	print("START ",pose.affine_inverse()*walk.foot)
	assert(walk.barrier(pose*Vector3(-1.15,.28,-3.833)))
	for i in 12:bus.approach(walk.foot,.08)
	await physics_frame
	await physics_frame
	assert(bus.amount==1. and bus.shell.shape==bus.opened)
	assert(traverse(-.1,-3.833))
	print("FRONT ",pose.affine_inverse()*walk.foot)
	assert(traverse(0.,-1.405))
	walk.check_time=10.
	walk.move(1./60.,Vector3.ZERO)
	assert(not walk.holding and not walk.sitting)
	walk.toggle_grip()
	assert(walk.holding and absf(walk.grip_local.y-2.017)<.002)
	var stand=walk.foot
	for frame in 10:walk.move(1./60.,Vector3.ZERO)
	assert(walk.holding and walk.foot.distance_to(stand)<.005 and walk.seat_hint.visible)
	walk.toggle_grip()
	assert(not walk.holding and not walk.sitting)
	walk.toggle_grip()
	walk.move(1./60.,Vector3.RIGHT)
	assert(not walk.holding)
	walk.move(1./60.,Vector3.ZERO)
	print("GRIP PASS")
	for seat in bus.seats:
		var side=signf(seat[0])
		assert(traverse(0.,seat[2]))
		assert(traverse(side*.118,seat[2],false))
		world.cam.position=walk.foot+Vector3.UP*walk.EYE
		walk.check_time=10.
		walk.move(1./60.,Vector3.ZERO)
		assert(walk.seat_hint.visible)
		var return_to=walk.foot
		walk.toggle_grip()
		walk.toggle_seat()
		walk.toggle_grip()
		assert(not walk.holding and not walk.seat_hint.visible)
		for frame in 30:
			var before=world.cam.position
			walk.move(1./60.,Vector3.ZERO)
			assert(world.cam.position.distance_to(before)<.075)
		assert(walk.seat_hint.visible)
		assert(walk.sitting!=null)
		var point=pose.affine_inverse()*world.cam.position
		assert(absf(point.x-seat[0])<.004 and absf(point.z-seat[2])<.09)
		print("SIT ",point)
		walk.toggle_seat()
		for frame in 30:walk.move_view(1./60.)
		assert(walk.sitting==null and walk.foot==return_to)
		assert(world.cam.position.distance_to(return_to+Vector3.UP*walk.EYE)<.004)
		assert(traverse(0.,seat[2],false))
	for i in 12:bus.approach(pose*Vector3(0.,.517,.165),.08)
	await physics_frame
	assert(traverse(0.,.165))
	assert(traverse(-1.87,.165))
	print("MIDDLE ",pose.affine_inverse()*walk.foot)
	for i in 8:bus.approach(pose*Vector3(-4.,0.,0.),.08)
	assert(bus.amount==1.)
	for i in 9:bus.approach(pose*Vector3(-4.,0.,0.),.08)
	assert(bus.amount>0. and bus.amount<1.)
	for i in 12:bus.approach(walk.foot,.08)
	assert(bus.amount==1. and bus.shell.shape==bus.opened)
	for i in 30:bus.approach(pose*Vector3(-4.,0.,0.),.08)
	assert(bus.amount==0. and bus.shell.shape==bus.closed)
	print("MAPLE PASS")
	walk.leave()
	world.queue_free()
	for i in 4:await process_frame
	quit()
