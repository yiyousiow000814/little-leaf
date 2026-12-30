extends SceneTree
## Walks over every heated crossing, pavement to pavement, on the real collision.
## godot --headless --path game -s ../tools/country/heated_walk.gd
func _initialize():
	run.call_deferred()

func run():
	var world = load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.set_process(false)
	var places = world.get_node("places")
	var walker = preload("res://terrain/footpath.gd").new(world)
	var failed := 0
	for n in places.heated.rows.size():
		var r = places.heated.rows[n]
		var across := Vector3(r[3],0.,r[4])
		var centre := Vector3(r[0],r[1],r[2])
		world.cam.position = centre+Vector3.UP*1.6
		for i in 3000:
			await process_frame
			if i%10 == 9:
				OS.delay_msec(10)
				places.focus(world.cam.position)
				if i > 25 and places.active.size() >= places.wanted.size():break
		walker.foot = centre
		walker.refresh()
		for i in 3:await physics_frame
		var from: Vector3 = centre-across*(float(r[10])+.2)
		var length: float = float(r[10])+float(r[11])+.4
		walker.foot = from
		walker.foot.y = walker.ground(from)
		var biggest := 0.
		var walked := 0.
		while walked < length:
			var y: float = walker.foot.y
			if not walker.advance(across*.1):break
			biggest = maxf(biggest,absf(walker.foot.y-y))
			walked += .1
		var ok := walked >= length-.01
		failed += int(not ok)
		print("HEATED walk ",n," ","ok" if ok else "STOPPED"," ",snappedf(walked,.1)," of ",snappedf(length,.1)," m, largest rise ",snappedf(biggest*100.,.1)," cm")
	print("HEATED walk failures=",failed)
	quit(failed)
