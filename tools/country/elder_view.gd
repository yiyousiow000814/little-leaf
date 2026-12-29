extends SceneTree
func _initialize():
	call_deferred("run")
func run():
	var folder := OS.get_environment("CAFE_OUT")
	DirAccess.make_dir_recursive_absolute(folder)
	var world = load("res://terrain/world.tscn").instantiate()
	world.manual = true
	root.add_child(world)
	world.set_process(false)
	var shots := {
		"sea":[Vector3(4870,850,6510),Vector3(2970,880,3870)],
		"stream":[Vector3(3110,162,4171),Vector3(3058,167,4054)],
		"fall":[Vector3(3088,108,4110),Vector3(3060,117,4078)],
		"nightfall":[Vector3(3090,128,4152),Vector3(3058,145,4067)],
		"arch":[Vector3(2948.85,93.82,3937.75),Vector3(2922,93,3924)],
		"nightarch":[Vector3(2747.75,85.91,3912.73),Vector3(2741,86,3932)],
		"grove":[Vector3(3300,176,4370),Vector3(3020,238,3990)],
		"spring":[Vector3(3136,210,4210),Vector3(3058,178,4057)],
		"source":[Vector3(3064,214,4112),Vector3(3045,234,4030)]
	}
	if OS.get_environment("ELDER_SHOT"):
		shots.clear()
		for s in JSON.parse_string(OS.get_environment("ELDER_SHOT")):
			shots[s[0]]=[Vector3(s[1],s[2],s[3]),Vector3(s[4],s[5],s[6])]
	for key in shots:
		world.cam.look_at_from_position(shots[key][0],shots[key][1],Vector3.UP)
		world.cam.near=.047
		world.sky.hour=21.0 if key.begins_with("night") else 10.0
		world.update_lod(true)
		print(world.cam.position, " bed ",world.height_at(world.cam.position.x,world.cam.position.z), " water ",world.height_at(world.cam.position.x,world.cam.position.z,true))
		if key in ["arch","nightarch"]:world.get_node("elder").walk(shots[key][0])
		for i in 135:
			world.atmosphere(4. if not key.begins_with("night") else 19.)
			world.update_lod()
			await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_jpg(folder.path_join(key+".jpg"),.94)
		print("saved ",key)
	var tree=world.get_node("elder")
	tree.focus(Vector3(21500,260,5000))
	assert(tree.models.is_empty() and tree.barriers.is_empty() and tree.spring==null)
	tree.focus(Vector3(2950,94,3937))
	tree.walk(Vector3(2950,94,3937))
	print("Reloaded ",tree.models.size()," shells and ",tree.barriers.size()," local collision groups")
	assert(tree.barriers.size()>0 and tree.models.size()==2)
	world.queue_free()
	for i in 3:await process_frame
	quit()
