extends SceneTree
var G := ""
var HOMES: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("/室内/gd/homes9.json"))
var HID := "2012"
var EN := {}
var B := ""
const S := "res://rooms/shared/"
var R := ""
var mats := {}
var done := {}
func csv() -> Array:
	var f := FileAccess.open(G + "色号.csv", FileAccess.READ); var r := []
	var h := f.get_csv_line()
	while not f.eof_reached():
		var l := f.get_csv_line()
		if l.size() > 9: r.append(l)
	return r
func vol(path: String, d: Array) -> ImageTexture3D:
	var b := FileAccess.get_file_as_bytes(path); var im: Array[Image] = []; var n: int = d[1] * d[2] * 12
	for i in d[0]:
		var q := Image.create_from_data(d[2], d[1], false, Image.FORMAT_RGBF, b.slice(i * n, (i + 1) * n)); q.convert(Image.FORMAT_RGBAH); q.flip_y(); q.flip_y(); im.append(q)
	var t := ImageTexture3D.new(); t.create(Image.FORMAT_RGBAH, d[2], d[1], d[0], false, im); return t
const SAME := 0.0012      # 跟三家里面共用的那一件一模一样，就用那一件，不再放一份
var same := {}
func mp(k: String) -> String: return B + "mesh/" + file_id(k) + ".res"
func op(k: String) -> String: return B + "obj/" + file_id(k) + ".tscn"
func own(k: String) -> bool: return k.contains("_T8") or k.contains("_T9")
func shared_like(key: String, am: ArrayMesh) -> bool:
	var q := S + "mesh/" + file_id(key) + ".res"
	if own(key) or not ResourceLoader.exists(q): return false
	var o: ArrayMesh = load(q); var a := o.get_aabb(); var b := am.get_aabb()
	if (a.position - b.position).length() > SAME or (a.size - b.size).length() > SAME or o.get_surface_count() != am.get_surface_count(): return false
	for i in o.get_surface_count():
		if o.surface_get_material(i) == null or o.surface_get_material(i).resource_name != am.surface_get_material(i).resource_name or o.surface_get_array_index_len(i) != am.surface_get_array_index_len(i): return false
	return true
func file_id(k: String) -> String: return k.replace(".", "_")
func _init() -> void:
	if OS.get_environment("HID") != "": HID = OS.get_environment("HID")
	EN = HOMES[HID].dirs; B = "res://rooms/qiaotou_%s/" % HID
	for q in [B + "mat", B + "mesh", B + "obj"]: DirAccess.make_dir_recursive_absolute(q)
	var only := OS.get_environment("ROOMS").split(",")
	if only[0] != "-":
		for q in (EN.keys() if only[0] == "" else Array(only)): one(q)
	house(); quit()
func house() -> void:
	var h := Node3D.new(); h.name = "inside_" + HID; h.set_script(load("res://rooms/qiaotou_2012/inside.gd"))
	for q in EN:
		var p: String = B + EN[q] + "/" + EN[q] + ".tscn"
		if ResourceLoader.exists(p): var n: Node3D = load(p).instantiate(); h.add_child(n); n.owner = h; n.position.y = HOMES[HID].plan.rooms[q][4]
	var ps := PackedScene.new(); ps.pack(h); ResourceSaver.save(ps, B + "inside_" + HID + ".tscn")
