extends SceneTree
func _initialize():call_deferred("run")
func run():
	var dir=OS.get_environment("CAFE_OUT")
	var poses=JSON.parse_string(FileAccess.get_file_as_string(dir.path_join("poses.json")))
	var world=preload("res://terrain/world.tscn").instantiate()
	world.manual=true
	root.add_child(world)
	world.set_process(false)
	world.sky.rate=0.
	world.sky.hour=14.5
	var cam=world.cam
	cam.near=.041
	var route=[]
	for key in poses:
		if key.ends_with("-porch") or key.begins_with("road-"):
			var v=poses[key]
			route.append(v)
	var detail=int(world.get_node("places").craft.material.get_shader_parameter("detail"))
	var samples=PackedInt64Array()
	var stamp=0
	var lines=["frame,camera,us"]
	for i in route.size():
		var v=route[i]
		cam.fov=v[6]
		cam.look_at_from_position(Vector3(v[0],v[1],v[2]),Vector3(v[3],v[4],v[5]))
		world.update_lod(true)
		if i==0:
			for j in 180:
				world.update_lod()
				await process_frame
			stamp=Time.get_ticks_usec()
		for j in 64:
			cam.rotate_y(.0009)
			world.update_lod()
			await process_frame
			var now=Time.get_ticks_usec()
			samples.push_back(now-stamp)
			lines.append("%d,%d,%d"%[samples.size(),i,now-stamp])
			stamp=now
	var f=FileAccess.open(dir.path_join("frames-%d.csv"%detail),FileAccess.WRITE)
	f.store_string("\n".join(lines)+"\n")
	f.close()
	samples.sort()
	var total=0.
	for x in samples:total+=x
	print("STREET ",[detail,root.get_visible_rect().size,route.size(),samples.size(),1e6*samples.size()/total,samples[floori(samples.size()*.99)]*.001,samples[-1]*.001])
	world.queue_free()
	for i in 8:await process_frame
	quit()
