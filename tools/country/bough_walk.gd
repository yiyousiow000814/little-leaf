extends SceneTree

func _initialize():
	call_deferred("run")

func run():
	var world = preload("res://terrain/world.tscn").instantiate()
	world.manual=true
	root.add_child(world)
	world.set_process(false)
	var tree=world.get_node("elder")
	var entries=JSON.parse_string(FileAccess.get_file_as_string("res://terrain/elder/entries.json"))
	for row in entries:
		var center=Vector3(row[1][0],row[1][1],row[1][2])
		var dir:=Vector3.BACK.rotated(Vector3.UP,row[2])
		world.cam.position=center-dir*.61+Vector3.UP*1.51
		world.update_lod(true)
		for i in 2:await physics_frame
		world.walk.enter(world.cam.position)
		tree.thresholds.follow(world.cam.position,1.,1.)
		for i in 2:await physics_frame
		print("Enter ",row[0]," start ",world.walk.foot-center)
		if absf(world.walk.foot.y-center.y)<.2:
			for sign in [1.,-1.]:
				world.walk.motion=Vector3.ZERO
				for i in 60:
					world.walk.move(1./60.,dir*1.25*sign)
					if i%20==0:await physics_frame
				print("End ",row[0]," delta ",snappedf((world.walk.foot-center).dot(dir),.001)," height ",snappedf(world.walk.foot.y-center.y,.001))
		world.walk.leave()
	world.queue_free()
	for i in 4:await process_frame
	quit()
