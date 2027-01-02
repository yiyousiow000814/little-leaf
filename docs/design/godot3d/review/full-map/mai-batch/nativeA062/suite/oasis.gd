extends SceneTree
# Run outside res://. Do not change the production clock, doors or camera code.
var world
var dst
var live=false
var t=0.
func _initialize():run.call_deferred()
func tick(delta):
	if live:
		t+=delta
		world.update_lod()
		world.atmosphere(t)

func capture(key,at,aim,fov,hour,duration):
	live=false
	world.sky.hour=hour
	world.cam.fov=fov
	world.cam.near=.05
	world.cam.look_at_from_position(at,aim)
	world.update_lod(true)
	if has_method("after_stream"):call("after_stream")
	world.atmosphere(t)
	live=true
	var places=world.get_node("places")
	var stable=0
	for j in 1000:
		await process_frame
		var ready=true
		for cell in places.wanted:
			if not places.active.has(cell):ready=false;break
		stable=stable+1 if ready else 0
		if stable>=20:break
	if stable<20:push_error("not settled "+key);quit(1);return
	await create_timer(1.2 if not duration else 2.5).timeout
	await RenderingServer.frame_post_draw
	var img=root.get_texture().get_image()
	if img.save_jpg(dst+"/"+key+".jpg",.965)!=OK:quit(2);return
	print("SHOT ",key," ",world.cam.global_position," ",world.sky.hour," ",root.size," ",root.has_focus())
	if key.begins_with("lamp"):
		var uid=int(key.substr(4,4))
		print("OASIS ",uid," ",world.sky.world_lamps.styles.get(uid)," guard ",world.sky.world_lamps.b20_land_valid)
	print("LOC ",key," page ",world.mai_basement_page," local ",world.mai_basement_material.shader.resource_path if world.mai_basement_material else "-"," ",world.mai_batch2.a12_scene.visible if is_instance_valid(world.mai_batch2.a12_scene) else false)
	if not duration:return
	await create_timer(1.).timeout
	var raw=PackedInt32Array()
	var begin=Time.get_ticks_usec()
	var last=begin
	while last-begin<duration*1000000:
		await RenderingServer.frame_post_draw
		var now=Time.get_ticks_usec()
		raw.append(now-last)
		last=now
	var f=FileAccess.open(dst+"/"+key+".us",FileAccess.WRITE)
	f.store_buffer(raw.to_byte_array())
	f.close()
	print("PERF ",key," ",raw.size()," ",last-begin," ",1e6*raw.size()/(last-begin)," focus ",root.has_focus())

func run():
	var args=OS.get_cmdline_user_args()
	dst=args[0]
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps=0
	world=load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.manual=true
	world.set_process(false)
	world.sky.rate=0.
	process_frame.connect(frame)
	print("DEVICE ",RenderingServer.get_video_adapter_name()," ",root.size," ",DisplayServer.window_get_vsync_mode())
	var views={"lamp1750-0": [14045.9, 102.35000000000001, 7711.8, 14051.9, 102.45, 7716.8, 58.0, 14.0], "lamp1750-1": [14042.9, 103.45, 7718.8, 14051.9, 102.45, 7716.8, 58.0, 14.0], "lamp1750-2": [14053.4, 102.85000000000001, 7710.8, 14051.9, 102.45, 7716.8, 58.0, 14.0], "lamp1752-0": [14035.8, 106.05000000000001, 7760.1, 14041.8, 106.15, 7765.1, 58.0, 14.0], "lamp1752-1": [14032.8, 107.15, 7767.1, 14041.8, 106.15, 7765.1, 58.0, 14.0], "lamp1752-2": [14043.3, 106.55000000000001, 7759.1, 14041.8, 106.15, 7765.1, 58.0, 14.0], "edge0": [7693, 107.0, 8586, 7683.0, 69.0, 8600.0, 60.0, 14.0], "edge1": [7674, 107.0, 8616, 7683.0, 69.0, 8600.0, 60.0, 14.0]}
	var slope=Transform3D(Basis(Vector3.UP,deg_to_rad(154.58)),Vector3(7302.87,63.5,8640.87))
	var rooms={
		"11051":slope*Transform3D(Basis(Vector3(-.417409,0,.908719),Vector3.UP,Vector3(-.908719,0,-.417409)),Vector3(-18.8601,4.5,-8.6102)),
		"11082":Transform3D(Basis(Vector3.UP,deg_to_rad(231.34)),Vector3(7287.26,64.20,8528.13)),
		"11084":slope*Transform3D(Basis.IDENTITY,Vector3(0,1.07,0))}
	var poses=[["11051",-4.9,1.5,1.8,3.2],["11082",2.15,1.15,4.15,3.2],["11084",0.,1.7,5.,2.]]
	for night in [false,true]:
		var label="night" if night else "day"
		for v in []:
			var h=rooms[v[0]]
			await capture(v[0]+label,h*Vector3(v[1],1.54,-v[2]),h*Vector3(v[3],1.21,-v[4]),68.,20. if night else 14.,0)
		for key in views:
			var a=views[key]
			await capture(key+label,Vector3(a[0],a[1],a[2]),Vector3(a[3],a[4],a[5]),a[6],20. if night else a[7],0)
	live=false
	world.queue_free()
	for i in 5:await process_frame
	quit()
func frame():
	tick(root.get_process_delta_time())
