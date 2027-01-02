extends SceneTree
# 走得到吗：从大门里面开始，半径 .28 的人一格一格走（10 厘米），门都开着；看每间房走得到多少
const HOUSES := {
	"11051": {"start": [0.02, 1.0], "turn": [-.417409, .908719, -18.8601, 4.5, -8.6102], "goals": {"客厅长椅前": [-5.1, 2.6], "壁炉前": [1.6, 2.6], "厨房水槽前": [4.4, 1.35], "灶前": [5.0, 1.85], "过道后门": [-5.8, 5.57], "楼梯口": [2.2, 5.57], "右卧室床左": [3.2, 8.3], "右卧室衣柜前": [2.1, 8.0], "洗澡间马桶前": [0.45, 8.5], "浴缸边": [0.1, 8.0], "左卧室两床之间": [-2.43, 8.9], "玩具架前": [-4.9, 8.85], "书包前": [-5.2, 7.1]}},
	"11082": {"start": [0.08, 1.0], "turn": [1.0, 0.0, 0.0, 0.0, 0.0], "goals": {"壁炉前": [0.2, 1.5], "坐榻前": [-4.0, 2.2], "书架前": [-1.55, 1.1], "水槽前": [3.77, 1.35], "灶前": [3.9, 1.5], "碗柜前": [4.1, 3.1], "过道尽头": [4.2, 4.6], "床边": [3.0, 7.3], "后门": [2.15, 7.9], "衣柜前": [2.5, 6.1], "洗手盆前": [-0.2, 6.0], "马桶前": [0.0, 7.7], "粮架前": [-1.5, 7.6], "木箱前": [-3.0, 6.2]}},
	"11084": {"start": [-0.04, 1.0], "turn": [1.0, 0.0, 0.0, 1.07, 0.0], "goals": {"沙发前": [-4.25, 1.7], "壁炉前": [-4.35, 2.3], "水槽前": [4.85, 1.93], "灶前": [4.0, 2.5], "洗手盆前": [0.85, 4.75], "马桶前": [0.45, 4.65], "浴缸边": [2.35, 4.5], "洗衣角": [-4.6, 4.5], "爸妈床边": [4.6, 6.4], "写字桌": [-0.6, 7.3], "后门": [-5.1, 7.9], "女儿床边": [-4.9, 7.1]}}}
func p(a: Vector3) -> Vector3: return Vector3(a.x, a.z, -a.y)
func _init() -> void: go()
func go() -> void:
	var id := OS.get_environment("HID"); var H: Dictionary = HOUSES[id]; var t: Array = H.turn
	var w := Node3D.new(); root.add_child(w); var turn := Transform3D(Basis(Vector3(t[0], 0, t[1]), Vector3.UP, Vector3(-t[1], 0, t[0])), Vector3(t[2], t[3], t[4]))
	var hs: Node3D = load("res://slope_homes/slope_homes.tscn").instantiate() if id != "11082" else Node3D.new(); var o := hs.get_node_or_null("Near/inside_51")
	if o: o.get_parent().remove_child(o); o.free()
	if id == "11051":
		for q_ in hs.get_node("Solid").get_children():
			if String(q_.name).begins_with("inside_") or q_.name == "stairs_164": q_.get_parent().remove_child(q_); q_.free()
	w.add_child(hs); if id != "11082": hs.set_interior(true)
	var r: Node3D = load("res://rooms/maiqiu_%s/inside_%s.tscn" % [id, id]).instantiate(); w.add_child(r); r.transform = turn
	for d in r.plan.doors: r.set_open(d, true, 0.0)
	for i in 8: await physics_frame
	var sp := w.get_world_3d().direct_space_state; var c := CapsuleShape3D.new(); c.radius = float(OS.get_environment("RAD")) if OS.get_environment("RAD") != "" else .28; c.height = 1.55
	var q := PhysicsShapeQueryParameters3D.new(); q.shape = c; var seen := {}; var s := Vector2i(roundi(H.start[0] * 10), roundi(H.start[1] * 10)); var todo := [s]; seen[s] = true; var cnt := {}
	while todo.size():
		var a: Vector2i = todo.pop_back()
		for d in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
			var b: Vector2i = a + d
			if seen.has(b) or absi(b.x) > 62 or b.y < 4 or b.y > 96: continue
			q.transform = turn * Transform3D(Basis(), p(Vector3(b.x / 10.0, b.y / 10.0, .86)))
			if sp.intersect_shape(q, 1).is_empty(): seen[b] = true; todo.append(b)
	if OS.get_environment("HIT") != "":
		for e_ in OS.get_environment("HIT").split(";"):
			var e: PackedStringArray = e_.split(","); q.transform = turn * Transform3D(Basis(), p(Vector3(float(e[0]), float(e[1]), .86)))
			for k in sp.intersect_shape(q, 8): print(e_, " ", "碰到 ", k.collider.shape_owner_get_owner(k.collider.shape_find_owner(k.shape)).name, " @ ", k.collider.get_path())
	for g in H.goals:
		var z: Array = H.goals[g]; var near := 9.0
		for b in seen: near = minf(near, Vector2(b.x / 10.0 - z[0], b.y / 10.0 - z[1]).length())
		print(g, "  走得到" if near < .25 else "  走不到，最近 %.2f 米" % near)
	print("走得到的格子 ", seen.size()); quit()
