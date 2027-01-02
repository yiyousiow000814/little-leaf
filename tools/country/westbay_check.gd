extends SceneTree
## In the continuous world, force repeated near and far loads. No rendering needed.
func _initialize():
	call_deferred("run")

func run():
	var world = load("res://terrain/world.tscn").instantiate()
	world.manual = true
	root.add_child(world)
	world.set_process(false)
	var ok := true
	for eye in [Vector3(3499.8,25.2,10478.9),Vector3(3602,92,10228),Vector3(3499.8,25.2,10478.9)]:
		world.cam.look_at_from_position(eye,Vector3(3501,24.9,10473),Vector3.UP)
		world.update_lod(true)
		for i in 170:
			world.update_lod()
			OS.delay_msec(8)
			await process_frame
		var ground: float = world.height_at(3501.,10473.)
		var units := []
		var gates := []
		for n in get_nodes_in_group("world_entry_leaf"):
			if n.get_parent().name=="Entry_11462":
				gates.append(n.get_parent().global_position.y)
		for n in get_nodes_in_group("world_interiors"):
			if n.name=="Interior_11462":
				units.append(n.global_position.y)
		print("West Bay 11462 ",eye," soil=",ground," floor=",units," hinge=",gates)
		if eye.y < 30:
			ok = ok and abs(ground-23.535)<.05 and units.size()==1 and abs(units[0]-23.6)<.005 and gates.size()==1 and abs(gates[0]-23.6)<.1
	world.queue_free()
	for i in 3:await process_frame
	quit(0 if ok else 1)
