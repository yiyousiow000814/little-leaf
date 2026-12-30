extends SceneTree

func _initialize():
	run.call_deferred()

func run():
	var world=load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.set_process(false)
	world.manual=true
	# Drop the runtime-only chart 53 correction for a repeatable pre-survey.
	world.load_foundations()
	var data=JSON.parse_string(FileAccess.get_file_as_string("res://terrain/trainbridges/rescue.json"))
	for row in data:
		if int(row[0])!=53:continue
		var m=row[1].size()/2
		var mid=row[1][m]
		world.walk.enter(Vector3(mid[0],mid[2]+1.51,mid[1]))
		for i in 12:await process_frame
		var file=FileAccess.open(OS.get_environment("RESCUE_QA")+"/%d.csv"%int(row[0]),FileAccess.WRITE)
		file.store_line("x,z,alt,delta")
		for key in world.loaded:
			var lift=world.loaded[key]
			if lift==null:continue
			var tile=world.tiles[key]
			var dx=int(tile.position.x)
			var dz=int(tile.position.z)
			for x in range(maxi(dx,int(mid[0])-80),mini(dx+768,int(mid[0])+80)):
				for z in range(maxi(dz,int(mid[1])-80),mini(dz+768,int(mid[1])+80)):
					file.store_line("%d,%d,%.5f,%.6f"%[x,z,world.height_at(x,z),lift.get_pixel(x-dx,z-dz).r])
		file.close()
		world.walk.leave()
	quit()
