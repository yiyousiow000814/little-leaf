extends SceneTree
func _initialize():
	call_deferred("run")
func point(u,v,h):
	return Vector3(25732.+u*.0004+v,12.8+h,10350.+u-v*.0004)
func run():
	var world=load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.set_process(false)
	var st=point(30,-1.2,1.51)
	world.cam.look_at_from_position(st,point(30,4,1.4))
	world.walk.enter(st)
	world.atmosphere(6.)
	for i in 115:await process_frame
	var walker=world.walk
	var failed=false
	walker.refresh()
	await physics_frame
	for uv in [[30.,11.26,0],[27.75,11.26,0],[27.75,20.,26],[27.75,11.26,0],[30.,11.26,0],[30.,-1.2,0]]:
		var p=point(uv[0],uv[1],uv[2])
		for i in 232:
			var a=(p-walker.foot)
			a.y=0.
			if a.length()<.035:
				walker.motion=Vector3.ZERO
				break
			walker.move(.065,a.limit_length(.092)/.065)
			await physics_frame
		print("CROSSING ",walker.foot," expected ",p," cars ",get_nodes_in_group("station_cars").size())
		if p.distance_to(walker.foot)>.34:
			failed=true
			print("FAILED")
			for cab in get_nodes_in_group("station_cars"):
				print(cab.to_local(walker.foot)," demands ",cab.station," ",cab.aperture," ",cab.demand," ",cab.aboard," ",cab.cooldown)
			for x in range(0,11):
				var where=walker.foot+Vector3(x*.04,0,0)
				var g=walker.ground(where)
				where.y=g
				if not walker.barrier(where):
					print(x," no barrier ",g)
					continue
				for k in world.get_world_3d().direct_space_state.intersect_shape(walker.probe,4):
					print(x," ",g," ",k.collider.get_path())
			break
	world.free()
	quit(1 if failed else 0)
