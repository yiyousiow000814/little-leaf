extends SceneTree
func _initialize():call_deferred("run")
func run():
	var dir=OS.get_environment("CAFE_OUT")
	if !dir.is_absolute() or !DirAccess.dir_exists_absolute(dir):
		push_error("Set CAFE_OUT to an existing absolute directory")
		quit(1)
		return
	var views=JSON.parse_string(FileAccess.get_file_as_string(get_script().resource_path.get_base_dir().path_join("bridge/poses.json")))
	root.size=Vector2i(640,400)
	var v=load("res://terrain/sleeper/visit.tscn").instantiate()
	root.add_child(v)
	v.capturing=true
	v.climate.rate=0.
	for key in views:
		var r=views[key]
		var line=int(key.left(1))-1
		var j=int(key.substr(2,1))-1
		if line!=v.train or v.rig.shore.is_empty():v.board(line,true)
		print("start ",v.foot," ",v.heading())
		v.rig.shore.clear()
		for pt in JSON.parse_string(FileAccess.get_file_as_string(get_script().resource_path.get_base_dir().path_join("bridge/rail.json"))):v.rig.shore.append(Vector3(pt[0],pt[1],pt[2]))
		v.rig.refresh(j)
		v.rig.sync()
		var car=v.rig.get_child(j)
		v.eye.fov=r[6]
		v.eye.look_at_from_position(car.to_global(Vector3(r[0],r[1],r[2])),car.to_global(Vector3(r[3],r[4],r[5])))
		v.climate.hour=10.;v.climate.advance(0.);v.world.atmosphere(1.)
		v.world.update_lod(true)
		for k in (150 if key==views.keys()[0] else 34):
			if k%5==0:v.world.update_lod()
			await process_frame
		root.size=Vector2i(1920,1200)
		print(v.eye.position, " ",car.global_transform)
		for k in 12:await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png(dir.path_join("clear.png"))
		for step in range(1,11):
			v.rig.cycle.distance=step*.9
			v.rig.sync()
			v.eye.look_at_from_position(car.to_global(Vector3(r[0],r[1],r[2])),car.to_global(Vector3(r[3],r[4],r[5])))
			for k in 6:await process_frame
			await RenderingServer.frame_post_draw
			root.get_texture().get_image().save_jpg(dir.path_join("pass"+str(step)+".jpg"),.93)
		v.rig.hide()
		var cams={"130":[12863,27,8673,12844,25,8683],"14":[20194,24,7650,20178,17,7661],"138":[9837,107,5081,9867,97,5085],"L8":[23436,48,14243,23450,40,14234]}
		for c in cams:
			var a=cams[c]
			v.eye.look_at_from_position(Vector3(a[0],a[1],a[2]),Vector3(a[3],a[4],a[5]))
			v.eye.fov=56.
			v.world.update_lod(true)
			for k in 90:
				if k%5==0:v.world.update_lod()
				await process_frame
			await RenderingServer.frame_post_draw
			root.get_texture().get_image().save_jpg(dir.path_join(c+".jpg"),.96)
			print("SHOT ",c)
	quit()
