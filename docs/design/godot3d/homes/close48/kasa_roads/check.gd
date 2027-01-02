extends SceneTree
func _initialize():call_deferred("run")
func run():
	var folder=get_script().resource_path.get_base_dir()
	var probes=JSON.parse_string(FileAccess.get_file_as_string(folder.path_join("probes.json")))
	var world=preload("res://terrain/world.tscn").instantiate()
	world.manual=true
	root.add_child(world)
	world.set_process(false)
	world.sky.rate=0.
	var failed=0
	for key in probes:
		var row=probes[key]
		var p=Vector3(row[0],row[1],row[2])
		world.walk.enter(p+Vector3.UP*1.62)
		world.walk.foot=p
		for i in 90:
			if i%10==0:world.update_lod()
			await process_frame
		world.walk.refresh()
		await physics_frame
		await physics_frame
		var q=PhysicsRayQueryParameters3D.create(p+Vector3.UP*.04,p-Vector3.UP*.04,8)
		var r=world.get_world_3d().direct_space_state.intersect_ray(q)
		var top=-999. if r.is_empty() else r.position.y
		# Retain the upper marking and report the underlying swept snow independently.
		var omit:Array[RID]=[]
		while not r.is_empty() and r.position.y>p.y+.003:
			omit.append(r.rid)
			q.exclude=omit
			r=world.get_world_3d().direct_space_state.intersect_ray(q)
		var y=-999. if r.is_empty() else r.position.y
		if absf(y-p.y)>.003:failed+=1
		print("KASA ",key,",",p.x,",",p.z,",",row[3],",",p.y,",",top,",",y,",",absf(y-p.y))
	world.queue_free()
	for i in 8:await process_frame
	print("KASA mismatches ",failed)
	quit(failed)
