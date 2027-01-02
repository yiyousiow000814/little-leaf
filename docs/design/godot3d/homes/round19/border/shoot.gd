extends SceneTree
var out := OS.get_environment("CAFE_OUT")
func _initialize():
	call_deferred("run")

func run():
	if out.is_empty() or DirAccess.make_dir_recursive_absolute(out)!=OK:
		quit(1)
		return
	seed(765)
	var world=load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.set_process(false)
	world.manual=true
	world.sky.rate=0.
	world.sky.hour=12.
	world.sky.rain=0.
	world.sky.target_rain=0.
	world.cam.near=.047
	world.cam.fov=66.
	var places=world.get_node("places")
	for shot in [
		["barley-2195",Vector3(27095.935,22.650,9251.694),Vector3(27093.2402,22.1,9248.8437)],
		["barley-13753",Vector3(27071.625,39.550,9519.450),Vector3(27072.4652,39.0,9515.6183)],
		["cedar-2395",Vector3(26208.398,23.050,12513.903),Vector3(26207.66,22.5,12510.05)],
		["cedar-2197",Vector3(26313.272,24.450,12511.680),Vector3(26312.26,23.900000000000002,12507.89)],
		["persimmon-13692",Vector3(25802.083,27.450,6710.377),Vector3(25803.4285,26.900000000000002,6706.692)],
		["onsen-238",Vector3(22781.614,42.290,7002.635),Vector3(22779.806,42.54,6999.1545)],
		["onsen-231",Vector3(23139.713,40.600,6874.424),Vector3(23138.4084,40.85,6870.7249)]
	]:
		world.cam.look_at_from_position(shot[1],shot[2])
		world.sky.advance(0.)
		world.update_lod(true)
		for i in 900:
			world.atmosphere(2.)
			world.update_lod()
			await process_frame
			if i%15==14:
				places.focus(world.cam.position)
				if i>=89 and places.active.size()>=places.wanted.size() and world.cover.tufts.settled():break
		for i in 20:await RenderingServer.frame_post_draw
		var frame=root.get_texture().get_image()
		print(shot[0]," ",shot[1]," ",world.sky.hour," ",places.active.size(),"/",places.wanted.size()," ",frame.get_size()," ",RenderingServer.get_current_rendering_method())
		if frame.save_png(out.path_join(shot[0]+".png"))!=OK:
			quit(1)
			return
	quit()
