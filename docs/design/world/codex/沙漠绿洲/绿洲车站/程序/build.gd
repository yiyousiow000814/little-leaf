extends SceneTree
# 把细模型、材质、碰撞、灯、牌子、电梯拼成一个 Godot 场景：Godot --headless -s build.gd
var out := "res://terrain/stations/oasis/"
var cfg
var top: Node3D
var mats := {}
const ROUGH := {"wood":.80,"board":.82,"stone":.92,"rough":.95,"paint":.62}
func v3(a) -> Vector3:return Vector3(a[0],a[1],a[2])
func keep(n, parent):
	parent.add_child(n)
	n.owner = top
	return n
func group(name_, parent = null):
	var g := Node3D.new()
	g.name = name_
	return keep(g, parent if parent else top)
func material(m, tag := ""):
	var k: String = tag + m.resource_name
	if mats.has(k):return mats[k]
	var r
	var glow: bool = k == "lamp_paper" or m.resource_name.begins_with("光")
	if k != "glass_clear":
		r = ShaderMaterial.new()
		r.shader = load("res://terrain/stations/" + {"glass":"pane","leaf":"foliage"}.get(k,"coat") + ".gdshader")
		if k in ["wood","board"]:
			var im: Image = m.albedo_texture.get_image()
			if im.is_compressed():im.decompress()
			im.generate_mipmaps()
			ResourceSaver.save(ImageTexture.create_from_image(im), out + "mesh/" + k + "_grain.res", ResourceSaver.FLAG_COMPRESS)
			r.set_shader_parameter("grain_tex", load(out + "mesh/" + k + "_grain.res"))
			r.set_shader_parameter("grained", 1.)
		if k in ROUGH:r.set_shader_parameter("mottle", {"stone":.05,"rough":.07}.get(k, .0))
		elif k not in ["glass","leaf","lamp_paper"]:
			r.set_shader_parameter("painted", 0.)
			r.set_shader_parameter("mottle", .03)
			var hx: String = cfg.lamp.colors.get(m.resource_name, "")
			assert(hx != "", m.resource_name)
			var hc := Color(hx)
			r.set_shader_parameter("tint", Vector3(hc.r, hc.g, hc.b))
		if glow:r.set_shader_parameter("glow", 1.)
		if glow or k == "glass":r.set_shader_parameter("daylight", 1.)
	else:
		r = StandardMaterial3D.new()
		r.roughness = .6
		if k == "glass_clear":
			r.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
			r.albedo_color = Color(1,1,1,.16)
			r.cull_mode = BaseMaterial3D.CULL_DISABLED
			r.roughness = .12
			r.metallic_specular = .7
		elif k == "lamp_paper" or m.resource_name.begins_with("光"):
			r.vertex_color_use_as_albedo = k == "lamp_paper"
			r.albedo_color = Color(.75,.73,.72) if k == "lamp_paper" else m.albedo_color
			r.emission_enabled = true
			r.emission = Color("ffd9a0")
			r.emission_energy_multiplier = 0.
		else:
			r.albedo_color = m.albedo_color
			r.roughness = m.roughness
			r.cull_mode = m.cull_mode
	r.resource_name = k
	var path: String = out + "material/" + {"lamp":"lamp_"}.get(tag,"") + (k if tag == "" else str(mats.size())) + ".tres"
	ResourceSaver.save(r, path)
	mats[k] = load(path)
	return mats[k]
func mesh(src: String, file: String, skip := "", tag := "", shift := Vector3.ZERO):
	var d := GLTFDocument.new()
	var s := GLTFState.new()
	assert(d.append_from_file("res://src/" + src + ".glb", s) == OK)
	var n = d.generate_scene(s)
	var im := ImporterMesh.new()
	var cut = null
	for m in n.find_children("*","MeshInstance3D",true,false):
		for i in m.mesh.get_surface_count():
			var mat = m.mesh.surface_get_material(i)
			var a: Array = m.mesh.surface_get_arrays(i)
			if mat.resource_name == skip:
				cut = a
				continue
			if shift != Vector3.ZERO:
				var p: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
				for j in p.size():p[j] -= shift
				a[Mesh.ARRAY_VERTEX] = p
			im.add_surface(Mesh.PRIMITIVE_TRIANGLES, a, [], {}, material(mat, tag), mat.resource_name)
	n.free()
	im.generate_lods(40., 60., [])
	var r := im.get_mesh()
	ResourceSaver.save(r, out + "mesh/" + file + ".res", ResourceSaver.FLAG_COMPRESS)
	return [load(out + "mesh/" + file + ".res"), cut, im]
