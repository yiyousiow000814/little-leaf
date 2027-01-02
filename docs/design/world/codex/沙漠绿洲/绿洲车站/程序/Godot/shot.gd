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
func six(s, c, w, nm, E):
	w.environment.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	w.environment.tonemap_exposure = 1.
	w.environment.adjustment_enabled = false
	for m in s.find_children("镜子*", "GeometryInstance3D", true, false):m.visible = false
	var F := [Vector3.RIGHT, Vector3.LEFT, Vector3.UP, Vector3.DOWN, Vector3.BACK, Vector3.FORWARD]
	get_root().size = Vector2i(420, 420)
	c.fov = 90.
	var A := Image.create(2520, 840, false, Image.FORMAT_RGB8)
	for r in 2:
		for f in 6:
			var e: Vector3 = Vector3(E[r][0], E[r][1], E[r][2]) + s.position
			c.look_at_from_position(e, e + F[f], Vector3.BACK if f in [2, 3] else Vector3.UP)
			RenderingServer.global_shader_parameter_set("leaf_eye_base", c.global_position)
			for i in 2:await process_frame
			await RenderingServer.frame_post_draw
			var im: Image = get_root().get_texture().get_image()
			im.convert(Image.FORMAT_RGB8)
			A.blit_rect(im, Rect2i(0, 0, 420, 420), Vector2i(f * 420, r * 420))
	A.save_png("res://镜_%s.png" % nm)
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
		for q in [["cumulus", "积云"], ["cirrus", "卷云"]]:
			var im := Image.load_from_file("res://look/%s.png" % q[1])
			im.generate_mipmaps()
			w.environment.sky.sky_material.set_shader_parameter(q[0], ImageTexture.create_from_image(im))
		w.environment.sky.sky_material.set_shader_parameter("face_to", C.get("face_to", 0.))
	w.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	w.environment.ambient_light_color = Color("a69fb1")
	w.environment.ambient_light_energy = 1.
	w.environment.tonemap_mode = Environment.TONE_MAPPER_ACES
	w.environment.tonemap_exposure = .725          # 跟 PR 765 一样
	w.environment.adjustment_enabled = not "关" in only          # 765 开着；关着的话晒到太阳的面会偏深偏红
	get_root().add_child(w)
	var d := DirectionalLight3D.new()
	d.look_at_from_position(Vector3.ZERO, Vector3(.710, -.643, .287), Vector3.UP)
	d.light_energy = .15
	d.light_color = Color("fffeb2")
	d.shadow_enabled = true
	d.shadow_normal_bias = 1.6
	d.directional_shadow_max_distance = 90.
	d.directional_shadow_pancake_size = 60.          # 材质自己写 POSITION，引擎把远处挡光的东西压扁那一步不起作用，会被切掉；加到 60 米，镜头外的树和屋顶才投得到影子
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
	var raw := func(f):
		var q := FileAccess.get_file_as_bytes("res://photo/%s.bin" % f).to_float32_array()
		var n := q.size() / 10
		var A := []
		A.resize(Mesh.ARRAY_MAX)
		var v := PackedVector3Array()
		var o := PackedVector3Array()
		var k := PackedColorArray()
		v.resize(n)
		o.resize(n)
		k.resize(n)
		for i in n:
			var j: int = i * 10
			v[i] = Vector3(q[j], q[j + 1], q[j + 2])
			o[i] = Vector3(q[j + 3], q[j + 4], q[j + 5])
			k[i] = Color(q[j + 6], q[j + 7], q[j + 8], q[j + 9])
		A[Mesh.ARRAY_VERTEX] = v
		A[Mesh.ARRAY_NORMAL] = o
		A[Mesh.ARRAY_COLOR] = k
		var m := ArrayMesh.new()
		m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, A)
		return m
	for q in C.get("外加", []):          # 别人做好的场景，拍照时摆在旁边
		var ex = load(q[0]).instantiate()
		get_root().add_child(ex)
		ex.position = Vector3(q[1], q[2], q[3]) + s.position
	for q in C.get("景", []):          # 拍照用的地、海、小镇、树，不在成品里
		var gm := MeshInstance3D.new()
		gm.mesh = raw.call(q)
		gm.material_override = plain("ffffff", .04)
		gm.material_override.set_shader_parameter("painted", 1.)
		gm.position = s.position
		get_root().add_child(gm)
	if C.has("叶树"):          # 拍照用的阔叶树，照设计图的长法，不在成品里
		var by := {}
		for t in JSON.parse_string(FileAccess.get_file_as_string("res://photo/%s.json" % C["叶树"])):
			if not by.has(t[0]):by[t[0]] = []
			by[t[0]].append(t)
		var tm := ShaderMaterial.new()
		tm.shader = load("res://terrain/stations/foliage.gdshader")
		tm.set_shader_parameter("tall", 1.)
		for k in by:
			for part in ["se_lf_", "se_tk_"]:
				var mm := MultiMesh.new()
				mm.transform_format = MultiMesh.TRANSFORM_3D
				mm.mesh = raw.call(part + k)
				mm.instance_count = by[k].size()
				for i in by[k].size():
					var t = by[k][i]
					mm.set_instance_transform(i, Transform3D(Basis(Vector3.UP, t[4]).scaled(Vector3.ONE * t[5]), Vector3(t[1], t[2], t[3])))
				var mi := MultiMeshInstance3D.new()
				mi.multimesh = mm
				mi.material_override = tm if part == "se_lf_" else plain("ffffff", .04)
				if part == "se_tk_":mi.material_override.set_shader_parameter("painted", 1.)
				mi.position = s.position
				get_root().add_child(mi)
	if C.has("林"):          # 拍照用的山坡和松树，不在成品里
		for gn in ["ground", "square"]:
			var gm := MeshInstance3D.new()
			gm.mesh = raw.call("fo_" + gn)
			gm.material_override = plain("ffffff", .05)
			gm.material_override.set_shader_parameter("painted", 1.)
			gm.material_override.set_shader_parameter("kind", 0.)
			gm.position = s.position
			get_root().add_child(gm)
		var fm := ShaderMaterial.new()
		fm.shader = load("res://terrain/stations/foliage.gdshader")
		fm.set_shader_parameter("tall", 1.)
		var lsm := ShaderMaterial.new()
		lsm.shader = load("res://terrain/stations/leaf_shadow.gdshader")
		var fg := MeshInstance3D.new()
		fg.mesh = raw.call("fw_far")
		fg.material_override = plain("ffffff", .05)
		fg.material_override.set_shader_parameter("painted", 1.)
		fg.position = s.position
		get_root().add_child(fg)
		var tr = JSON.parse_string(FileAccess.get_file_as_string("res://photo/fw.json"))
		var B := {}
		for t in tr:          # 60 米一格分开，看不见的整格不画
			var k := "%d%d%d|%d|%d" % [t[0], t[1], t[2], floori(t[3] / 60.), floori(t[5] / 60.)]
			if not B.has(k):B[k] = []
			B[k].append(Transform3D(Basis(Vector3.UP, t[7]).scaled(Vector3(t[6], t[6] * t[8], t[6])), Vector3(t[3], t[4], t[5])))
		var TMs := {}
		for k in B:
			var n: String = k.get_slice("|", 0)
			for lv in [n, n.left(2) + str(mini(int(n.right(1)) + 1, 3))]:          # 影子用便宜一档的树投
				if TMs.has(lv):continue
				var ix := SurfaceTool.new()          # 共用的点只算一次
				ix.create_from(raw.call("fw_t" + lv), 0)
				ix.index()
				TMs[lv] = ix.commit()
			var mm := MultiMesh.new()
			mm.transform_format = MultiMesh.TRANSFORM_3D
			mm.mesh = TMs[n]
			mm.instance_count = B[k].size()
			for i in B[k].size():mm.set_instance_transform(i, B[k][i])
			var mi := MultiMeshInstance3D.new()
			mi.multimesh = mm
			mi.material_override = fm
			mi.position = s.position
			var bb := AABB(B[k][0].origin, Vector3.ZERO)
			for q in B[k]:bb = bb.expand(q.origin)
			mi.custom_aabb = bb.grow(6.).merge(AABB(bb.position, bb.size + Vector3(0, 24, 0)))
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			if not n.ends_with("3"):
				var sh := MultiMeshInstance3D.new()
				sh.multimesh = mm.duplicate()
				sh.multimesh.mesh = TMs[n.left(2) + str(int(n.right(1)) + 1)]
				sh.multimesh.instance_count = B[k].size()
				for i in B[k].size():sh.multimesh.set_instance_transform(i, B[k][i])
				sh.material_override = lsm
				sh.position = s.position
				sh.custom_aabb = mi.custom_aabb
				sh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
				get_root().add_child(sh)
			get_root().add_child(mi)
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
	RenderingServer.render_loop_enabled = false		# 等物理时不画，省时间；要配 --fixed-fps；用 GPU 粒子时拿掉
	for i in 30:await physics_frame
	RenderingServer.render_loop_enabled = true
	RenderingServer.render_loop_enabled = true
	if "晚上" in only:
		s.set_hour(21.)
		w.environment.background_color = Color("15213f")
		w.environment.ambient_light_color = Color("454f78")
		w.environment.ambient_light_energy = 1.
		d.light_energy = .03
		d.light_color = Color("cfe0ff")
		for m in get_root().find_children("*", "MultiMeshInstance3D", true, false):
			if not s.is_ancestor_of(m):
				m.material_override.set_shader_parameter("day_sky", Vector3(.115, .19, .40))
				m.material_override.set_shader_parameter("sun_k", Vector3(.15, .22, .43))
		for m in get_root().find_children("*", "MeshInstance3D", true, false):          # 拍照用的地、树、人也换成晚上的光
			if s.is_ancestor_of(m):continue
			var L := [m.material_override]
			for i in m.get_surface_override_material_count():L += [m.get_surface_override_material(i), m.mesh.surface_get_material(i)]
			for r in L:
				if r is ShaderMaterial:
					r.set_shader_parameter("day_sky", Vector3(.115, .19, .40))
					r.set_shader_parameter("sun_k", Vector3(.15, .22, .43))
	var T = JSON.parse_string(FileAccess.get_file_as_string("res://试.json"))
	var M := {}
	for m in get_root().find_children("*", "GeometryInstance3D", true, false):
		if s.is_ancestor_of(m):continue          # 车站自己的材质用 set_look 填，跟交出去的一样
		var L := [m.material_override]
		if m is MeshInstance3D and m.mesh:
			for i in m.mesh.get_surface_count():L += [m.get_surface_override_material(i), m.mesh.surface_get_material(i)]
		for r in L:
			if r is ShaderMaterial:M[r] = 1
	if FileAccess.file_exists("res://树影_%s.json" % C.id):
		var tj = JSON.parse_string(FileAccess.get_file_as_string("res://树影_%s.json" % C.id))
		var ti := ImageTexture.create_from_image(Image.load_from_file("res://树影_%s.png" % C.id))
		for r in M:
			r.set_shader_parameter("q_trees", ti)
			r.set_shader_parameter("q_rect", Vector4(tj[0], tj[1], tj[2], tj[3]))
	var H := {"早上": [Vector3(.72, -.42, .30), Vector3(1.05, .93, .76), Vector3(.86, .93, 1.05), Vector3(1.02, .97, .93)], "傍晚": [Vector3(-.74, -.33, -.38), Vector3(1.08, .80, .54), Vector3(.84, .78, .98), Vector3(1.08, .84, .72)]}
	for h in H:
		if not h in only:continue
		d.look_at_from_position(Vector3.ZERO, H[h][0], Vector3.UP)
		for r in M:
			r.set_shader_parameter("sun_k", H[h][1])
			r.set_shader_parameter("day_sky", H[h][2])
	for t in T:
		for r in M:
			for k in ["q_cloud", "q_haze", "q_sun", "q_up", "q_detail", "q_fade", "q_leaf", "q_sat", "q_ao", "q_pool", "q_foot", "q_eave", "q_line", "q_joint", "q_rim", "q_wood", "q_side", "q_gold", "q_air", "q_win"]:
				r.set_shader_parameter("q_glow", t[1].get("q_glow", 1.))
				r.set_shader_parameter(k, t[1].get(k, 0. if k in ["q_cloud", "q_haze", "q_fade", "q_pool", "q_eave", "q_joint", "q_rim", "q_wood", "q_side", "q_gold", "q_air", "q_win"] else 1.))
		var D := {"lit_k":[1.06, 1.025, .97], "shade_sky":[.45, .42, .56], "shade_low":[.55, .475, .46], "q_edge":[.38, .62], "q_off":[0., 0.], "q_cov":.5, "q_hz":[18., 110.], "q_hazec":[.56, .69, .76]}
		for r in M:
			for k in D:
				var x = t[1].get(k, D[k])
				r.set_shader_parameter(k, x if not x is Array else (Vector2(x[0], x[1]) if x.size() == 2 else Vector3(x[0], x[1], x[2])))
		w.environment.ssao_enabled = t[1].get("ssao", 0) > 0
		w.environment.ssao_radius = 1.2
		w.environment.ssao_intensity = t[1].get("ssao", 1.)
		w.environment.ssao_light_affect = 1.
		get_root().msaa_3d = int(t[1].get("msaa", 2))
		get_root().scaling_3d_scale = t[1].get("ssaa", 1.)
		d.shadow_blur = t[1].get("blur", 1.)
		if t[1].has("hour"):
			s.set_hour(t[1].hour)
			for r in M:
				for k in ["sun_k", "day_sky"]:
					if t[1].has(k):r.set_shader_parameter(k, Vector3(t[1][k][0], t[1][k][1], t[1][k][2]))
			w.environment.sky.sky_material.set_shader_parameter("stars", t[1].get("stars", 0.))
			for k in t[1].sky:w.environment.sky.sky_material.set_shader_parameter(k, Vector3(t[1].sky[k][0], t[1].sky[k][1], t[1].sky[k][2]))
		for m in get_root().get_children():          # 傍晚：挡在茶屋西边的树不投影子
			if m is MultiMeshInstance3D and m.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY:
				m.visible = m.custom_aabb.get_center().x > t[1].get("west", -999.)
		if t[1].has("sun"):
			var sa := deg_to_rad(t[1].sun[0] + C.get("turn", 0.))          # 车站在地图里转了多少度，光也跟着转，才跟游戏里一样
			var se := deg_to_rad(t[1].sun[1])
			d.look_at_from_position(Vector3.ZERO, Vector3(-sin(sa) * cos(se), -sin(se), cos(sa) * cos(se)), Vector3.UP)
		d.directional_shadow_mode = int(t[1].get("smode", 2))
		d.directional_shadow_max_distance = t[1].get("sdist", 90.)
		d.directional_shadow_pancake_size = t[1].get("pan", 20.)
		d.shadow_normal_bias = t[1].get("nb", 1.6)
		if t[0] != "旧":s.set_look("白天" if t[0] == "调" else t[0])
		if "六面" in only:          # 给屋里的镜子拍六面图：镜_day.png / 镜_night.png
			await six(s, c, w, "night" if "夜图" in only else "day", C["镜"])
			quit()
			return
		for v in V:
			if only.size() and not v[0] in only:continue
			c.fov = v[3]
			c.look_at_from_position(Vector3(v[1][0], v[1][1], v[1][2]), Vector3(v[2][0], v[2][1], v[2][2]))
			RenderingServer.global_shader_parameter_set("leaf_eye_base", c.global_position)
			for i in 2:await process_frame
			await RenderingServer.frame_post_draw
			if "动" in only:          # 连拍：每张隔 1/12 秒
				get_root().size = Vector2i(960, 540)
				get_root().msaa_3d = 1
				Engine.time_scale = 5.
				for i in 62:
					await RenderingServer.frame_post_draw
					if i > 1:get_root().get_texture().get_image().save_jpg("res://dong/%03d.jpg" % (i - 2), .93)
				continue
			if "分开量" in only:
				var ff := []
				for m in get_root().find_children("*", "MultiMeshInstance3D", true, false):
					if not s.is_ancestor_of(m):ff.append(m)
				var gl := []
				for m in s.find_children("*", "MeshInstance3D", true, false):
					if m.material_override is ShaderMaterial and "clear" in m.material_override.shader.resource_path:gl.append(m)
					elif m.mesh:
						for i in m.mesh.get_surface_count():
							var r = m.get_surface_override_material(i)
							if r == null:r = m.mesh.surface_get_material(i)
							if r is ShaderMaterial and "clear" in r.shader.resource_path and not m in gl:gl.append(m)
				var ra: Array = s.find_children("淡影", "MeshInstance3D", true, false)
				print("玻璃件 ", gl.size(), " 栏杆影 ", ra.size(), " 林格 ", ff.size())
				var ms := func(nm):
					await RenderingServer.frame_post_draw
					var t0 := Time.get_ticks_usec()
					for i in 2:await RenderingServer.frame_post_draw
					print("分 ", nm, " ", (Time.get_ticks_usec() - t0) / 2000000., " 秒 批 ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), " 面 ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME))
				await ms.call("现在")
				d.directional_shadow_mode = 1
				await ms.call("影子两段")
				get_root().msaa_3d = 1
				await ms.call("影子两段，平滑两倍")
				RenderingServer.directional_soft_shadow_filter_set_quality(1)
				await ms.call("再加影子滤镜最低")
				continue
			if "量" in only:
				var t0 := Time.get_ticks_usec()
				for i in 3:await RenderingServer.frame_post_draw
				print("量 ", t[0], " ", v[0], " ", (Time.get_ticks_usec() - t0) / 3000., " 毫秒 画的批数 ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), " 面 ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME))
			get_root().get_texture().get_image().save_png("res://试_%s_%s.png" % [t[0], v[0]])
	quit()
