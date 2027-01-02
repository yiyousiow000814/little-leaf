extends SceneTree
## Diagnostic only. Sample 5 m straight out from each authored threshold.
## This does not certify an entrance or replace a through_walk round trip.
func _initialize():
	call_deferred("run")

func run():
	var args:=OS.get_cmdline_user_args()
	if args.size()!=2 or DisplayServer.get_name()!="headless":
		quit(2)
		return
	var cases=JSON.parse_string(FileAccess.get_file_as_string(args[0]))
	var scene=preload("res://terrain/world.tscn").instantiate()
	scene.manual=true
	root.add_child(scene)
	scene.set_process(false)
	var w=scene.walk
	var file=FileAccess.open(args[1],FileAccess.WRITE)
	file.store_line("area,id,side,origin_x,origin_z,door_y,distance,x,z,ground_y,change,obstruction")
	for c in cases:
		var g=c.gates[0][0]
		var door:=Vector3(g[0],g[1],g[2])
		var side:=Vector3(g[3],0.,g[4]).normalized()
		var out:=side.cross(Vector3.UP)
		var eye:Vector3=door+out*2.+Vector3.UP*w.EYE
		scene.cam.look_at_from_position(eye,door)
		w.enter(eye)
		for i in 1200:
			await process_frame
			if i>60 and not scene.get_node("places").waiting_at(door):break
			if i%100==0:OS.delay_msec(3)
		w.foot=door+out*2.
		w.refresh()
		for i in 3:await physics_frame
		var clearance:=minf(.2,g[5]*.5-.23)
		for dx in [0.,-clearance,clearance]:
			var previous:=door.y
			var distance:=0.
			var point:=door
			var reason:="clear_5m"
			for j in 101:
				distance=j*.05
				point=door+side*dx+out*distance
				point.y=previous
				point.y=w.ground(point)
				if absf(point.y-previous)>w.STEP+.002:
					reason="down" if point.y<previous else "up"
					break
				if w.barrier(point):
					reason="obstacle"
					break
				if j<100:previous=point.y
			file.store_csv_line(PackedStringArray([c.slug,c.id,dx,door.x,door.z,door.y,distance,point.x,point.z,point.y,point.y-previous,reason]))
		file.flush()
		w.leave()
		await process_frame
	file.close()
	scene.queue_free()
	for i in 5:await process_frame
	quit()