func chunks(p, full: ImporterMesh, parent):          # 长的东西每 16 米切一段：只画看得到的，每段也分得到自己的灯
	var cells := {}
	for i in full.get_surface_count():
		var a: Array = full.get_surface_arrays(i)
		var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
		var ix: PackedInt32Array = a[Mesh.ARRAY_INDEX]
		var own := {}
		for t in range(0, ix.size(), 3):
			var k := int(floor((v[ix[t]].x + v[ix[t + 1]].x + v[ix[t + 2]].x) / 48.))
			if not own.has(k):own[k] = [{}, PackedInt32Array()]
			var o = own[k]
			var use: Dictionary = o[0]
			for j in 3:
				var q := ix[t + j]
				if not use.has(q):use[q] = use.size()
				o[1].append(use[q])
		for k in own:
			var keys: Array = own[k][0].keys()
			var b := []
			b.resize(Mesh.ARRAY_MAX)
			for c in Mesh.ARRAY_MAX:
				if a[c] == null or c == Mesh.ARRAY_INDEX:continue
				var src = a[c]
				var w: int = src.size() / v.size()
				var dst = src.duplicate()
				dst.resize(keys.size() * w)
				for n in keys.size():
					for e in w:dst[n * w + e] = src[keys[n] * w + e]
				b[c] = dst
			b[Mesh.ARRAY_INDEX] = own[k][1]
			if not cells.has(k):cells[k] = ImporterMesh.new()
			cells[k].add_surface(Mesh.PRIMITIVE_TRIANGLES, b, [], {}, full.get_surface_material(i), full.get_surface_name(i))
	DirAccess.remove_absolute(out + "mesh/" + p.file + ".res")
	for k in cells:
		cells[k].generate_lods(40., 60., [])
		var f: String = out + "mesh/%s_%s.res" % [p.file, str(k).replace("-", "w")]
		ResourceSaver.save(cells[k].get_mesh(), f, ResourceSaver.FLAG_COMPRESS)
		part("%s_%d" % [p.name, k], load(f), parent, p.far)
func part(name_, m, parent, far := 0.):
	var n := MeshInstance3D.new()
	n.name = name_
	n.mesh = m
	if far > 0:n.visibility_range_end = far
	return keep(n, parent)
func box(parent, a: Vector3, b: Vector3, name_ := "盒"):
	var c := CollisionShape3D.new()
	var s := BoxShape3D.new()
	s.size = b - a
	c.shape = s
	c.position = (a + b) * .5
	c.name = name_
	return keep_n(c, parent)
func keep_n(n, parent):
	parent.add_child(n, true)
	n.owner = top
	return n
func slab(parent, p: Vector3, q: Vector3, w: float, t: float, name_, up := true):          # 从 p 到 q 的斜板，上面正好过 p 和 q
	var c := CollisionShape3D.new()
	var s := BoxShape3D.new()
	s.size = Vector3(w, t, p.distance_to(q))
	c.shape = s
	var z := (q - p).normalized()
	var x := Vector3.UP.cross(z).normalized()
	var y := z.cross(x)
	c.transform = Transform3D(Basis(x, y, z), (p + q) * .5 + (-y if up else y) * t * .5)
	c.name = name_
	return keep_n(c, parent)
func many(name_, m, spans: Array, parent, far: float):
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = m
	mm.instance_count = spans.size()
	for i in spans.size():mm.set_instance_transform(i, spans[i])
	var n := MultiMeshInstance3D.new()
	n.multimesh = mm
	n.name = name_
	if far > 0:n.visibility_range_end = far
	return keep_n(n, parent)
