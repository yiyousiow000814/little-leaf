extends SceneTree
## B19. Sample the running world at 10560 and inspect actual materials in each bank.
## Use --path game --disable-vsync --script ../tools/country/lamp_night.gd -- <out> [v4]
func _initialize():
	run.call_deferred()

func run():
	var args=OS.get_cmdline_user_args()
	var verify=args.has("v4")
	var out=args[0]
	DirAccess.make_dir_recursive_absolute(out)
	root.size=Vector2i(1200,675)
	var world=preload("res://terrain/world.tscn").instantiate()
	world.manual=true
	root.add_child(world)
	world.set_process(false)
	world.sky.rate=0.
	world.sky.hour=21.
	world.cam.near=.041
	var lamps=world.sky.world_lamps
	var error=0
	for key in lamps.models._fixtures:
		for far in [false,true]:
			var mesh=lamps.models.mesh(key,far)
			for i in mesh.get_surface_count():
				var mat=mesh.surface_get_material(i)
				if not mat is ShaderMaterial or not mat.shader.resource_path.ends_with("v3/light.gdshader"):continue
				var part=mesh.surface_get_name(i)
				var place=key.get_slice("_",0)
				var soft=(part=="光_芯" and place in ["小村子","樱花小镇","热带岛屿"]) or (part=="光_槽" and place=="雾泉乡") or (part in ["光_白","光_背"] and place=="星川")
				var melt=mat.get_shader_parameter("melt")
				if verify and (melt!=null and melt>0.)!=soft:
					print("BAD ",key,part,melt)
					error+=1
	for uid in [10560,834,963]:
		var row=lamps.styles[uid]
		var at={10560:Vector2(9138.33,6922.46),834:Vector2(8883.33,7043.61),963:Vector2(9139.30,6940.70)}[uid]
		var count=0
		for i in lamps.feet.size():
			var foot=lamps.feet[i]
			if Vector2(foot.x,foot.z).distance_to(at)>.02:continue
			count+=1
			var spec=lamps.photometry[i]
			print("post ",uid," ",row[0]," ",spec)
			if verify and (not is_equal_approx(spec[1],12.) or not is_equal_approx(spec[2],10.9) or spec[0]!=Color("ffc258") or lamps.wall_axes.has(i)):
				error+=1
		if count!=1 or row[0]!=("小叶镇_大街_低" if uid==963 else "小叶镇_大街_高"):error+=1
	var quality=root.get_node("Quality")
	for level in ["high","low"]:
		quality.use_preset(level,false)
		world.cam.fov=55
		world.cam.look_at_from_position(Vector3(9143.166,78.0928,6927.557),Vector3(9138.438,79.5038,6922.396))
		world.walk.foot=world.cam.position-Vector3.UP*1.7
		world.atmosphere(1.)
		world.update_lod(true)
		for i in 90:
			if i%5==0:world.update_lod()
			await process_frame
		await RenderingServer.frame_post_draw
		var a=Time.get_ticks_usec()
		var start=a
		var times=[]
		while a-start<5000000:
			world.update_lod()
			await RenderingServer.frame_post_draw
			var b=Time.get_ticks_usec()
			times.append(b-a)
			a=b
		times.sort()
		print("frame ",level," ",quality.preset()," ",times.size()," fps ",snappedf(times.size()*1000000./(a-start),.01)," p95_ms ",times[int(times.size()*.95)]*.001," max_ms ",times[-1]*.001)
		root.get_texture().get_image().save_jpg(out.path_join(level+".jpg"),.97)
		if level=="low":
			world.sky.rain=.84
			world.atmosphere(1.)
			for i in 20:await process_frame
			await RenderingServer.frame_post_draw
			root.get_texture().get_image().save_jpg(out.path_join("rain.jpg"),.97)
	print("failures ",error)
	world.queue_free()
	await process_frame
	quit(error)
