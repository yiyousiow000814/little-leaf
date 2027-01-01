extends SceneTree
## 导入以后先跑：godot --headless --path 项目 -s res://rooms/check_rooms.gd　最后一行要是「全部对」
const WANT := {
	"11051": {"S1": 115, "S2": 101, "S3": 50, "S4": 61, "S5": 44, "S6": 76, "K1": 115},
	"11084": {"T1": 146, "T2": 71, "T3": 19, "T4": 88},
	"11082": {"R1": 79, "R2": 124, "R3": 38, "R4": 45, "R5": 43, "R6": 76}}
func _init() -> void:
	var bad := 0
	for h in WANT:
		var f := "res://rooms/maiqiu_%s/inside_%s.tscn" % [h, h]; var ps: PackedScene = load(f)
		if ps == null: print("打不开 ", f); bad += 1; continue
		var w := ps.instantiate()
		for c in w.get_children():
			var r := String(c.name).get_slice("_", 0); var n := 0; var empty := 0
			for g in ["房壳", "家具和物品", "会动的"]:
				if not c.has_node(g): continue
				for o in c.get_node(g).get_children():
					n += 1
					for m in o.find_children("*", "MeshInstance3D", true, false): if m.mesh == null or m.mesh.get_surface_count() == 0: empty += 1
			var ok: bool = WANT[h].get(r, -1) == n and empty == 0 and c.light_l0 != null and c.light_l1 != null and c.floor_map != null
			print(h, " ", c.name, "  ", n, " 件", "" if ok else "  ！应该 %s 件，空的 %d" % [WANT[h].get(r, "没有这间"), empty]); bad += int(not ok)
		w.free()
	print("全部对" if bad == 0 else "有 %d 处不对，停下来告诉我们" % bad); quit(bad)