func _init():
	cfg = JSON.parse_string(FileAccess.get_file_as_string("res://cfg.json"))
	DirAccess.make_dir_recursive_absolute(out + "mesh")
	DirAccess.make_dir_recursive_absolute(out + "material")
	top = Node3D.new()
	top.name = cfg.name
	top.set_script(load("res://terrain/stations/station.gd"))
	top.set_meta("origin", v3(cfg.origin))
	var g = group("模型")
	var solid := StaticBody3D.new()
	solid.name = "碰撞"
	keep(solid, top)
	for p in cfg.parts:
		var r = mesh(p.src, p.file)
		if p.split:chunks(p, r[2], g)
		else:part(p.name, r[0], g, p.far)
		if p.solid:
			var f := PackedVector3Array()
			for i in r[2].get_surface_count():
				var a: Array = r[2].get_surface_arrays(i)
				for j in a[Mesh.ARRAY_INDEX]:f.append(a[Mesh.ARRAY_VERTEX][j])
			var s := ConcavePolygonShape3D.new()
			s.set_faces(f)
			s.backface_collision = true
			ResourceSaver.save(s, out + "mesh/" + p.file + "_solid.res", ResourceSaver.FLAG_COMPRESS)
			var c := CollisionShape3D.new()
			c.shape = load(out + "mesh/" + p.file + "_solid.res")
			c.name = p.name
			keep(c, solid)
	for b in cfg.floors:box(solid, v3(b[0]), v3(b[1]), "月台面")
	for b in cfg.things:box(solid, v3(b[0]), v3(b[1]), "东西")
	for b in cfg.landings:box(solid, v3(b[0]), v3(b[1]), "楼梯平台")
	for r in cfg.ramps:slab(solid, v3(r["低"]), v3(r["高"]), r["宽"], .30, "楼梯斜面")
	for r in cfg.rails:
		for i in r["线"].size() - 1:
			var a := v3(r["线"][i])
			var b := v3(r["线"][i + 1])
			slab(solid, a, b, .08, r["高"], "栏杆", false)
	# 碎石、盲道、树
	var y = cfg.gravel
	var bal = mesh("件_碎石一段_6.2米", "ballast")[0]
	g = group("碎石")
	for z in y.z:
		for i in range(0, int(y.n), 3):
			var l := []
			for j in range(i, mini(i + 3, int(y.n))):l.append(Transform3D(Basis(), Vector3(6.2 * (j - i), 0, 0)))
			many("一段", bal, l, g, 40.).position = Vector3(y.x0 + 6.2 * i, y.y, z)
	var tile = mesh("件_盲道砖_30厘米", "tactile")
	var tb: AABB = tile[0].get_aabb()
	var tc := Vector3(tb.get_center().x, 0., 2.55 + .1922)
	g = group("盲道")
	for r in cfg.tactile:
		var a := v3(r[0]).min(v3(r[1]))
		var b := v3(r[0]).max(v3(r[1]))
		var nx := int(max(1., round((b.x - a.x) / .30)))
		var nz := int(max(1., round((b.z - a.z) / .3844)))
		for i in range(0, nx, 24):
			var l := []
			for j in range(i, mini(i + 24, nx)):
				for k in nz:l.append(Transform3D(Basis(), Vector3((j - i) * .30, 0, k * .3844) - tc + Vector3(.15, 0, .1922)))
			many("一段", tile[0], l, g, 25.).position = Vector3((a.x + b.x) * .5 - nx * .15 + i * .30, .0, (a.z + b.z) * .5 - nz * .1922)
	g = group("椰枣树_种在地图的地面上")
	var palm := {}
	for t in cfg.trees:
		if not palm.has(t.k):palm[t.k] = mesh("件_椰枣树_%d" % t.k, "palm_%d" % t.k)[0]
		var n = part("椰枣树", palm[t.k], g)
		n.position = v3(t.at)
		n.scale = Vector3.ONE * t.s
		n.set_meta("where", t.where)
	# 路灯
	g = group("路灯")
	var lm = mesh(cfg.lamp.src, "lamp", "", "lamp")[0]
	for p in cfg.lamp.at:
		var n = part("路灯", lm, g)
		n.position = v3(p)
		var o := OmniLight3D.new()
		o.name = "灯光"
		o.position = Vector3(0, cfg.lamp.h, 0)
		o.light_color = Color(cfg.lamp.color)
		o.omni_range = cfg.lamp.range
		o.set_meta("energy", cfg.lamp.energy)
		o.visible = false
		o.distance_fade_enabled = true
		o.distance_fade_begin = 55.
		o.distance_fade_length = 15.
		keep(o, n)
		box(solid, v3(p) + Vector3(-.2, 0, -.2), v3(p) + Vector3(.2, 2., .2), "路灯")
	g = group("藏起来的灯")          # 棚下、穿堂、桥里的暖光，晚上才亮
	for p in cfg.glow:
		var o := OmniLight3D.new()
		o.name = "灯光"
		o.position = Vector3(p[0], p[1], p[2])
		o.light_color = Color(cfg.lamp.color)
		o.omni_range = p[4]
		o.set_meta("energy", p[3])
		o.visible = false
		o.distance_fade_enabled = true
		o.distance_fade_begin = 45.
		o.distance_fade_length = 12.
		keep_n(o, g)
	# 牌子和时钟
	g = group("牌子")
	var font := SystemFont.new()
	font.font_names = PackedStringArray(["Microsoft YaHei", "Noto Sans CJK SC", "PingFang SC"])
	font.font_weight = 600
	ResourceSaver.save(font, out + "material/sign_font.tres")
	font = load(out + "material/sign_font.tres")
	var glow_mat := StandardMaterial3D.new()
	glow_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	glow_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	glow_mat.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	glow_mat.albedo_color = Color("a88a5c")
	ResourceSaver.save(glow_mat, out + "material/sign_light.tres")
	glow_mat = load(out + "material/sign_light.tres")
	for s in cfg.signs:
		var l := Label3D.new()
		l.text = s[0]
		l.font = font
		l.font_size = 96
		l.outline_size = 0
		l.pixel_size = s[5] / 96.
		l.modulate = Color("46665a")
		l.double_sided = false
		l.shaded = true
		l.render_priority = 2
		l.name = "字"
		l.rotation.y = deg_to_rad(s[4])
		l.position = Vector3(s[1], s[2], s[3]) + Vector3.BACK.rotated(Vector3.UP, l.rotation.y) * .008
		keep_n(l, g)
		if s[0].contains("Station"):continue
		var k: Array = {.5:[5.0, .74, -.0825], .22:[2.0, .41, -.055], .2:[1.02, .30, 0.]}[s[5]]          # 晚上照亮牌子的光：只在天黑时叠一层暖色
		var lit := MeshInstance3D.new()
		lit.name = "光板"
		lit.mesh = QuadMesh.new()
		lit.mesh.size = Vector2(k[0], k[1])
		lit.mesh.material = glow_mat
		lit.rotation.y = l.rotation.y
		lit.position = Vector3(s[1], s[2] + k[2], s[3]) + Vector3.BACK.rotated(Vector3.UP, l.rotation.y) * .003
		lit.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		lit.visibility_range_end = 70.
		lit.visible = false
		keep_n(lit, g)
	g = group("时钟的针")
	var ink := StandardMaterial3D.new()
	ink.albedo_color = Color("3b3836")
	ink.roughness = .6
	for c in cfg.clocks:
		var f := Node3D.new()
		f.name = "钟"
		f.position = Vector3(c[0], c[1], c[2])
		f.rotation.y = deg_to_rad(c[3])
		keep_n(f, g)
		for h in [[.52, .075, 12.], [.80, .05, 1.]]:
			var b := BoxMesh.new()
			b.size = Vector3(c[4] * h[1], c[4] * h[0], .006)
			b.material = ink
			var p := Node3D.new()
			p.name = "针"
			p.position.z = .016 + (.008 if h[2] < 2. else 0.)
			keep_n(p, f)
			var m := MeshInstance3D.new()
			m.mesh = b
			m.position.y = b.size.y * .42
			keep_n(m, p)
			var q := MeshInstance3D.new()
			q.name = "转"
			p.remove_child(m)
			m.owner = null
			q.set_meta("turn", h[2])
			keep_n(q, p)
			keep_n(m, q)
	for l in cfg.lifts:lift(l)
	var pk := PackedScene.new()
	assert(pk.pack(top) == OK)
	print("存 ", ResourceSaver.save(pk, out + "station.tscn"), " 节点 ", top.find_children("*", "", true, false).size())
	top.free()
	quit()
