extends SceneTree
# 平石膏天花板换进房间：墙和顶的模型换新，梁的节点拿掉，吊灯绳子接到石膏灯座，钩子钉到石膏上。留梁的房间只换墙和顶（影子、板缝）
# 用法：先用没改过的房间场景，再跑 godot --headless --path 项目 -s gypin.gd ；环境变量 SRC=gyp.py 出的文件夹
const S := "res://rooms/shared/"
const KEEP := ["K1", "R6", "T8"]
const TEA := {"A": "T8A_tearoom", "B": "T8B_kitchen", "C": "T8C_toilet", "S": "T8S_stairs", "L": "T9L_living", "P": "T9P_parents", "Q": "T9Q_parents_bath", "K": "T9K_kid", "W": "T9W_closet"}
const HOME := {"R1": "maiqiu_11082/R1_living", "R2": "maiqiu_11082/R2_kitchen", "R3": "maiqiu_11082/R3_passage", "R4": "maiqiu_11082/R4_bedroom", "R5": "maiqiu_11082/R5_bath", "R6": "maiqiu_11082/R6_store",
	"K1": "maiqiu_11051/K1_store", "S1": "maiqiu_11051/S1_living", "S2": "maiqiu_11051/S2_kitchen", "S3": "maiqiu_11051/S3_passage", "S4": "maiqiu_11051/S4_bedroom", "S5": "maiqiu_11051/S5_bath", "S6": "maiqiu_11051/S6_children",
	"T1": "maiqiu_11084/T1_living_kitchen", "T2": "maiqiu_11084/T2_bath_laundry", "T3": "maiqiu_11084/T3_passage", "T4": "maiqiu_11084/T4_bedroom"}
var mt := {}
func _init() -> void:
	var src := OS.get_environment("SRC"); if src == "": src = "/室内/k/gyp_out"
	var m: ShaderMaterial = load(S + "mat/plaster.tres").duplicate(); m.resource_name = "gyp"; m.set_shader_parameter("albedo_tex", load(S + "tex/gyp.png")); ResourceSaver.save(m, S + "mat/gyp.tres")
	for q in ["gyp", "plaster", "cream", "white"]: mt[q] = load(S + "mat/" + q + ".tres")
	var only := OS.get_environment("ONLY").split(",", false); var a0 := 0; var a1 := 0
	for q in DirAccess.get_directories_at(src):
		if only.size() and not q in only: continue
		var tea: bool = q in ["T8", "T9"]; var dir := "res://rooms/qiaotou_2012/mesh/" if tea else "res://rooms/%s/shell/" % HOME[q].get_slice("/", 0)
		var t := [0, 0]
		for f in DirAccess.get_files_at(src + "/" + q): swap(src + "/" + q + "/" + f, dir + f.get_basename().replace(".", "_") + ".res", t)
		a0 += t[0]; a1 += t[1]; print(q, " 三角形 原来 ", t[0], " 现在 ", t[1])
		if q in KEEP: continue
		if not tea: room("res://rooms/%s/%s.tscn" % [HOME[q], HOME[q].get_file()], 2.80)
		else:
			for d in DirAccess.get_directories_at("res://rooms/qiaotou_2012"):
				if d.begins_with(q): room("res://rooms/qiaotou_2012/%s/%s.tscn" % [d, d], 2.47)
	print("一共 原来 ", a0, " 现在 ", a1); quit()
func swap(f: String, out: String, t0: Array) -> void:
	if not ResourceLoader.exists(out): print("没有这个文件，跳过 ", out); return
	var d := GLTFDocument.new(); var st := GLTFState.new(); d.append_from_file(f, st); var r := d.generate_scene(st); var mi: MeshInstance3D = r.find_children("*", "MeshInstance3D", true, false)[0]; var old: Mesh = load(out)
	for i in old.get_surface_count(): t0[0] += old.surface_get_arrays(i)[Mesh.ARRAY_INDEX].size() / 3
	var am := ArrayMesh.new(); am.resource_name = old.resource_name
	for i in mi.mesh.get_surface_count():
		var mn: String = mi.mesh.surface_get_material(i).resource_name
		if not mt.has(mn): mt[mn] = load(S + "mat/" + mn + ".tres")
		var t := SurfaceTool.new(); t.create_from(mi.mesh, i); t.generate_tangents(); var a := t.commit_to_arrays(); t0[1] += a[Mesh.ARRAY_INDEX].size() / 3
		am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a); am.surface_set_material(am.get_surface_count() - 1, mt[mn]); am.surface_set_name(am.get_surface_count() - 1, mn)
	ResourceSaver.save(am, out, ResourceSaver.FLAG_COMPRESS); r.free()
