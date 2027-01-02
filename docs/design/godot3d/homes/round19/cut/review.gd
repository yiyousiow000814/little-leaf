extends SceneTree
## Southern road 2570. Fixed pre/post angles.
var out := OS.get_environment("CUT_19")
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
	world.sky.hour=10.7
	world.sky.rain=0.
	world.sky.target_rain=0.
	world.cam.near=.047
	world.cam.fov=66.
	var places=world.get_node("places")
	for shot in [
		["Bridge",Vector3(6381.0,64.9,10583.2),Vector3(6368,61.9,10608)],
		["East",Vector3(6351,59.1,10633.6),Vector3(6375,64.,10608)],
		["Wall",Vector3(6369,62.7,10610),Vector3(6375,63.4,10611)],
		["Side",Vector3(6340,78,10599),Vector3(6368,62.1,10609)],
		["High",Vector3(6342,109,10596),Vector3(6365,62,10612)],
		["Gap",Vector3(6364,67.5,10581),Vector3(6371,62.5,10585)],
		["Walk",Vector3(6365,63.45,10596),Vector3(6371,62.8,10585)]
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
				if i>=59 and places.active.size()>=places.wanted.size() and world.cover.tufts.settled():break
		for i in 20:await RenderingServer.frame_post_draw
		var frame=root.get_texture().get_image()
		print(shot[0]," ",shot[1]," ",world.sky.hour," ",places.active.size(),"/",places.wanted.size()," ",frame.get_size()," ",RenderingServer.get_current_rendering_method())
		if frame.save_png(out.path_join(shot[0]+".png"))!=OK:
			quit(1)
			return
	quit()
