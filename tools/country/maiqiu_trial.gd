extends SceneTree
func _initialize():run.call_deferred()
func run():
	var folder=OS.get_environment("CAFE_OUT")
	var args=OS.get_cmdline_user_args()
	var name=args[0]
	var measure=args.has("time")
	var out=folder+"/"+name
	DirAccess.make_dir_recursive_absolute(out)
	if name!="Market0":
		if not ProjectSettings.load_resource_pack(folder+"/mai.zip",true):quit(2);return
	var w=load("res://terrain/world.tscn").instantiate()
	w.manual=true
	root.add_child(w)
	w.set_process(false)
	w.cam.near=.04
	w.sky.rate=0.
	w.sky.hour=16.
	root.get_node("Quality").use_preset("high",false)
	if args.has("uncapped"):
		Engine.max_fps=0
		DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	print("A08 cap ",Engine.max_fps," vsync ",DisplayServer.window_get_vsync_mode())
	var views={"front":[Vector3(7405.52,73.20,8587.52),Vector3(7405.91,72.90,8596.29)],"street":[Vector3(7401.8,72.14,8589.45),Vector3(7407,72.5,8595.9)]}
	for key in views:
		var v=views[key]
		w.cam.look_at_from_position(v[0],v[1])
		w.cam.fov=60.
		w.walk.foot=v[0]-Vector3.UP*1.7
		w.update_lod(true)
		w.atmosphere(1.)
		for j in (150 if key=="front" else 72):await process_frame
		await RenderingServer.frame_post_draw
		var pic=root.get_texture().get_image()
		print("A08 ",key," ",pic.get_size()," ",w.sky.env.tonemap_exposure)
		pic.save_jpg(out+"/"+key+".jpg",.965)
		if measure:
			for j in 60:await process_frame
			var t0=Time.get_ticks_usec()
			var times=PackedInt64Array()
			var last=t0
			var misses=0
			while last-t0<60000000:
				await RenderingServer.frame_post_draw
				var now=Time.get_ticks_usec()
				times.append(now-last)
				if now-last>16670:misses+=1
				last=now
			print("A08 ",name," ",key," fps ",times.size()*1000000./(last-t0)," slow ",misses,"/",times.size()," worst ",Array(times).max())
			var f=FileAccess.open(out+"/"+key+".csv",FileAccess.WRITE)
			for t in times:f.store_line(str(t))
			f.close()
	w.queue_free()
	await process_frame
	quit()
