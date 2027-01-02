extends Node3D
# 只拍照用。光照 look/画面参数.json（用户点过头的统一画面）
func v3(a): return Vector3(a[0], a[1], a[2])
func _ready():
	RenderingServer.render_loop_enabled = false
	var CJ = JSON.parse_string(FileAccess.get_file_as_string("res://cam.json"))
	var LOOK = JSON.parse_string(FileAccess.get_file_as_string("res://look/画面参数.json"))
	var T = load("res://高速全线/高速全线.tscn").instantiate()
	T.跟着相机 = false
	T.要碰撞 = false
	add_child(T)
	var g: Node3D = load("res://环境/环境.glb").instantiate()
	var tr := {}
	for n: MeshInstance3D in g.find_children("*", "MeshInstance3D", true, false):
		if String(n.name).begins_with("树"):
			for i in n.mesh.get_surface_count():
				var k: String = n.mesh.surface_get_material(i).resource_name
				n.mesh.surface_set_material(i, T.材质("石" if k in ["木", "土"] else k))
			tr[String(n.name)] = n.mesh
	for pl in CJ.places:
		var P: Node3D = load("res://环境/线/%s.glb" % pl).instantiate()
		var o: Vector3 = v3(JSON.parse_string(FileAccess.get_file_as_string("res://环境/线/%s.json" % pl))["原点"])
		P.position = o
		add_child(P)
		for n: MeshInstance3D in P.find_children("*", "MeshInstance3D", true, false):
			for i in n.mesh.get_surface_count(): n.set_surface_override_material(i, T.材质(n.mesh.surface_get_material(i).resource_name))
		var d := FileAccess.get_file_as_bytes("res://环境/线/%s.树" % pl).to_float32_array()
		var b := {}
		for i in range(0, d.size(), 7):
			var k := "树%d_%d" % [int(d[i]), int(d[i + 1])]
			if not b.has(k): b[k] = []
			b[k].append(Transform3D(Basis(Vector3.UP, d[i + 5]).scaled(Vector3.ONE * d[i + 6]), Vector3(d[i + 2], d[i + 3], d[i + 4])))
		for k in b:
			var mm := MultiMesh.new()
			mm.transform_format = MultiMesh.TRANSFORM_3D
			mm.mesh = tr[k]
			mm.instance_count = b[k].size()
			for i in b[k].size(): mm.set_instance_transform(i, b[k][i])
			var h := MultiMeshInstance3D.new()
			h.multimesh = mm
			h.position = o
			add_child(h)
			if k.ends_with("2"): h.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if FileAccess.file_exists("res://环境/线/%s.草" % pl): T._grass("res://环境/线/%s.草" % pl)
	var TN := []
	for tz in CJ.get("tunnels", []):
		var t2 = load("res://高速隧道/%s/隧道.tscn" % tz[0]).instantiate()
		t2.position = Vector3(tz[1], 0., tz[2])
		add_child(t2)
		TN.append(t2)
	for q in CJ.cams: T.走到(v3(q.a))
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
	l.directional_shadow_max_distance = 130.
	add_child(l)
	var c := Camera3D.new()
	c.far = 3000.
	c.near = .1
	add_child(c)
	var z = null
	var cur := ""
	for q in CJ.cams:
		var lk: String = q.get("look", "白天")
		var t: Dictionary = LOOK[lk]
		if lk != cur:
			T.set_look(lk)
			for tq in TN: tq.set_look(lk)
			for k in LOOK["晚上"].sky: sm.set_shader_parameter(k, v3(t.sky[k]) if t.has("sky") else null)
			sm.set_shader_parameter("stars", t.get("stars", 0.))
			cur = lk
		var az := deg_to_rad(q.get("az", t.sun[0]))
		var hh := deg_to_rad(t.sun[1])
		l.look_at_from_position(Vector3(sin(az) * cos(hh), sin(hh), -cos(az) * cos(hh)), Vector3.ZERO)
		if z: z.queue_free(); z = null
		if q.has("man"):
			z = load("res://zhima/zhima.tscn").instantiate()
			add_child(z)
			z.position = v3(q.man)
			z.rotation.y = q.man[3]
			z.set_exposure(.725)
			z.face()
			if q.get("in", false):
				for m in z.mats: m.set_shader_parameter("day_sky", Vector3(.74, .66, .53))
		T.走到(v3(q.a))
		c.fov = q.fov
		c.look_at_from_position(v3(q.a), v3(q.b))
		if q.has("ortho"): c.projection = Camera3D.PROJECTION_ORTHOGONAL; c.size = q.ortho
		else: c.projection = Camera3D.PROJECTION_PERSPECTIVE
		sm.set_shader_parameter("face_to", atan2(q.b[0] - q.a[0], q.b[2] - q.a[2]))
		await get_tree().process_frame
		RenderingServer.force_draw(false)
		RenderingServer.force_draw(false)
		get_viewport().get_texture().get_image().save_png("res://图_%s.png" % q.n)
	get_tree().quit()