func one(RI: String) -> void:
	G = "/室内/k/give/" + RI + "/"; R = B + EN[RI] + "/"; DirAccess.make_dir_recursive_absolute(R)
	var sh1: Shader = load(S + "room.gdshader")
	for l in csv():
		var k: String = l[0]; var m: Material
		if mats.has(k): continue
		if ResourceLoader.exists(S + "mat/" + k + ".tres"): mats[k] = load(S + "mat/" + k + ".tres"); continue
		printerr("自己的材质 ", k)
		if k == "glass":
			var g := StandardMaterial3D.new(); g.albedo_color = Color(0.97, 0.99, 0.98, 0.07); g.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; g.roughness = 0.05; g.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; g.cull_mode = BaseMaterial3D.CULL_DISABLED; m = g
		elif k == "flame":
			var fs := ShaderMaterial.new(); fs.shader = load(S + "flame.gdshader"); m = fs
		else:
			var s := ShaderMaterial.new(); var thin := k.begins_with("纱_") or k in ["leaf", "leaf2", "dry"]
			s.shader = sh1
			if l[8] != "": s.set_shader_parameter("albedo_tex", load(S + "tex/" + l[8]))
			if l[9] != "": s.set_shader_parameter("normal_tex", load(S + "tex/" + l[9])); s.set_shader_parameter("normal_depth", float(l[10]))
			s.set_shader_parameter("metal", 1.0 if float(l[6]) > 0.5 else 0.0)
			s.set_shader_parameter("gloss", clampf(1.0 - float(l[5]) * 2.2, 0.0, 1.0))
			s.set_shader_parameter("thin", 1.0 if k.begins_with("纱_") else (0.6 if thin else 0.0))
			if k in ["glow", "bulb"]:
				s.set_shader_parameter("glow", Color("#ff9a3c") if k == "glow" else Color("#ffe0a8")); s.set_shader_parameter("glow_power", 1.2)
			m = s
		m.resource_name = k; var p := B + "mat/" + k + ".tres"; ResourceSaver.save(m, p); mats[k] = load(p)
	var J: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(G + "位置.json"))
	# 每种东西：模型 + 碰撞 + 一个小场景
	var meshes := {}; var tri := 0; var tri2 := 0; var info: Dictionary = J["每件"]
	var rows: Array = J["东西"]; var hits := {}
	for r in rows: hits[r["东西"]] = r["挡人"]
	for key in info:
		if done.has(key): continue
		done[key] = true
		var d := GLTFDocument.new(); var st := GLTFState.new(); var e := d.append_from_file(G + "模型/" + key + ".gltf", st)
		if e != OK: printerr("读不了 ", key); continue
		if OS.get_environment("DBG") != "": printerr(key)
		var root := d.generate_scene(st); var mi: MeshInstance3D = root.find_children("*", "MeshInstance3D", true, false)[0] if root.find_children("*", "MeshInstance3D", true, false).size() else root
		var im := ImporterMesh.new()
		for i in mi.mesh.get_surface_count():
			var t := SurfaceTool.new(); t.create_from(mi.mesh, i); t.generate_tangents(); var mn: String = mi.mesh.surface_get_material(i).resource_name
			if not mats.has(mn): printerr("没有材质 ", mn, " ", key)
			im.add_surface(Mesh.PRIMITIVE_TRIANGLES, t.commit_to_arrays(), [], {}, mats[mn], mn)
			tri += t.commit_to_arrays()[Mesh.ARRAY_INDEX].size() / 3
		if OS.get_environment("DBG") != "": printerr("a")
		if not own(key): im.generate_lods(25, 60, [])      # 墙地顶的顶点带着影子，不能减
		# 看不出差别的细面先减掉：差不到 1 毫米的那一级当作最近的样子，再算远的
		var im2 := ImporterMesh.new(); var cut := false
		for i in im.get_surface_count():
			var ar := im.get_surface_arrays(i); var best := -1
			for l in im.get_surface_lod_count(i): if im.get_surface_lod_size(i, l) <= 0.0010 and im.get_surface_lod_indices(i, l).size() > 36: best = l
			if best >= 0: ar[Mesh.ARRAY_INDEX] = im.get_surface_lod_indices(i, best); cut = true
			var rest := {}
			for l in range(best + 1, im.get_surface_lod_count(i)): rest[im.get_surface_lod_size(i, l)] = im.get_surface_lod_indices(i, l)
			tri2 += ar[Mesh.ARRAY_INDEX].size() / 3
			im2.add_surface(Mesh.PRIMITIVE_TRIANGLES, ar, [], rest, im.get_surface_material(i), im.get_surface_name(i))
		if OS.get_environment("DBG") != "": printerr("b", cut)
		if cut: im = im2
		var am := im.get_mesh(); am.resource_name = key
		for i in am.get_surface_count(): am.surface_set_material(i, mats[mi.mesh.surface_get_material(i).resource_name])
		if shared_like(key, am): am = load(S + "mesh/" + file_id(key) + ".res"); same[key] = true
		else: ResourceSaver.save(am, mp(key), ResourceSaver.FLAG_COMPRESS); am = load(mp(key))
		var o := Node3D.new(); o.name = key.validate_node_name(); var v := MeshInstance3D.new(); v.name = "样子"; v.mesh = am; o.add_child(v)
		var big: float = am.get_aabb().size[am.get_aabb().get_longest_axis_index()]
		if big < 0.30 and not key.begins_with("动_"): v.visibility_range_end = 14.0; v.visibility_range_end_margin = 1.0
		if big < 0.30 and not key.begins_with("动_"): v.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if key.begins_with("墙_") or key.begins_with("顶"): v.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED
		v.owner = o
		if key.begins_with("动_滑门"):
			var b := AnimatableBody3D.new(); b.name = "门碰撞"; b.sync_to_physics = false; o.add_child(b); b.owner = o; var c := CollisionShape3D.new(); c.name = "盒"; var q := BoxShape3D.new(); var bb := am.get_aabb(); q.size = Vector3(bb.size.x, 2.12, .05); c.shape = q; c.position = Vector3(bb.get_center().x, 1.06, .025); b.add_child(c); c.owner = o
		if key.begins_with("动_室内门"):
			var b := AnimatableBody3D.new(); b.name = "门碰撞"; b.sync_to_physics = false; o.add_child(b); b.owner = o; var c := CollisionShape3D.new(); c.name = "盒"; var q := BoxShape3D.new(); q.size = Vector3(.90, 2.16, .05); c.shape = q; c.position = Vector3(.45, 1.085, .004); b.add_child(c); c.owner = o
		if hits[key] and not key.begins_with("墙_") and not key.begins_with("地_"):
			var b := StaticBody3D.new(); b.name = "碰撞"; o.add_child(b); b.owner = o; var c := CollisionShape3D.new(); c.name = "盒"; var q := BoxShape3D.new(); var bb := am.get_aabb(); q.size = bb.size; c.shape = q; c.position = bb.get_center(); b.add_child(c); c.owner = o
		var ps := PackedScene.new(); ps.pack(o); ResourceSaver.save(ps, op(key)); o.free(); root.free()
	# 房间
	var d3: Array = JSON.parse_string(FileAccess.get_file_as_string("/室内/gd/vol_" + RI + ".json"))
	ResourceSaver.save(vol("/室内/gd/l0_" + RI + ".bin", d3), R + "light_l0.res", ResourceSaver.FLAG_COMPRESS); ResourceSaver.save(vol("/室内/gd/l1_" + RI + ".bin", d3), R + "light_l1.res", ResourceSaver.FLAG_COMPRESS)
	var room := Node3D.new(); room.name = RI + "_" + str(J["房间"]); var L: Array = J["光盒"]; var H: float = J["净高"]; room.set_script(load(S + "room.gd")); room.set("light_l0", load(R + "light_l0.res")); room.set("light_l1", load(R + "light_l1.res")); room.set("box_min", Vector3(L[0], 0, L[1])); room.set("box_size", Vector3(L[2] - L[0], H, L[3] - L[1]))
	room.set("ref_light", J["亮度"]); var wp: Array = J["主窗"]; room.set("window_pos", Vector3(wp[0], wp[2], wp[1]))
	if FileAccess.file_exists("/室内/gd/fm_" + RI + ".json"):
		var fj: Array = JSON.parse_string(FileAccess.get_file_as_string("/室内/gd/fm_" + RI + ".json")); var fi := Image.create_from_data(int(fj[0]), int(fj[1]), false, Image.FORMAT_RGBA8, FileAccess.get_file_as_bytes("/室内/gd/fm_" + RI + ".bin"))
		var ft := ImageTexture.create_from_image(fi); ResourceSaver.save(ft, R + "floor_map.res", ResourceSaver.FLAG_COMPRESS); room.set("floor_map", load(R + "floor_map.res")); room.set("floor_rect", Vector4(fj[2], fj[3], fj[4], fj[5]))
	var gp := {}
	for g in ["房壳", "家具和物品", "会动的", "挡光"]: var n := Node3D.new(); n.name = g; room.add_child(n); n.owner = room; gp[g] = n
	var shell := ["墙_", "地_", "顶_", "踢脚", "护墙板", "玻璃", "瓷砖", "靠墙木条", "门框", "窗_", "窗台", "烟罩", "梁", "门套", "门洞", "门槛", "楼梯", "栏杆", "店窗", "滑轨"]; var i := 0
	for r in rows:
		i += 1; var key: String = r["东西"]; var o: Node3D = load(op(key)).instantiate(); var m: Array = r["矩阵"]
		o.transform = Transform3D(Basis(Vector3(m[0], m[1], m[2]), Vector3(m[4], m[5], m[6]), Vector3(m[8], m[9], m[10])), Vector3(m[12], m[13], m[14]))
		var g := "家具和物品"
		if key.begins_with("动_") or key.begins_with("门框") or key.begins_with("门洞木套"): g = "会动的"
		else:
			for s in shell: if key.begins_with(s): g = "房壳"
		o.name = (RI + "-%03d %s" % [i, key]).validate_node_name(); o.set_meta("no", RI + "-%03d" % i); gp[g].add_child(o); o.owner = room
	# 墙和地的碰撞：u0,u1, 高0,高1, v0,v1
	var b := StaticBody3D.new(); b.name = "墙地碰撞"; room.add_child(b); b.owner = room
	for w in J["墙盒"]:
		var c := CollisionShape3D.new(); c.name = w[0]; var q := BoxShape3D.new(); q.size = Vector3(w[2] - w[1], w[4] - w[3], w[6] - w[5]); c.shape = q; c.position = Vector3((w[1] + w[2]) / 2.0, (w[3] + w[4]) / 2.0, -(w[5] + w[6]) / 2.0); b.add_child(c); c.owner = room
		if w[0] != "地" and not str(w[0]).begins_with("天花板") and not str(w[0]).begins_with("窗") and not str(w[0]).begins_with("楼梯") and not str(w[0]).begins_with("栏杆") and not str(w[0]).begins_with("地_"):
			var mm := MeshInstance3D.new(); var bx := BoxMesh.new(); bx.size = q.size; mm.mesh = bx; mm.name = "挡光_" + w[0]; mm.position = c.position; mm.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY; gp["挡光"].add_child(mm); mm.owner = room
	for w in J.get("斜盒", []):      # 名, u, 高, v, 长, 厚, 宽, 绕前后方向转几度
		var c := CollisionShape3D.new(); c.name = w[0]; var q := BoxShape3D.new(); q.size = Vector3(w[4], w[5], w[6]); c.shape = q; c.position = Vector3(w[1], w[2], -w[3]); c.rotation.z = deg_to_rad(w[7]); b.add_child(c); c.owner = room
	for w in J.get("斜面", []):      # 名, y 从, 到, 高 从, 到, x 从, 到
		var c := CollisionShape3D.new(); c.name = w[0]; var q := ConvexPolygonShape3D.new(); var pp := PackedVector3Array()
		for x in [w[5], w[6]]:
			for e in [[w[1], w[3]], [w[2], w[4]], [w[1], w[3] - .25], [w[2], w[4] - .25]]: pp.append(Vector3(x, e[1], -e[0]))
		q.points = pp; c.shape = q; b.add_child(c); c.owner = room
	var X: Array = J["范围"]
	var n := 0
	for l in J["灯"]:
		n += 1; var fire: bool = l[2] < 0.5; var la := OmniLight3D.new(); la.name = "炉火的光" if fire else "灯的光%d" % n; la.position = Vector3(l[0], l[2], -l[1]); la.light_color = Color("#ff9a3c") if fire else Color("#ffc47a"); la.light_energy = 2.4 if fire else 0.0; la.omni_range = 0.75 if fire else 4.0; la.shadow_enabled = false; room.add_child(la); la.owner = room
	var ps := PackedScene.new(); ps.pack(room); ResourceSaver.save(ps, R + EN[RI] + ".tscn"); print(RI, " 种类 ", info.size(), " 件 ", i, " 三角形(新做) ", tri, " 减到 ", tri2, " 用三家共用的 ", same.size())
