extends SceneTree
## Run in an isolated #740 3-house project, not the shipped map.
func _initialize():
	run.call_deferred()

func house(path:String,where:Vector3,yaw:float):
	var n=load("res://"+path+"/"+path+".tscn").instantiate()
	n.position=where
	n.rotation_degrees.y=yaw
	root.add_child(n)
	return n

func run():
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps=0
	var world=WorldEnvironment.new()
	var env=Environment.new()
	env.background_mode=Environment.BG_COLOR
	env.background_color=Color("abcfe9")
	env.adjustment_enabled=true
	env.tonemap_mode=Environment.TONE_MAPPER_ACES
	env.tonemap_exposure=.725
	env.ssao_enabled=false
	world.environment=env
	root.add_child(world)
	var sun=DirectionalLight3D.new()
	sun.rotation_degrees=Vector3(-55,40,0)
	sun.shadow_enabled=true
	sun.shadow_normal_bias=1.6
	root.add_child(sun)
	var cam=Camera3D.new()
	cam.near=.05
	cam.fov=68.
	root.add_child(cam)
	var slope=house("slope_homes",Vector3(7302.87,63.5,8640.87),154.58)
	var sample=house("house_11082",Vector3(7287.26,64.20,8528.13),231.34)
	var rooms=load("res://rooms/place_rooms.gd").new()
	rooms.put(slope,sample)
	rooms.set_time("白天")
	rooms.set_tonemap(.725,true)
	for id in rooms.OUTER:rooms.set_open(id,true,.01)
	for id in rooms.inside:
		for door in rooms.inside[id].plan.doors:rooms.set_door(id,door,true,.01)
	await create_timer(.8).timeout
	print("GPU ",RenderingServer.get_video_adapter_name()," ",root.size," vsync ",DisplayServer.window_get_vsync_mode())
	var review="--preview" in OS.get_cmdline_user_args()
	var data={}
	for view in [["11051","S1",-4.9,1.5,1.8,3.2],["11082","R2",2.15,1.15,4.15,3.2],["11084","T1",0.,1.7,5.,2.]]:
		var h=rooms.inside[view[0]]
		print("OPEN ",view[0]," ",h.open)
		if h.open.values().has(false):
			quit(1)
			return
		var pos=h.to_global(Vector3(view[2],1.54,-view[3]))
		cam.look_at_from_position(pos,h.to_global(Vector3(view[4],1.21,-view[5])))
		await create_timer(2.5).timeout
		await RenderingServer.frame_post_draw
		print("VIEW ",view[0],pos," ",cam.get_viewport().get_visible_rect()," focus ",root.has_focus())
		root.get_texture().get_image().save_jpg("res://"+view[0]+".jpg",.98)
		if review:continue
		await create_timer(1.).timeout
		var raw:=PackedInt32Array()
		var begin:=Time.get_ticks_usec()
		var last:=begin
		while last-begin<60000000:
			await RenderingServer.frame_post_draw
			var stamp=Time.get_ticks_usec()
			raw.append(stamp-last)
			last=stamp
		data[view[0]]=raw
		var worst:=0
		for us in raw:worst=maxi(worst,us)
		print("RESULT ",view[0]," frames ",raw.size()," elapsed ",last-begin," avg ",1e6*raw.size()/(last-begin)," min ",1e6/worst," worst_us ",worst," focus ",root.has_focus())
	for id in data:
		var out=FileAccess.open("res://"+id+".us",FileAccess.WRITE)
		out.store_buffer(data[id].to_byte_array())
		out.close()
	quit()