func room(p: String, hp: float) -> void:
	var r: Node3D = load(p).instantiate(PackedScene.GEN_EDIT_STATE_INSTANCE); var n := 0; var hook := []; var lamps := []
	for g in r.get_children():
		for c in g.get_children():
			var nm := String(c.name)
			if nm.contains(" 梁钩"): hook.append([c, Vector2(c.position.x, c.position.z), hp - 0.0002 - c.position.y])
	for g in r.get_children():
		for c in g.get_children():
			var nm := String(c.name)
			if nm.contains(" 梁_"): g.remove_child(c); c.free(); n += 1
			elif nm.contains("动_搪瓷灯") or nm.contains("动_布罩吊灯") or nm.contains("动_搪瓷短灯"): lamps.append(c)
			elif c is Node3D and not nm.contains("梁钩") and c.position.y > 2.0:
				for h in hook:
					if Vector2(c.position.x, c.position.z).distance_to(h[1]) < .05:
						if nm.contains("绳头"): c.scale.y *= (0.51 + h[2]) / 0.51      # 晾衣绳不动，吊它的那一小段变短
						c.position.y += h[2]; break
	for h in hook: h[0].position.y += h[2]
	for c in lamps: lamp(c, c.position.y - (hp - 0.0215))
	var ps := PackedScene.new(); ps.pack(r); ResourceSaver.save(ps, p); print("  ", p.get_file(), " 拿掉梁 ", n, " 钩子 ", hook.size(), " 灯 ", lamps.size())
func lamp(c: Node3D, d: float) -> void:      # d>0 剪短，d<0 放长；灯的高度不变
	var f := c.scene_file_path; var dl := d / c.scale.y; var nf := f.get_basename() + ("_绳短%d" if d > 0 else "_绳长%d") % absi(roundi(dl * 1000)) + ".tscn"; var mf := nf.replace("/obj/", "/mesh/").replace(".tscn", ".res")
	if not ResourceLoader.exists(nf):
		var o: Node3D = load(f).instantiate(); var v: MeshInstance3D = o.get_node("样子"); var m: ArrayMesh = v.mesh; var out := ArrayMesh.new(); out.resource_name = mf.get_file().get_basename()
		for i in m.get_surface_count():
			var a := m.surface_get_arrays(i); var V: PackedVector3Array = a[0]
			for k in V.size(): if V[k].y < -.05: V[k].y += dl
			a[0] = V; var lods := {}
			for l in RenderingServer.mesh_get_surface(m.get_rid(), i).get("lods", []):
				var q: PackedByteArray = l["index_data"]; var w := 2 if V.size() <= 65535 else 4; var I := PackedInt32Array()
				for z in range(0, q.size(), w): I.append(q.decode_u16(z) if w == 2 else q.decode_u32(z))
				lods[l["edge_length"]] = I
			out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a, [], lods); out.surface_set_material(i, m.surface_get_material(i)); out.surface_set_name(i, m.surface_get_name(i))
		ResourceSaver.save(out, mf, ResourceSaver.FLAG_COMPRESS); v.mesh = load(mf); var ps := PackedScene.new(); ps.pack(o); ResourceSaver.save(ps, nf); o.free()
	var g := c.get_parent(); var root_ := g.get_parent(); var nn: Node3D = load(nf).instantiate(); nn.transform = c.transform; nn.position.y -= d; var nm := c.name; var at := c.get_index(); var no = c.get_meta("no")
	g.remove_child(c); c.free(); nn.name = nm; nn.set_meta("no", no); g.add_child(nn); g.move_child(nn, at); nn.owner = root_
