extends Node3D
# 只拍照用
const NIGHT := {"stars": 1., "c0": Vector3(.27, .38, .62), "c1": Vector3(.24, .35, .60), "c2": Vector3(.18, .28, .54), "c3": Vector3(.13, .22, .46), "c4": Vector3(.09, .16, .38), "c5": Vector3(.05, .11, .30), "cloud_lit": Vector3(.38, .47, .68), "cloud_mid": Vector3(.30, .39, .61), "cloud_low": Vector3(.20, .28, .50), "fog": Vector3(.27, .38, .62)}
func _ready():
	RenderingServer.render_loop_enabled = false
	var CJ = JSON.parse_string(FileAccess.get_file_as_string("res://cam.json"))
	var C = CJ.cams
	var T = load(CJ.scene).instantiate()
	T.position = Vector3.ZERO
	add_child(T)
	var g: Node3D = load("res://环境/环境.glb").instantiate()
	add_child(g)
	var tr := {}
	for n: MeshInstance3D in g.find_children("*", "MeshInstance3D", true, false):
		for i in n.mesh.get_surface_count(): n.mesh.surface_set_material(i, T.材质(n.mesh.surface_get_material(i).resource_name.replace("木", "石").replace("土", "石") if n.mesh.surface_get_material(i).resource_name != "草地" else "草地"))
		if String(n.name).begins_with("树"):
			tr[String(n.name)] = n.mesh
			n.queue_free()
	var d := FileAccess.get_file_as_bytes("res://环境/树.bin").to_float32_array()
	var b := {}
	for i in range(0, d.size(), 7):
		var k := "树%d_%d" % [int(d[i]), int(d[i + 1])]
		if not b.has(k): b[k] = []
		b[k].append(Transform3D(Basis(Vector3.UP, d[i + 5]).scaled(Vector3.ONE * d[i + 6]), Vector3(d[i + 2], d[i + 3], d[i + 4])))
	var outside: bool = C.any(func(q): return not q.get("in", false))
	if not outside: b = {}
	for k in b:
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = tr[k]
		mm.instance_count = b[k].size()
		for i in b[k].size(): mm.set_instance_transform(i, b[k][i])
		var h := MultiMeshInstance3D.new()
		h.multimesh = mm
		add_child(h)
		if k.ends_with("2"): h.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var w := WorldEnvironment.new()
	var e := Environment.new()
	w.environment = e
	e.background_mode = Environment.BG_SKY
	e.sky = Sky.new()
	var sm := ShaderMaterial.new()
	e.sky.sky_material = sm
	sm.shader = load("res://环境/photo_sky.gdshader")
	sm.set_shader_parameter("cumulus", load("res://环境/积云.png"))
	sm.set_shader_parameter("cirrus", load("res://环境/卷云.png"))
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = Color("a69fb1")
	e.tonemap_mode = Environment.TONE_MAPPER_ACES
	e.tonemap_exposure = .725
	e.adjustment_enabled = true
	add_child(w)
	var l := DirectionalLight3D.new()
	l.light_energy = .15
	l.light_color = Color("fffeb2")
	l.shadow_enabled = true
	l.shadow_blur = 3.
	l.shadow_normal_bias = 1.6
	l.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	l.directional_shadow_max_distance = 90.
	add_child(l)
	var c := Camera3D.new()
	c.far = 1500.
	c.near = .08
	add_child(c)
	var z = null
	for q in C:
		var az := deg_to_rad(q.get("az", 292.))
		var hh := deg_to_rad(q.get("h", 40.))
		l.look_at_from_position(Vector3(sin(az) * cos(hh), sin(hh), -cos(az) * cos(hh)), Vector3.ZERO)
		if z: z.queue_free(); z = null
		if q.has("man"):
			z = load("res://zhima/zhima.tscn").instantiate()
			add_child(z)
			z.position = Vector3(q.man[0], q.man[1], q.man[2])
			z.rotation.y = q.man[3]
			z.set_exposure(.725)
			z.face()
			if q.get("in", false):
				for m in z.mats: m.set_shader_parameter("day_sky", Vector3(.74, .66, .53))
		if q.get("night", false):
			T.天光 = Vector3(.15, .22, .43)
			T.太阳 = Vector3.ZERO
			l.visible = false
			for k in NIGHT: sm.set_shader_parameter(k, NIGHT[k])
		if T.has_node("远处"):          # simple：只看远处的简单模型
			var sp: bool = q.get("simple", false)
			for f in ["洞身", "洞口和翼墙", "盖土", "灯和牌子", "栏杆"]: T.get_node(f).visible = not sp
			for n in T.get_node("远处").find_children("*", "MeshInstance3D", true, false):
				if not n.has_meta("b"): n.set_meta("b", n.visibility_range_begin)
				n.visibility_range_begin = 0. if sp else float(n.get_meta("b"))
		c.fov = q.fov
		c.look_at_from_position(Vector3(q.a[0], q.a[1], q.a[2]), Vector3(q.b[0], q.b[1], q.b[2]))
		if q.has("ortho"): c.projection = Camera3D.PROJECTION_ORTHOGONAL; c.size = q.ortho
		else: c.projection = Camera3D.PROJECTION_PERSPECTIVE
		sm.set_shader_parameter("face_to", atan2(q.b[0] - q.a[0], q.b[2] - q.a[2]))
		await get_tree().process_frame
		RenderingServer.force_draw(false)
		RenderingServer.force_draw(false)
		print(q.n, " ", Time.get_ticks_msec())
		get_viewport().get_texture().get_image().save_png("res://图_%s.png" % q.n)
	get_tree().quit()