func area(parent, name_, a: Vector3, b: Vector3):
	var r := Area3D.new()
	r.name = name_
	r.monitorable = false
	r.collision_mask = 0xFFFFFFFF
	keep(r, parent)
	box(r, a.min(b), a.max(b))
func lift(l):
	var c := v3(l.at)
	var z: float = l.door          # 一楼的门朝 +Z 还是 -Z；二楼的门朝 -X
	var n = group("电梯_%d" % l.id)
	n.set_script(load("res://terrain/stations/lift.gd"))
	n.position = c
	n.rise = cfg.rise
	var car := AnimatableBody3D.new()
	car.name = "轿厢"
	car.sync_to_physics = false
	keep(car, n)
	var r = mesh("lift/%d_轿厢" % l.id, "lift_%d_car" % l.id, "glass", "", c)
	part("外壳", r[0], car)
	var v: PackedVector3Array = r[1][Mesh.ARRAY_VERTEX]
	var bb := AABB(v[0] - c, Vector3.ZERO)
	for p in v:bb = bb.expand(p - c)
	var nn: Vector3 = r[1][Mesh.ARRAY_NORMAL][0]
	var q := QuadMesh.new()
	var right := Vector3.UP.cross(nn)
	q.size = Vector2(absf(bb.size.dot(right)), bb.size.y)
	var gl := MeshInstance3D.new()
	gl.name = "镜子"
	gl.mesh = q
	gl.transform = Transform3D(Basis(right, Vector3.UP, nn), bb.get_center() + nn * .002)
	var mm := ShaderMaterial.new()
	mm.shader = load("res://terrain/stations/mirror.gdshader")
	mm.set_shader_parameter("size", q.size)
	if ResourceLoader.exists(out + "material/mirror_still.res"):mm.set_shader_parameter("still", load(out + "material/mirror_still.res"))
	mm.resource_local_to_scene = true
	gl.material_override = mm
	keep(gl, car)
	var la := OmniLight3D.new()
	la.name = "轿厢灯"
	la.position = Vector3(-.2, 2.15, 0)
	la.light_color = Color("ffe9c8")
	la.light_energy = .32
	la.omni_range = 2.6
	keep(la, car)
	# 轿厢的碰撞：地、顶、两面整墙、两面有门的墙
	var x0 := -1.05
	var x1 := .64
	var za := -.64 * z
	var zb := 1.05 * z
	var t := .05
	var w := func(a: Vector3, b: Vector3, k):box(car, a.min(b), a.max(b), k)
	w.call(Vector3(x0, -.06, za), Vector3(x1, .0, zb), "地")
	w.call(Vector3(x0, 2.30, za), Vector3(x1, 2.37, zb), "顶")
	w.call(Vector3(x1 - t, 0, za), Vector3(x1, 2.3, zb), "墙")
	w.call(Vector3(x0, 0, za), Vector3(x1, 2.3, za + t * z), "墙")
	w.call(Vector3(x0, 0, zb - t * z), Vector3(-.55, 2.3, zb), "门边")
	w.call(Vector3(.55, 0, zb - t * z), Vector3(x1, 2.3, zb), "门边")
	w.call(Vector3(x0, 0, .55 * z), Vector3(x0 + t, 2.3, zb), "门边")
	w.call(Vector3(x0, 0, -.55 * z), Vector3(x0 + t, 2.3, za), "门边")
	# 接在一起的门坎，轮椅过得去
	w.call(Vector3(-.55, -.06, zb), Vector3(.55, 0., 1.15 * z), "门坎")
	area(car, "里面", Vector3(-.85, .1, -.5 * z), Vector3(.5, 1.9, .85 * z))
	area(car, "门缝_0", Vector3(-.5, .05, 1.0 * z), Vector3(.5, 1.9, 1.22 * z))
	area(car, "门缝_1", Vector3(-1.22, .05, -.5), Vector3(-1.0, 1.9, .5))
	var rope = part("缆绳", mesh("lift/%d_缆绳" % l.id, "lift_%d_rope" % l.id, "", "", c + Vector3(0, l.top, 0))[0], n)
	rope.position.y = l.top
	n.rope_top = l.top
	area(n, "厅门口_0", Vector3(-.75, .1, 1.35 * z), Vector3(.75, 1.9, 3.0 * z))
	area(n, "厅门口_1", Vector3(-3.0, cfg.rise + .1, -.75), Vector3(-1.35, cfg.rise + 1.9, .75))
	for k in l.slide:
		var s: PackedStringArray = k.split("_")
		var lv := int(s[1]) - 1
		var inner := s[2] == "轿"
		var m = mesh("lift/" + k, "lift_%d_%d_%s_%s" % [l.id, lv + 1, "car" if inner else "hall", "r" if s[3] == "右" else "l"], "", "", c)[0]
		var b := AnimatableBody3D.new()
		b.name = ("一楼" if lv == 0 else "二楼") + s[2] + "门" + s[3]
		b.sync_to_physics = false
		b.set_meta("level", lv)
		b.set_meta("slide", v3(l.slide[k]))
		keep(b, car if inner else n)
		part("门扇", m, b)
		var e: AABB = m.get_aabb()
		box(b, e.position, e.end)
