extends SceneTree
## Replay a single street's eye-level review, without changing scene lighting.
func _initialize():call_deferred("run")

func run():
	var out=OS.get_environment("STATION_QA")
	if out.is_empty() or not OS.get_cmdline_user_args().has("--sakura-stop"):
		push_error("Set STATION_QA and pass -- --sakura-stop")
		quit(2)
		return
	DirAccess.make_dir_recursive_absolute(out)
	var views={"sign":[21463.,48.25,13109.,21460.,48.3,13113.1,48,13.,205,36],"lamp":[21467.,48.44,13109.,21476.,48.,13113.,57,21.,0,0],"stair":[21480.,48.,13099.9,21489.,50.,13099.9,55,13.,205,36],"hall":[21448.,48.4,13103.,21448.,48.,13096.,56,14.,205,36],"whole":[21501,56.83,13140,21462,43.5,13100,53.7,14.6,215,42],"close":[21399.5,48.13,13110.6,21446,47.3,13108.6,49.4,15.,205,36],"night":[21418,48.8,13112.,21452.,46.,13108.,58.,21.,0,0]}
	var world=preload("res://terrain/world.tscn").instantiate()
	world.manual=true
	root.add_child(world)
	world.set_process(false)
	world.sky.rate=0.
	var cam=world.cam
	cam.near=.041
	var first=true
	for key in views:
		var row=views[key]
		world.sky.hour=float(row[7])
		cam.fov=float(row[6])
		cam.look_at_from_position(Vector3(row[0],row[1],row[2]),Vector3(row[3],row[4],row[5]))
		world.update_lod(true)
		for j in (180 if first else 66):
			if j%10==0:world.update_lod()
			await process_frame
			if row[9]>0:
				var az=deg_to_rad(row[8])
				var ray=Vector3(sin(az),tan(deg_to_rad(row[9])),-cos(az))
				world.sky.sun.look_at(world.sky.sun.global_position-ray,Vector3.UP)

		first=false
		if DisplayServer.get_name()=="headless":continue
		await RenderingServer.frame_post_draw
		var subject=root.find_child("Interior_"+key.get_slice("-",0),true,false)
		print(key," ",cam.position," ",subject.get_meta("decor","base") if subject else "street")
		var error=root.get_texture().get_image().save_jpg(out.path_join(key+".jpg"),.967)
		if error:quit(2);return
	var passed=await run_walk(world)
	world.queue_free()
	for i in 6:await process_frame
	quit(0 if passed else 1)

func run_walk(world):
	var walk=world.walk
	walk.foot=Vector3(21448,46.5,13096.9)
	var steps=0
	for dest in [Vector3(21448,0,13102.55),Vector3(21481.9,0,13102.55),Vector3(21481.9,0,13099.8),Vector3(21494.8,0,13099.8),Vector3(21494.8,0,13112.2),Vector3(21481.7,0,13112.2),Vector3(21481.7,0,13109.4)]:
		walk.refresh()
		await physics_frame
		await physics_frame
		var start=walk.foot
		var count=ceili(((dest-start)*Vector3(1,0,1)).length()/.071)
		for j in count:
			var delta=(start.lerp(dest,(j+1.)/count)-walk.foot)*Vector3(1,0,1)
			if not walk.advance(delta):
				print("BLOCK ",walk.foot," next ",walk.ground(walk.foot+delta))
				for h in world.get_world_3d().direct_space_state.intersect_shape(walk.probe,3):print(h.collider.get_path())
				return false
			steps+=1
		print("leg ",walk.foot," ",steps)
	print("walk complete ",steps)
	for point in [Vector3(21440.,46.9,13113.53),Vector3(21494.8,51.89,13113.20),Vector3(21493.03,51.89,13106.)]:
		if not walk.barrier(point):
			print("missing barrier ",point)
			return false
	return true
