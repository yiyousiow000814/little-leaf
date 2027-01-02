extends SceneTree
## 导入以后先跑：godot --headless --path 项目 -s res://rooms/qiaotou_2012/check_2012.gd　最后一行要是「全部对」
const WANT := {"T8A": 132, "T8B": 57, "T8C": 22, "T8S": 11, "T9L": 152, "T9P": 52, "T9Q": 26, "T9C": 27, "T9W": 30, "T9K": 39}
func _init() -> void:
	var bad := 0; var t: Node = load("res://rooms/qiaotou_2012/teahouse_2012.tscn").instantiate(); var all := 0
	for r in WANT:
		var c: Node = null
		for q in t.get_node("Inside").get_children(): if String(q.name).begins_with(r + "_"): c = q
		var n := 0; var empty := 0
		if c:
			for g in ["房壳", "家具和物品", "会动的"]:
				for o in c.get_node(g).get_children():
					n += 1
					for m in o.find_children("*", "MeshInstance3D", true, false): if m.mesh == null or m.mesh.get_surface_count() == 0: empty += 1
		var ok: bool = c != null and n == WANT[r] and empty == 0 and c.light_l0 != null and c.light_l1 != null and c.floor_map != null
		all += n; bad += int(not ok)
		if not ok: print(r, "  ", n, " 件，应该 ", WANT[r], "，空的 ", empty)
	var h := t.get_node("House2012"); var box: int = h.get_node("collision").get_child_count()
	if box != 31: bad += 1; print("外面碰撞 ", box, "，应该 31")
	for p in ["house_body", "house_roof", "door_M1", "shop_cloth", "front_steps", "front_paving", "gravel", "counters", "stools", "pots", "table_A", "table_B"]:
		if not h.has_node("Outside/" + p): bad += 1; print("外面少了 ", p)
	print("里面 ", all, " 件"); print("全部对" if bad == 0 else "有 %d 处不对，停下来告诉我们" % bad); t.free(); quit(bad)
