extends SceneTree
# 把细模型、材质、碰撞、灯、牌子、电梯拼成一个 Godot 场景：Godot --headless -s build.gd
var out := ""
var src := ""
var cfg
var top: Node3D
var mats := {}
const ROUGH := {"wood":.80,"board":.82,"stone":.92,"rough":.95,"paint":.62,"brick":.9,"ashlar":.92}
func v3(a) -> Vector3:return Vector3(a[0],a[1],a[2])
const BAKED := 1 << 10          # 第 11 层
func keep(n, parent):
	parent.add_child(n)
	n.owner = top
	return n
func group(name_, parent = null):
	var g := Node3D.new()
	g.name = name_
	return keep(g, parent if parent else top)
func material(m, tag := ""):
	var full: String = tag + m.resource_name
	if mats.has(full):return mats[full]
	var k: String = m.resource_name if tag in ["in_", "ho_", "cl_"] else full
	var r
	var glow: bool = k == "lamp_paper" or m.resource_name.begins_with("光")
	if true:
		r = ShaderMaterial.new()
		r.shader = load("res://terrain/stations/" + {"glass":"pane","leaf":"foliage","glass_clear":"clear"}.get(k,"coat") + ".gdshader")
		if m is BaseMaterial3D and m.albedo_texture:
			var im: Image = m.albedo_texture.get_image()
			if im.is_compressed():im.decompress()
			im.generate_mipmaps()
			ResourceSaver.save(ImageTexture.create_from_image(im), out + "mesh/" + k + "_grain.res", ResourceSaver.FLAG_COMPRESS)
			r.set_shader_parameter("grain_tex", load(out + "mesh/" + k + "_grain.res"))
			r.set_shader_parameter("grained", cfg.get("grained", 1.))
		if k in ROUGH:r.set_shader_parameter("mottle", {"stone":.05,"rough":.06,"paint":.028}.get(k, .012) * float(cfg.get("calm", 1.)))
		elif k not in ["glass","glass_clear","leaf","lamp_paper"]:
			r.set_shader_parameter("painted", 0.)
			r.set_shader_parameter("mottle", .03)
			var hx: String = cfg.lamp.colors.get(m.resource_name, "")
			assert(hx != "", m.resource_name)
			var hc := Color(hx)
			r.set_shader_parameter("tint", Vector3(hc.r, hc.g, hc.b))
		if cfg.has("shade_tint") and not k in ["glass","glass_clear","leaf","paint"]:r.set_shader_parameter("shade_tint", Vector3(cfg.shade_tint[0], cfg.shade_tint[1], cfg.shade_tint[2]))
		if tag == "cl_":r.set_shader_parameter("shade_tint", Vector3(cfg.cloth_tint[0], cfg.cloth_tint[1], cfg.cloth_tint[2]))          # 麻布棚：太阳透得过来，底下不会灰
		if glow:r.set_shader_parameter("glow", 1.)
		if tag == "ho_" and k == "glass_clear":
			r.set_shader_parameter("room", 1.)
			if cfg.has("facade"):r.set_shader_parameter("facade", cfg.facade)
		if tag == "in_" and not k.begins_with("glass"):r.set_shader_parameter("indoor", 1.)
		if glow or k.begins_with("glass") or tag == "in_":r.set_shader_parameter("daylight", 1.)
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
	r.resource_name = full
	var path: String = out + "material/" + {"lamp":"lamp_"}.get(tag,"") + (full if tag in ["","in_"] else str(mats.size())) + ".tres"
	ResourceSaver.save(r, path)
	mats[full] = load(path)
	return mats[full]
func mesh(file_in: String, file: String, skip := "", tag := "", shift := Vector3.ZERO):
	var d := GLTFDocument.new()
	var s := GLTFState.new()
	assert(d.append_from_file(src + file_in + ".glb", s) == OK)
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
	if not ("的底" in file or "的底" in file_in or "屋里的墙" in file or "屋里的墙" in file_in):im.generate_lods(40., 60., [])          # 屋里的墙不做简化，不然远看墙角会发脏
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
			var k := int(floor((v[ix[t]][cfg.along] + v[ix[t + 1]][cfg.along] + v[ix[t + 2]][cfg.along]) / 48.))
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
		var made = part("%s_%d" % [p.name, k], load(f), parent, p.far, p.get("near", 0.))
		var fine = parent.get_node_or_null("%s_%d" % [p.name.trim_prefix("远看_"), k]) if p.name.begins_with("远看_") else null
		if fine:made.custom_aabb = fine.mesh.get_aabb()          # 跟细的那块同一个中心，换的时候才不会两块都不见
