extends Node3D
var 村 := "res://枫林隧道28/枫林隧道28.gd"
func v3(c): return Vector3(c[0] - 25020., c[1], c[2] - 7210.)
func _ready():
	var t := Node3D.new(); t.set_script(load(村)); add_child(t)
	var e: Node3D = load("res://环境/环境.glb").instantiate(); add_child(e)
	var trees := []
	for n: MeshInstance3D in e.find_children("*", "MeshInstance3D", true, false):
		for i in n.mesh.get_surface_count():
			var q: String = n.mesh.surface_get_material(i).resource_name
			if q == "河水":
				var s := ShaderMaterial.new(); s.shader = load("res://环境/河水.gdshader"); n.set_surface_override_material(i, s)
			else:
				var m: Material = t.材质(q)
				n.set_surface_override_material(i, m)
				if n.name.begins_with("枫树"): n.mesh.surface_set_material(i, m)
		if n.name.begins_with("枫树"): trees.append(n.mesh); n.visible = false
	var d := FileAccess.get_file_as_bytes("res://环境/树.bin").to_float32_array()
	var by := {}
	for i in range(0, d.size(), 6):
		var k := int(d[i])
		if not by.has(k): by[k] = []
		by[k].append(i)
	for k in by:
		var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.mesh = trees[k]; mm.instance_count = by[k].size()
		for n in by[k].size():
			var i: int = by[k][n]
			mm.set_instance_transform(n, Transform3D(Basis(Vector3.UP, d[i + 4]).scaled(Vector3.ONE * d[i + 5]), Vector3(d[i + 1], d[i + 2], d[i + 3])))
		var q := MultiMeshInstance3D.new(); q.multimesh = mm; add_child(q)
	var J = JSON.parse_string(FileAccess.get_file_as_string("res://cam.json"))
	var w := WorldEnvironment.new(); var v := Environment.new(); var sk := Sky.new(); var sm := ShaderMaterial.new(); sm.shader = load("res://环境/sky.gdshader")
	var C := {"top_col": "4f97d8", "mid_col": "8fc6ee", "rim_col": "dcecf4", "lit_col": "ffffff", "shade_col": "b4c6de", "glow_col": "2a2418"}
	for k in C: sm.set_shader_parameter(k, Color(C[k]))
	sk.sky_material = sm; v.sky = sk; v.background_mode = Environment.BG_SKY
	v.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; v.ambient_light_energy = 0.
	v.tonemap_mode = Environment.TONE_MAPPER_ACES; v.tonemap_exposure = .725; v.adjustment_enabled = true
	v.fog_enabled = true; v.fog_light_color = Color("c3dcec"); v.fog_density = .0013; v.fog_sky_affect = 0.
	w.environment = v; add_child(w)
	var l := DirectionalLight3D.new(); l.shadow_enabled = true; l.light_energy = 1.; l.directional_shadow_max_distance = 130.; l.shadow_normal_bias = 1.6; add_child(l)
	var cam := Camera3D.new(); cam.far = 1500.; cam.near = .08; add_child(cam)
	var z: Node3D = load("res://zhima/zhima.tscn").instantiate(); add_child(z); z.set_exposure(.725, true); z.face()
	for c in J:
		l.rotation_degrees = Vector3(-c.get("h", 42.), c.get("az", 0.), 0)
		sm.set_shader_parameter("sun_dir", l.global_basis.z)
		z.visible = c.has("man")
		if c.has("man"): z.position = v3(c.man); z.rotation.y = c.man[3]
		if c.has("gain"): sm.set_shader_parameter("gain", c.gain)
		cam.projection = Camera3D.PROJECTION_ORTHOGONAL if c.has("ortho") else Camera3D.PROJECTION_PERSPECTIVE
		if c.has("ortho"): cam.size = c.ortho
		cam.fov = c.get("fov", 50.)
		cam.look_at_from_position(v3(c.a), v3(c.b))
		for i in 3: await get_tree().process_frame
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("res://图_%s.png" % c.n)
	get_tree().quit()
