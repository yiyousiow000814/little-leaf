extends SceneTree

# Optional standalone audit. Use the in-game world camera and lighting.
func _initialize():
	run.call_deferred()

func vector(p):
	return Vector3(p[0],p[1],p[2])

func run():
	var scene = load("res://terrain/world.tscn").instantiate()
	root.add_child(scene)
	scene.set_process(false)
	var dir := OS.get_environment("CAFE_OUT")
	assert(not dir.is_empty())
	DirAccess.make_dir_recursive_absolute(dir)
	var shots = JSON.parse_string(FileAccess.get_file_as_string("res://terrain/trainbridges/index.json")).shots
	var layers = []
	for folder in ["trainbridges","rails"]:
		var script = "res://terrain/"+folder+"/main.gd"
		if not FileAccess.file_exists(script):
			continue
		var layer = null
		for child in scene.get_children():
			if child.get_script() != null and child.get_script().resource_path == script:
				layer = child
		if layer == null:
			layer = load(script).new()
			scene.add_child(layer)
		layers.append(layer)
	var visited := {}
	var bridges = layers[0]
	for j in bridges.pages.size():
		if visited.has(j*2+1):
			continue
		bridges.focus(bridges.centers[j])
		for page in bridges.active:
			visited[page] = true
		if j%8==0:await process_frame
	var expected = bridges.pages.size()
	for page in bridges.pages:
		if page[4]!=null:expected+=1
	assert(visited.size()==expected)
	bridges.focus(Vector3(-10000,0,-10000))
	assert(bridges.active.is_empty())
	print("Bridge batches validated ",visited.size())
	# Short station spans otherwise put the inspection camera inside
	# the waiting hall. Look back at the abutment and the underpass too.
	shots["铁111_1"][0] = [11365,261,3353]
	shots["铁111_1"][1] = [11372,255,3335]
	shots["铁77_1"][0] = [8091,64,8326]
	shots["铁77_1"][1] = [8102,57,8305]
	shots["铁66_1"][0] = [8149,54.18,8269]
	shots["铁66_1"][1] = [8134,55.25,8280]
	var changed := ["60_10","66_1","77_1","109_61","110_6","111_1"]
	var views := changed if "--updates" in OS.get_cmdline_user_args() else changed+["2_9","3_8","13_33","20_12","44_3","47_12","70_11","70_12","92_11","96_11","104_8","105_11"]
	for id in views:
		var pose = shots["铁"+id]
		for side in [0,2]:
			var eye = vector(pose[side])
			scene.cam.look_at_from_position(eye,vector(pose[side+1]))
			scene.cam.fov = 64.0
			scene.cam.near = .09
			scene.update_lod(true)
			for layer in layers:
				layer.focus(eye)
			for k in 96:
				scene.update_lod()
				scene.atmosphere(5.)
				await process_frame
				var places=scene.get_node("places")
				if k>=24 and places.active.size()==places.wanted.size() and scene.cover.tufts.settled():break
			for k in 5:await RenderingServer.frame_post_draw
			var name = id+("Window" if side else "Outside")+".jpg"
			var err = root.get_texture().get_image().save_jpg(dir.path_join(name),.965)
			print(name," ",err)
	layers.clear()
	scene.queue_free()
	for i in 6:await process_frame
	quit()
