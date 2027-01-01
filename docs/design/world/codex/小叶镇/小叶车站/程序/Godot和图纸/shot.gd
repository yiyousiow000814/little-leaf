extends SceneTree
# 在真的 Godot 里看成品：眼、看向（世界坐标）、上下视角
var V
func plain(c: String, m: float):
	var r := ShaderMaterial.new()
	r.shader = load("res://photo_ground.gdshader")
	r.set_shader_parameter("painted", 0.)
	r.set_shader_parameter("mottle", m)
	var k := Color(c)
	r.set_shader_parameter("tint", Vector3(k.r, k.g, k.b))
	return r
func _init():
	_go.call_deferred()
func _go():
	var only := OS.get_cmdline_user_args()
	var C = JSON.parse_string(FileAccess.get_file_as_string("res://shot_%s.json" % only[0]))
	only.remove_at(0)
	V = C["看"]
	get_root().size = Vector2i(1600, 900)
	var s = load("res://terrain/stations/%s/station.tscn" % C.id).instantiate()
	s.position = s.get_meta("origin")
	get_root().add_child(s)
	var w := WorldEnvironment.new()
	w.environment = Environment.new()
	w.environment.background_mode = Environment.BG_COLOR
	w.environment.background_color = Color("8ec4ec")
	if not "晚上" in only:
		w.environment.background_mode = Environment.BG_SKY
		w.environment.sky = Sky.new()
		w.environment.sky.sky_material = ShaderMaterial.new()
		w.environment.sky.sky_material.shader = load("res://photo_sky.gdshader")
	w.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	w.environment.ambient_light_color = Color("a69fb1")
	w.environment.ambient_light_energy = 1.
	w.environment.tonemap_mode = Environment.TONE_MAPPER_ACES
	w.environment.tonemap_exposure = .725          # 跟 PR 765 一样
	w.environment.adjustment_enabled = not "关" in only          # 765 开着；关着的话晒到太阳的面会偏深偏红
	get_root().add_child(w)
	var d := DirectionalLight3D.new()
	d.look_at_from_position(Vector3.ZERO, Vector3(.48, -.695, .535), Vector3.UP)
	d.light_energy = .15
	d.light_color = Color("fffeb2")
	d.shadow_enabled = true
	d.shadow_normal_bias = 1.6
	d.directional_shadow_max_distance = 90.
	get_root().add_child(d)
	var g := MeshInstance3D.new()
	g.mesh = PlaneMesh.new()
	g.mesh.size = Vector2(700, 700)
	g.position = Vector3(C.ground[0], C.ground[1], C.ground[2])
	g.material_override = plain(C.ground[3], .05)
	get_root().add_child(g)
	for q in C.get("板", []):          # 拍照用的街面，不在成品里
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		for i in [0, 1, 2, 0, 2, 3]:
			st.set_normal(Vector3.UP)
			st.add_vertex(Vector3(q[i][0], q[i][1], q[i][2]) + s.position)
		var mi := MeshInstance3D.new()
		mi.mesh = st.commit()
		mi.material_override = plain(q[4], .06)
		mi.material_override.set_shader_parameter("kind", 1. if q[4] == "#d9ccb2" else 0.)
		get_root().add_child(mi)
	for t in C.get("树", []):          # 拍照用的树：11082 那一棵
		for f in ["apple_tree"]:
			var dd := GLTFDocument.new()
			var ss := GLTFState.new()
			dd.append_from_file("res://photo/" + f + ".glb", ss)
			var n = dd.generate_scene(ss)
			get_root().add_child(n)
			n.position = Vector3(t[0], t[1], t[2]) + s.position
			n.rotation.y = t[3]
			n.scale = Vector3.ONE * t[4]
			for m in n.find_children("*", "MeshInstance3D", true, false):
				for i in m.mesh.get_surface_count():
					var mm := ShaderMaterial.new()
					mm.shader = load("res://terrain/stations/" + ("foliage" if "leaf" in m.mesh.surface_get_material(i).resource_name else "coat") + ".gdshader")
					m.set_surface_override_material(i, mm)
	for q in ([] if "无人" in only else C.get("人", [])):          # 看大小用的 3D 芝麻，不在成品里
		var z = load("res://人/人.tscn").instantiate()
		z.name = "zhima_%d" % get_root().get_child_count()
		get_root().add_child(z)
		z.position = Vector3(q[0], q[1], q[2])
		z.rotation.y = deg_to_rad(q[3])
		z.set_exposure(.725)
		z.face()
		if q[4]:z.indoor(true)
	var c := Camera3D.new()
	c.near = .05
	c.far = 900.
	get_root().add_child(c)
	c.current = true
	RenderingServer.render_loop_enabled = false          # 等电梯的时候不画，省时间
	for i in 3:await process_frame
	for l in s.find_children("电梯_*", "", false, false):
		l.call_to(C.get("楼", {}).get(str(l.name), 0))
		l.hold_time = 999.
		l.door_time = .01
	for i in 30:await physics_frame
	RenderingServer.render_loop_enabled = true
	if "晚上" in only:
		s.set_hour(21.)
		w.environment.background_color = Color("15213f")
		w.environment.ambient_light_color = Color("454f78")
		w.environment.ambient_light_energy = 1.
		d.light_energy = .03
		d.light_color = Color("cfe0ff")
		for m in get_root().find_children("*", "MeshInstance3D", true, false):          # 拍照用的地、树、人也换成晚上的光
			if s.is_ancestor_of(m):continue
			var who := "zhima" in str(m.get_path()).to_lower() or "芝麻" in str(m.get_path())          # 她站在灯下
			var L := [m.material_override]
			for i in m.get_surface_override_material_count():L += [m.get_surface_override_material(i), m.mesh.surface_get_material(i)]
			for r in L:
				if r is ShaderMaterial:
					r.set_shader_parameter("day_sky", Vector3(.80, .68, .58) if who else Vector3(.115, .19, .40))
					r.set_shader_parameter("sun_k", Vector3(.15, .22, .43))
	for v in V:
		if only.size() and not v[0] in only:continue
		c.fov = v[3]
		c.look_at_from_position(Vector3(v[1][0], v[1][1], v[1][2]), Vector3(v[2][0], v[2][1], v[2][2]))
		RenderingServer.global_shader_parameter_set("leaf_eye_base", c.global_position)
		var q: Array = v[4] if v.size() > 4 else [.48, -.695, .535]
		d.look_at_from_position(Vector3.ZERO, Vector3(q[0], q[1], q[2]), Vector3.UP)
		for i in 2:await process_frame
		await RenderingServer.frame_post_draw
		get_root().get_texture().get_image().save_jpg("res://看_" + ("夜_" if "晚上" in only else "") + v[0] + ".jpg", .9)
	quit()
