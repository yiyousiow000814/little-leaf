extends SceneTree
func _initialize():call_deferred("run")
func run():
	var dir=get_script().resource_path.get_base_dir()
	var views=JSON.parse_string(FileAccess.get_file_as_string(dir.path_join("walk.json")))
	root.size=Vector2i(480,300)
	var world=preload("res://terrain/world.tscn").instantiate()
	world.manual=true
	root.add_child(world)
	world.set_process(false)
	world.sky.rate=0.
	world.sky.hour=12.6
	var cam=world.cam
	cam.near=.041
	var failures=0
	var first=true
	for key in views:
		world.sky.hour = 14.2
		var row=views[key]
		var eye=Vector3(row[0],row[1],row[2])
		var target=Vector3(row[3],row[4],row[5])
		if key.ends_with("0"):root.size=Vector2i(384,240)
		cam.fov=row[6]
		print("VIEW ",cam.keep_aspect," ",cam.fov)
		cam.look_at_from_position(eye,target)
		world.atmosphere(1.)
		world.update_lod(true)
		world.walk.foot=eye-Vector3.UP*1.7
		for j in ((100 if first else 60) if key.ends_with("0") else 7):
			if j%6==0:world.update_lod()
			await process_frame
		var places=world.get_node("places")
		for k in 470:
			if k%25==0:places.focus(eye)
			var pending=0
			for item in places.wanted:
				if not places.active.has(item) and not (item>=0 and places.active.has(~item)):pending+=1
			if pending==0 or k==469:
				print("PENDING ",key," ",pending," +",k)
				break
			await process_frame
		first=false
		var walk=world.walk
		walk.foot=eye
		walk.refresh()
		await physics_frame
		await physics_frame
		var track=Vector3(target.x-eye.x,0,target.z-eye.z)
		var count=ceili(track.length()/.125)
		var passed=true
		for j in count:
			if j%24==0:
				walk.refresh()
				await physics_frame
			if not walk.advance(track/count):
				var hits=world.get_world_3d().direct_space_state.intersect_shape(walk.probe,5)
				for hit in hits:
					var obj=hit.collider.get_parent()
					var ix=places.active.find_key(obj.get_parent())
					print("BLOCK ",key," ",hit.collider.get_path()," ",obj.get_aabb() if obj is MeshInstance3D else ""," ",places.cells[ix] if ix!=null else "")
				print("LEVEL ",key," ",walk.ground(walk.foot+track/count))
				passed=false
				break
		if not passed or absf(walk.foot.y-target.y)>.05:failures+=1
		print("WALK ",key," ",passed," end ",walk.foot," wanted ",target)
		walk.leave()
	world.queue_free()
	for i in 4:await process_frame
	quit(1 if failures else 0)
