extends SceneTree
func _initialize():call_deferred("run")
func run():
	var dir=OS.get_environment("CAFE_OUT")
	if !dir.is_absolute() or !DirAccess.dir_exists_absolute(dir):
		push_error("Set CAFE_OUT to an existing absolute directory")
		quit(1)
		return
	var views=JSON.parse_string(FileAccess.get_file_as_string(get_script().resource_path.get_base_dir().path_join("poses.json")))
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
		v.rig.refresh(j)
		v.rig.sync()
		var car=v.rig.get_child(j)
		v.eye.fov=r[6]
		v.eye.look_at_from_position(car.to_global(Vector3(r[0],r[1],r[2])),car.to_global(Vector3(r[3],r[4],r[5])))
		v.world.atmosphere(1.)
		v.world.update_lod(true)
		for k in (150 if key==views.keys()[0] else 34):
			if k%5==0:v.world.update_lod()
			await process_frame
		root.size=Vector2i(960,600)
		for step in [0,18,37,56,74]:
			v.rig.cycle.distance=step
			v.rig.sync()
			v.eye.look_at_from_position(car.to_global(Vector3(r[0],r[1],r[2])),car.to_global(Vector3(r[3],r[4],r[5])))
			v.climate.hour=(9.75 if line==0 else 20.5) if step==74 else (17.55 if line==0 else 15.98)
			v.climate.advance(0.)
			v.world.update_lod()
			for k in 9:await process_frame
			await RenderingServer.frame_post_draw
			root.get_texture().get_image().save_jpg(dir.path_join(key+"-"+str(step)+".jpg"),.94)
		print("ROUTE ",key)
	quit()
