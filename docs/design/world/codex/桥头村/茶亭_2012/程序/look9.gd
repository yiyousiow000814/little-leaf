extends SceneTree
# 在场景里拍里面和外面：V=机位,机位  OPEN=门,门  TIME=白天|晚上
func D(a: Array) -> Vector3: return Vector3(a[0], a[2], -a[1])
func _initialize() -> void: run.call_deferred()
func run() -> void:
	root.content_scale_mode = Window.CONTENT_SCALE_MODE_DISABLED
	var t: Node3D = load("res://rooms/qiaotou_2012/teahouse_2012.tscn").instantiate(); root.add_child(t)
	var e := WorldEnvironment.new(); var en := Environment.new(); en.background_mode = Environment.BG_COLOR; en.background_color = Color("#8ec4ee"); en.adjustment_enabled = true; en.tonemap_mode = Environment.TONE_MAPPER_LINEAR; e.environment = en; root.add_child(e)
	var s := DirectionalLight3D.new(); s.light_color = Color("#ffe6b8"); s.light_energy = 1.85; s.shadow_enabled = true; s.shadow_bias = .02; s.shadow_normal_bias = 1.6; s.directional_shadow_max_distance = 30.0; root.add_child(s)
	s.look_at_from_position(Vector3(9, 7, 4.5), Vector3.ZERO); root.msaa_3d = Viewport.MSAA_4X
	var g := MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2(300, 300); g.mesh = pm; g.position.y = -.55; var gm := StandardMaterial3D.new(); gm.albedo_color = Color("8fa85c"); g.material_override = gm; root.add_child(g)
	t.set_light(1.0, false)
	var C := {}
	for r in ["T8", "T9"]:
		if not FileAccess.file_exists("/室内/k/give/%s/位置.json" % r): continue
		var K: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("/室内/k/give/%s/位置.json" % r))["镜头"]
		for k in K:
			C[k] = (K[k] as Array).duplicate()
			if r == "T9": C[k][2] += 3.2; C[k][5] += 3.2
	var X = JSON.parse_string(FileAccess.get_file_as_string("/室内/gd/cams9.json"))
	for k in X: C[k] = X[k]
	for d in OS.get_environment("OPEN").split(",", false): t.set_open(d, true, 0.01)
	if OS.get_environment("TIME") == "晚上":
		t.set_light(1.0, false, Vector3(.115, .19, .40), Vector3(.15, .22, .43)); t.set_lamps(1.0); en.background_color = Color("1a2547"); s.light_energy = .0; gm.albedo_color = Color("1c2a2a")
	var c := Camera3D.new(); c.near = .05; c.keep_aspect = Camera3D.KEEP_WIDTH; root.add_child(c); c.make_current()
	for n in OS.get_environment("V").split(",", false):
		var v: Array = C[n]; c.fov = v[6]; c.look_at_from_position(D(v.slice(0, 3)), D(v.slice(3, 6)), Vector3.UP)
		for i in 14: await process_frame
		var t0 := Time.get_ticks_usec()
		await create_timer(.4).timeout
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_jpg(OS.get_environment("O") + n + ".jpg", .93)
		print(n, " 画的次数 ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), " 三角形 ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME))
	quit()
