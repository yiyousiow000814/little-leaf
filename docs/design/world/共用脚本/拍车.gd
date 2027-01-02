extends SceneTree
# 拍车：在 Godot 测试场景里照任务拍一辆车。由 拍车.py 调用，也可以自己叫：godot --path 工程 --script 拍车.gd -- 任务.json
# 任务：dir 车的文件夹, lv 近中远, pal 颜色名, out 输出夹, light 旧或新, night 1 是晚上, sun_ref sun_to 给新光, shots:[{n,eye,to,fov,右,左,窗,steer,lamp,in,pal}]   坐标是车自己的（车头 -Z，右 +X，地面 0）
func _initialize():run.call_deferred()
func v3(a):return Vector3(a[0],a[1],a[2])
func flat(c,sz,at,rot=Vector3.ZERO):
	var m=MeshInstance3D.new();var b=BoxMesh.new();b.size=sz;m.mesh=b;var q=StandardMaterial3D.new();q.albedo_color=c;q.roughness=1.;q.metallic_specular=0.;m.material_override=q;m.position=at;m.rotation_degrees=rot;root.add_child(m);return m
func run():
	var V=JSON.parse_string(FileAccess.get_file_as_string(OS.get_cmdline_user_args()[0]));var old=V.get("light","旧")=="旧"
	var e=Environment.new();e.background_mode=Environment.BG_SKY;var s=Sky.new();var sm=ProceduralSkyMaterial.new();sm.sky_top_color=Color("#6fa9dc");sm.sky_horizon_color=Color("#cfe3ee");sm.ground_horizon_color=Color("#cfe3ee");sm.ground_bottom_color=Color("#9aa3a8");s.sky_material=sm;e.sky=s
	e.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR;e.adjustment_enabled=true
	if old:e.tonemap_mode=Environment.TONE_MAPPER_ACES;e.tonemap_exposure=.85;e.ambient_light_color=Color("#f5f6ff");e.ambient_light_energy=.39
	else:e.tonemap_mode=Environment.TONE_MAPPER_LINEAR;e.tonemap_exposure=1.;e.ambient_light_color=Color("#a69fb1");e.ambient_light_energy=1.
	var w=WorldEnvironment.new();w.environment=e;root.add_child(w)
	var sun=DirectionalLight3D.new();sun.shadow_enabled=true;sun.directional_shadow_max_distance=30.;sun.shadow_normal_bias=2.;sun.shadow_bias=.16;sun.shadow_blur=1.35
	sun.light_color=Color("#fff0d3") if old else Color("#fffeb2");sun.light_energy=1.85 if old else .15;sun.rotation_degrees=Vector3(-46,V.get("yaw",35),0);root.add_child(sun)
	flat(Color("#b8b1a6"),Vector3(60,.2,60),Vector3(0,-.1,0));flat(Color("#e3dccb"),Vector3(60,9,.4),Vector3(0,4.5,-16));flat(Color("#d9d0bd"),Vector3(.4,9,60),Vector3(-12,4.5,0));flat(Color("#8a6f58"),Vector3(60,1.,.5),Vector3(0,.5,-15.9))
	if V.has("night"):e.ambient_light_color=Color("#3c466e");e.ambient_light_energy=.55;sun.light_color=Color("#8ea6e0");sun.light_energy=.06;e.background_mode=Environment.BG_COLOR;e.background_color=Color("#1d2540")
	var car=Node3D.new();root.add_child(car);var K=load(V.dir+"/装车.gd");var C=K.build(car,V.dir,V.get("lv","近"),V.pal);K.碰撞(C)
	if V.has("sun_ref"):
		for m in C["材质"]:m.set_shader_parameter("sun_ref",v3(V.sun_ref));m.set_shader_parameter("sun_to",v3(V.sun_to))
	for m in C["材质"]:m.set_shader_parameter("day_sky",Vector3.ONE*.78);m.set_shader_parameter("day_ground",Vector3.ONE*.78)
	var cam=Camera3D.new();cam.near=.04;root.add_child(cam);cam.current=true
	for v in V.shots:
		K.开门(C,"右",v.get("右",0.));K.开门(C,"左",v.get("左",0.));K.降玻璃(C,"右",v.get("窗",0.));K.转向(C,v.get("steer",0.));K.灯(C,v.get("lamp",0.),v.get("lamp",0.)*.5,0.,v.get("in",.6))
		if v.has("pal"):K.换颜色(C,v.pal)
		cam.fov=v.fov;cam.keep_aspect=Camera3D.KEEP_WIDTH;cam.look_at_from_position(v3(v.eye),v3(v.to),Vector3.UP)
		for i in 3:await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("%s/%s.png"%[V.out,v.n])
	print("拍好 ",V.shots.size());quit()
