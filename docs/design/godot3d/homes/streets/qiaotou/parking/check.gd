extends SceneTree
## At each tread's lowest line, sample the parking surface both sides of
## contact. Never probe directly through a tire, even in a merged mesh.
func _initialize():call_deferred("run")

func run():
	var dir:=OS.get_environment("CAFE_OUT")
	var cases=JSON.parse_string(FileAccess.get_file_as_string(dir.path_join("wheels.json")))
	var game=preload("res://terrain/world.tscn").instantiate()
	game.manual=true
	root.add_child(game)
	game.set_process(false)
	var places=game.get_node("places")
	var walker=game.walk
	var out=FileAccess.open(dir.path_join("contact.csv"),FileAccess.WRITE)
	out.store_line("house,tyre,x,z,rubber_y,back_sample,front_sample,discrepancy_mm")
	for item in cases:
		var c=Vector3(item.pad[0],item.pad[1],item.pad[2])
		walker.enter(c+Vector3.UP*walker.EYE)
		for j in 4000:
			await process_frame
			if j<10:continue
			var ready=true
			for key in places.wanted:
				if key>=0 and places.cells[key][1]!=3 and not places.active.has(key) and places.cells[key][0].grow(20.).has_point(c):ready=false
			if ready:break
			assert(j<3999)
			if j%100==0:OS.delay_msec(4)
		walker.foot=c
		walker.refresh()
		for j in 3:await physics_frame
		var k=0
		var step=Vector3(item.axis[0],0.,item.axis[1])*.13
		for r in item.wheels:
			var p=Vector3(r[0],r[1],r[2])
			var back=sample(game,p-step)
			var front=sample(game,p+step)
			var delta=1000.*(p.y-(back+front)/2.)
			out.store_line("%d,%d,%.5f,%.5f,%.6f,%.6f,%.6f,%.4f"%[item.house,k,p.x,p.z,p.y,back,front,delta])
			assert(absf(delta)<.1)
			k+=1
		out.flush()
		walker.leave()
		await process_frame
	out.close()
	game.queue_free()
	for n in 5:await process_frame
	quit()

func sample(game,p:Vector3):
	var query=PhysicsRayQueryParameters3D.create(p+Vector3.UP*.015,p-Vector3.UP*.12,8)
	var hit=game.get_world_3d().direct_space_state.intersect_ray(query)
	assert(hit and hit.normal.y>.98)
	return hit.position.y
