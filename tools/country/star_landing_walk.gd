extends SceneTree
## Walk the two supplied through lifts, including thresholds on both landings.
func _initialize():
	call_deferred("run")

func line(walk,goal):
	for j in 4900:
		var delta=goal-walk.foot
		delta.y=0.
		if delta.length()<.022:return absf(walk.foot.y-goal.y)<.1
		if not walk.advance(delta.limit_length(.04)):
			var pt=walk.foot+delta.limit_length(.04)
			print("ground ",walk.ground(pt)," barrier ",walk.barrier(pt))
			for hit in walk.world.get_world_3d().direct_space_state.intersect_shape(walk.probe,3):print(hit.collider.get_path()," ",hit.shape)
			print("blocked at ",walk.foot," toward ",goal)
			return false
	return false

func run():
	var world=preload("res://terrain/world.tscn").instantiate()
	world.manual=true
	root.add_child(world)
	world.set_process(false)
	world.cam.position=Vector3(24825,3,10414)
	world.update_lod(true)
	for j in 70:
		if j%5==0:world.update_lod()
		await process_frame
	var boats=world.get_node("boats")
	var slot=boats.afloat[248]
	var landing=slot.landing
	var hull=slot.root
	var gate=slot.cabin
	var walk=world.walk
	walk.enabled=true
	var start=landing.frame.to_global(Vector3(0,0,1.1))
	walk.foot=start
	walk.refresh()
	await physics_frame
	await physics_frame
	print("start ",start," level ",walk.ground(start))
	world.cam.position=start+Vector3.UP*1.51
	if not line(walk,landing.frame.global_position):quit(1);return
	world.cam.position=walk.foot+Vector3.UP*1.51
	var goal=hull.to_global(Vector3(-5.335,1.48,1.15))
	if not gate.toggle(world.cam.position,(goal-world.cam.position).normalized()):quit(2);return
	for j in 64:
		await physics_frame
	print("open ",gate.doors[2].phase," and ",gate.doors[3].phase)
	boats.set_physics_process(false)
	for t in [0.,3.,6.,9.,12.]:
		boats.elapsed=t
		boats.swell(slot)
		await physics_frame
		goal=hull.to_global(Vector3(-5.335,1.48,1.15))
		for point in [goal,start]:
			if not line(walk,point):quit(3);return
			print("swell ",t," ",walk.foot," pitch ",landing.plate.rotation.x)
	world.cam.position=landing.frame.global_position+Vector3.UP*1.51
	if not gate.toggle(world.cam.position,(goal-world.cam.position).normalized()):quit(4);return
	for j in 65:
		gate.step(1./60.,world.cam.position)
		await physics_frame
	if gate.doors[2].phase>0. or gate.doors[3].phase>0. or line(walk,goal):quit(5);return
	print("10 crossings OK, closed door blocks")
	quit()