func part(name_, m, parent, far := 0., near := 0.):
	var n := MeshInstance3D.new()
	n.name = name_
	n.mesh = m
	if far > 0:n.visibility_range_end = far
	if near > 0:n.visibility_range_begin = near
	if name_.begins_with("护栏") or name_.ends_with("的细梁") or name_ == "远看的瓦" or name_ == "大树叶":n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF          # 细栏杆、玻璃顶的细梁不投影子，地面和墙才安静
	if name_.begins_with("屋里的墙") or name_.begins_with("桥里的墙"):n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED          # 墙外面的细缝会漏进几点阳光，里面的墙也挡一道
	if name_ == "大树影" or name_.begins_with("栏杆影"):n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY          # 叶子一片片投影会碎，用一份粗的树冠投整片影子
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
func mesh_faces(name_: String) -> PackedVector3Array:
	var d := GLTFDocument.new()
	var st := GLTFState.new()
	assert(d.append_from_file(src + name_ + ".glb", st) == OK)
	var n = d.generate_scene(st)
	var f := PackedVector3Array()
	for m in n.find_children("*", "MeshInstance3D", true, false):f.append_array(m.mesh.get_faces())
	n.free()
	return f
func lay(name_: String, m, at: Array, per: int, far: float, local: Vector3):          # at：[x,y,z,绕Y转多少度]
	var g = group(name_)
	for i in range(0, at.size(), per):
		var o := Vector3(at[i][0], at[i][1], at[i][2])
		var l := []
		for j in range(i, mini(i + per, at.size())):
			if Vector3(at[j][0], at[j][1], at[j][2]).distance_to(o) > per * 7.:break
			var b := Basis(Vector3.UP, deg_to_rad(at[j][3]))
			l.append(Transform3D(b, Vector3(at[j][0], at[j][1], at[j][2]) - o + b * local))
		many("一段", m, l, g, far).position = o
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
	cfg = JSON.parse_string(FileAccess.get_file_as_string("res://cfg_%s.json" % OS.get_cmdline_user_args()[0]))
	out = "res://terrain/stations/%s/" % cfg.id
	src = "res://src_%s/" % cfg.id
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
		var r = mesh(p.src, p.file, "", "cl_" if p.get("cloth", false) else "in_" if p.get("indoor", false) else ("ho_" if p.file in cfg.get("facade_on", ["houses"]) else ""))
		if p.split:chunks(p, r[2], g)
		else:part(p.name, r[0], g, p.far, p.near)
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
	if cfg.has("mirrors"):          # 屋里的镜子：六面图算倒影
		var mr := ShaderMaterial.new()
		mr.shader = load("res://terrain/stations/mirror_room.gdshader")
		for k in ["day", "night"]:
			if not FileAccess.file_exists("res://镜_%s.png" % k):continue
			ResourceSaver.save(ImageTexture.create_from_image(Image.load_from_file("res://镜_%s.png" % k)), out + "material/mirror_%s.res" % k, ResourceSaver.FLAG_COMPRESS)
			mr.set_shader_parameter(k, load(out + "material/mirror_%s.res" % k))
		mr.set_shader_parameter("daylight", 1.)
		mr.set_shader_parameter("split", cfg.mirrors.split)
		for k in ["lo", "hi", "eye"]:mr.set_shader_parameter(k, PackedVector3Array([v3(cfg.mirrors[k][0]), v3(cfg.mirrors[k][1])]))
		ResourceSaver.save(mr, out + "material/mirror_room.tres")
		for n in g.find_children("镜子*", "MeshInstance3D", true, false):n.material_override = load(out + "material/mirror_room.tres")
	for n in g.find_children("*", "GeometryInstance3D", true, false):n.layers = BAKED          # 灯光已经烘在模型里（UV2），现场的灯只照人和别的东西
	var col = mesh_faces("碰撞")
	var cs := ConcavePolygonShape3D.new()
	cs.set_faces(col)
	cs.backface_collision = true
	ResourceSaver.save(cs, out + "mesh/walk_solid.res", ResourceSaver.FLAG_COMPRESS)
	var cn := CollisionShape3D.new()
	cn.shape = load(out + "mesh/walk_solid.res")
	cn.name = "地面_楼梯_栏杆"
	keep(cn, solid)
	for b in cfg.things:box(solid, v3(b[0]), v3(b[1]), "东西")
	# 碎石、盲道
	lay("碎石", mesh("件_碎石一段_6.2米", "ballast")[0], cfg.ballast, 3, 40., Vector3.ZERO)
	if cfg.tactile.size():lay("盲道", mesh("件_盲道砖_30厘米", "tactile")[0], cfg.tactile, 24, 25., Vector3(-.15, 0, -2.742))
	if cfg.has("marks"):
		g = group("给地图放的东西")
		for m in cfg.marks:
			var n := Marker3D.new()
			n.name = m[0]
			n.position = Vector3(m[1], m[2], m[3])
			keep_n(n, g)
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
		o.light_cull_mask = 0xFFFFF & ~BAKED
		o.distance_fade_enabled = true
		o.distance_fade_begin = 55.
		o.distance_fade_length = 15.
		keep(o, n)
		n.rotation.y = deg_to_rad(p[3] if p.size() > 3 else 0.)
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
		o.light_cull_mask = 0xFFFFF & ~BAKED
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
	for s in cfg.signs:          # [字, x, 高, z, 朝, 字高, 颜色, [牌宽, 牌高, 牌中心比字低多少]]
		var l := Label3D.new()
		l.text = s[0]
		l.font = font
		l.font_size = 96
		l.outline_size = 0
		l.pixel_size = s[5] / 96.
		l.modulate = Color(s[6])
		l.double_sided = false
		l.shaded = true
		l.render_priority = 2
		l.name = "字"
		l.rotation.y = deg_to_rad(s[4])
		l.position = Vector3(s[1], s[2], s[3]) + Vector3.BACK.rotated(Vector3.UP, l.rotation.y) * .008
		keep_n(l, g)
		if s.size() < 8:continue
		var lit := MeshInstance3D.new()          # 晚上照亮牌子的光：只在天黑时叠一层暖色
		lit.name = "光板"
		lit.mesh = QuadMesh.new()
		lit.mesh.size = Vector2(s[7][0], s[7][1])
		lit.mesh.material = glow_mat
		lit.rotation.y = l.rotation.y
		lit.position = Vector3(s[1], s[2] - s[7][2], s[3]) + Vector3.BACK.rotated(Vector3.UP, l.rotation.y) * .003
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
func lift(l):          # l.a = 一楼门朝哪边，l.b = 二楼门朝哪边（单位方向）；l.face = 井中心到门前地面多远；l.w = 净门洞
	var c := v3(l.at)
	var dirs := [Vector3(l.a[0], 0, l.a[1]), Vector3(l.b[0], 0, l.b[1])]
	var n = group("电梯_%d" % l.id)
	n.set_script(load("res://terrain/stations/lift.gd"))
	n.position = c
	n.rise = l.rise
	n.travel_time = clampf(l.rise * 1.3, 4., 8.)
	var car := AnimatableBody3D.new()
	car.name = "轿厢"
	car.sync_to_physics = false
	keep(car, n)
	var r = mesh("lift/%d_轿厢" % l.id, "lift_%d_car" % l.id, "glass" if l.mirror else "", "", c)
	part("外壳", r[0], car)
	if l.mirror:
		var v: PackedVector3Array = r[1][Mesh.ARRAY_VERTEX]
		var bb := AABB(v[0] - c, Vector3.ZERO)
		for p in v:bb = bb.expand(p - c)
		var nn: Vector3 = r[1][Mesh.ARRAY_NORMAL][0]
		var q := QuadMesh.new()
		var right := Vector3.UP.cross(nn).normalized()
		var size := Vector2.ZERO
		for p in v:size = size.max(Vector2(absf((p - c - bb.get_center()).dot(right)), absf(p.y - c.y - bb.get_center().y)) * 2.)
		q.size = size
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
	# 量出轿厢的四面，按门的方向做碰撞
	var ax: Vector3 = dirs[0]
	var side := Vector3.UP.cross(ax)
	var lo := Vector2(INF, INF)
	var hi := -lo
	for i in r[2].get_surface_count():
		for p in r[2].get_surface_arrays(i)[Mesh.ARRAY_VERTEX]:
			if p.y < .2 or p.y > 2.2:continue
			var q := Vector2(p.dot(ax), p.dot(side))
			lo = lo.min(q)
			hi = hi.max(q)
	var mid := ax * (lo.x + hi.x) * .5 + side * (lo.y + hi.y) * .5
	var la := OmniLight3D.new()
	la.name = "轿厢灯"
	la.position = mid + Vector3(0, 2.15, 0)
	la.light_color = Color("ffe9c8")
	la.light_energy = .32
	la.omni_range = 2.6
	keep(la, car)
	var turn := Basis(side, Vector3.UP, ax)          # 盒子的 x = side，z = 一楼门的方向
	var w := func(s0, s1, y0, y1, a0, a1, name_):
		var k := CollisionShape3D.new()
		k.shape = BoxShape3D.new()
		k.shape.size = Vector3(s1 - s0, y1 - y0, a1 - a0)
		k.transform = Transform3D(turn, side * (s0 + s1) * .5 + Vector3.UP * (y0 + y1) * .5 + ax * (a0 + a1) * .5)
		k.name = name_
		keep_n(k, car)
	w.call(lo.y, hi.y, -.06, 0., lo.x, hi.x, "地")
	w.call(lo.y, hi.y, 2.30, 2.37, lo.x, hi.x, "顶")
	var t := .05
	var h: float = l.w * .5
	for e in [[1, hi.x - t, hi.x], [-1, lo.x, lo.x + t]]:
		var open := false
		for d in dirs:open = open or d.dot(ax) * e[0] > .5
		if not open:w.call(lo.y, hi.y, 0., 2.3, e[1], e[2], "墙")
		else:
			w.call(lo.y, -h, 0., 2.3, e[1], e[2], "门边")
			w.call(h, hi.y, 0., 2.3, e[1], e[2], "门边")
			w.call(-h, h, -.06, 0., minf(e[1], e[0] * l.face), maxf(e[2], e[0] * l.face), "门坎")
	for e in [[1, hi.y - t, hi.y], [-1, lo.y, lo.y + t]]:
		var open := false
		for d in dirs:open = open or d.dot(side) * e[0] > .5
		if not open:w.call(e[1], e[2], 0., 2.3, lo.x, hi.x, "墙")
		else:
			w.call(e[1], e[2], 0., 2.3, lo.x, -h, "门边")
			w.call(e[1], e[2], 0., 2.3, h, hi.x, "门边")
			w.call(minf(e[1], e[0] * l.face), maxf(e[2], e[0] * l.face), -.06, 0., -h, h, "门坎")
	var zone := func(parent, name_, d: Vector3, d0: float, d1: float, half: float, y: float):          # 站人的范围：沿 d 方向 d0 到 d1
		var k = Area3D.new()
		k.name = name_
		k.monitorable = false
		k.collision_mask = 0xFFFFFFFF
		keep(k, parent)
		var q := CollisionShape3D.new()
		q.shape = BoxShape3D.new()
		q.shape.size = Vector3(half * 2., 1.8, d1 - d0)
		q.transform = Transform3D(Basis(Vector3.UP.cross(d), Vector3.UP, d), d * (d0 + d1) * .5 + Vector3.UP * (y + 1.))
		keep_n(q, k)
	var inn := Area3D.new()
	inn.name = "里面"
	inn.monitorable = false
	inn.collision_mask = 0xFFFFFFFF
	keep(inn, car)
	var ib := CollisionShape3D.new()
	ib.shape = BoxShape3D.new()
	ib.shape.size = Vector3(hi.y - lo.y - .5, 1.8, hi.x - lo.x - .5)
	ib.transform = Transform3D(turn, mid + Vector3.UP)
	keep_n(ib, inn)
	for k in 2:
		var edge := 0.
		for p in [lo.x, hi.x]:edge = maxf(edge, p * ax.dot(dirs[k]))
		for p in [lo.y, hi.y]:edge = maxf(edge, p * side.dot(dirs[k]))
		zone.call(car, "门缝_%d" % k, dirs[k], edge - .06, l.face - .02, l.w * .5 - .05, 0.)
		zone.call(n, "厅门口_%d" % k, dirs[k], l.face + .05, l.face + 1.7, .75, l.rise * k)
	if l.rope:
		var rope = part("缆绳", mesh("lift/%d_缆绳" % l.id, "lift_%d_rope" % l.id, "", "", c + Vector3(0, l.top, 0))[0], n)
		rope.position.y = l.top
	n.rope_top = l.top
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
		var k2 := CollisionShape3D.new()          # 斜着的车站也贴着门扇
		k2.shape = m.create_convex_shape(true, true)
		keep_n(k2, b)
