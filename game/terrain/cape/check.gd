extends SceneTree
## Exercise the live loader and the world camera; no separate preview lighting.
func _initialize():
	call_deferred("capture" if OS.get_cmdline_user_args().has("--capture") else "run")

func run():
	var layer = preload("res://terrain/cape/main.gd").new()
	root.add_child(layer)
	assert(layer.anchors.size() == 92 and layer.streams.size() == 92)
	var eye = Vector3(4265,14,11736)
	layer.focus(eye)
	await process_frame
	await process_frame
	layer.focus(Vector3.ZERO)
	layer.focus(eye)
	for i in 1000:
		await process_frame
		if layer.tasks.is_empty() and layer.pending.is_empty():
			break
	if layer.active.size() != 92:
		push_error("Incomplete cape stream")
		quit(1)
		return
	var count := 0
	for key in layer.active:
		var shell = layer.active[key]
		var nodes = [shell] + shell.find_children("*","MeshInstance3D",true,false)
		for node in nodes:
			for i in node.mesh.get_surface_count():
				count += node.mesh.surface_get_array_len(i) / 3
	layer.focus(Vector3.ZERO)
	await process_frame
	assert(layer.active.is_empty() and layer.wanted.is_empty())
	print("Cape 92 exteriors, ",count," triangles, unload OK")
	quit()

func capture():
	var folder = OS.get_environment("CAPE_OUT")
	if not DirAccess.dir_exists_absolute(folder):
		push_error("Set CAPE_OUT to the screenshot directory")
		quit(1)
		return
	var world = load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.set_process(false)
	var layer = world.get_node("cape")
	var shots = [
		["overview",Vector3(4375.,101.,11858.),Vector3(4260.,7.,11719.)]
	]
	for spec in [
		["12166",12,6,4], ["12178",11,4,-3], ["12168",10,6,4], ["12169",11,5,3],
		["12187",8,3,2], ["12218",10,4,4], ["12177",10,4,-4], ["12194",12,5,-4],
		["2021",9,8,18], ["2166",18,8,4], ["2299",18,6,6], ["2308",18,7,7],
		["2467",14,7,5], ["12183",13,5,4], ["12186",12,5,4], ["17246",6,3,-2], ["17255",7,3,2],
	]:
		var a = layer.anchors[spec[0]]
		var base = Vector3(a[0],a[1],a[2])
		var right = Vector3(cos(a[5]),0,sin(a[5]))
		var street = Vector3(-right.z,0,right.x)
		shots.append([spec[0],base+street*spec[1]+right*spec[3]+Vector3.UP*spec[2],base+Vector3.UP*2.-street*1.])
	for shot in shots:
		world.cam.look_at_from_position(shot[1],shot[2])
		world.cam.near = .12
		world.cam.fov = 54.
		world.update_lod(true)
		world.atmosphere(5.)
		for i in 400:
			await process_frame
			if i >= 14 and layer.active.size() == 92:
				break
		if layer.active.size() != 92:
			quit(1)
			return
		await RenderingServer.frame_post_draw
		var path = folder.path_join(shot[0]+".jpg")
		if root.get_texture().get_image().save_jpg(path,.94) != OK:
			quit(1)
			return
		print("Saved ",shot[0])
	world.queue_free()
	await process_frame
	await process_frame
	quit()
