extends SceneTree
var world
var elder
var clock:=0.
var output=OS.get_environment("CAFE_OUT")
var failed:=0
var log:FileAccess

func _initialize():run.call_deferred()

func frame():
	clock+=.016
	world.atmosphere(clock)
	world.update_lod()
	await RenderingServer.frame_post_draw

func sample(id:String,poses:Array,photo:bool):
	var a:Vector3=poses[0]
	var b:Vector3=poses[1]
	var c:Vector3=poses[2]
	world.cam.transform=Transform3D(Basis.IDENTITY,a).looking_at(b,Vector3.UP)
	world.update_lod(true)
	var started=Time.get_ticks_msec()
	for i in 700:
		await frame()
		if i>30 and elder.boughs and elder.boughs.visible and elder.boughs.remaining==0:break
	if not elder.boughs or not elder.boughs.visible or elder.boughs.remaining!=0:
		failed+=1
		print("Not settled ",id)
		return
	print("Ready ",id," ",Time.get_ticks_msec()-started)
	for state in ["day","dusk","night"] if photo else ["day","night"]:
		world.sky.hour={"day":14.,"dusk":18.6,"night":22.}[state]
		world.cam.transform=Transform3D(Basis.IDENTITY,a).looking_at(b,Vector3.UP)
		for i in 16:await frame()
		if photo:
			assert(root.get_texture().get_image().save_jpg(output+"/"+id+"-"+state+".jpg",.95)==OK)
			continue
		var ticks=Time.get_ticks_usec()
		var rows=[]
		for i in 161:
			world.cam.transform=Transform3D(Basis.IDENTITY,a.lerp(c,i/160.)).looking_at(b,Vector3.UP)
			await frame()
			var now=Time.get_ticks_usec()
			rows.append([id,state,i,now-ticks,int(DisplayServer.window_is_focused()),elder.boughs.remaining,RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)])
			ticks=now
		for row in rows:log.store_csv_line(PackedStringArray(row.map(func(x):return str(x))))
		log.flush()

func run():
	seed(765)
	Engine.max_fps=0
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	world=load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.set_process(false)
	world.manual=true
	world.cam.near=.047
	world.cam.fov=66.
	world.sky.rate=0.
	elder=world.get_node("elder")
	print(RenderingServer.get_video_adapter_name()," ",root.size," ",root.scaling_3d_scale)
	var photo:=OS.get_environment("PHOTO")=="yes"
	if not photo:
		log=FileAccess.open(output+"/walk.csv",FileAccess.WRITE)
		log.store_line("id,weather,i,us,focus,queue,primitives")
	var points={
		"133":[Vector3(2531.417, 800.04, 4368.363),Vector3(2529.808, 799.58, 4366.011),Vector3(2530.395, 800.04, 4366.869)],
		"139":[Vector3(2561.061, 802.56, 4349.423),Vector3(2559.519, 802.1, 4347.027),Vector3(2560.082, 802.56, 4347.901)],
		"160":[Vector3(2519.239, 810.36, 4289.453),Vector3(2520.787, 809.9, 4291.846),Vector3(2520.222, 810.36, 4290.973)],
		"162":[Vector3(3507.549, 696.35, 3852.596),Vector3(3507.686, 695.89, 3849.749),Vector3(3507.636, 696.35, 3850.788)],
		"bridge5":[Vector3(2331.69, 741.34, 4512.97),Vector3(2338.34, 740.85, 4505.14),Vector3(2334.86, 741.39, 4509.33)],
		"bridge15":[Vector3(2638.0, 721.57, 4261.58),Vector3(2630.53, 722.95, 4268.57),Vector3(2634.48, 722.58, 4264.86)],
		"bridge25":[Vector3(3541.05, 632.65, 3830.05),Vector3(3531.06, 632.58, 3832.43),Vector3(3536.39, 632.92, 3831.32)],
		"bridge30":[Vector3(3498.38, 634.78, 3827.27),Vector3(3488.59, 634.94, 3824.13),Vector3(3493.81, 635.16, 3825.68)],
		"way5":[Vector3(3607.7, 674.38, 3846.67),Vector3(3597.58, 672.38, 3847.92),Vector3(3602.94, 674.38, 3847.27)],
		"way15":[Vector3(3802.47, 695.45, 3769.73),Vector3(3812.43, 691.77, 3767.32),Vector3(3807.16, 693.93, 3768.62)]
	}
	for id in points:
		if photo or not id.is_valid_int():await sample(id,points[id],photo)
	if log:log.close()
	world.queue_free()
	for i in 5:await process_frame
	print("FAILED ",failed)
	quit(1 if failed else 0)
