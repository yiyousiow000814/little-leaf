extends SceneTree
# 每家：所有东西的三角形（房子坐标），门扇连轴另外写
func _init() -> void: go()
func tris(n: Node3D, inv: Transform3D) -> PackedFloat32Array:
	var o := PackedFloat32Array(); var L := n.find_children("*", "MeshInstance3D", true, false)
	if n is MeshInstance3D: L.append(n)
	for m in L:
		if m.mesh == null: continue
		var t: Transform3D = inv * m.global_transform
		for v in m.mesh.get_faces(): var q: Vector3 = t * v; o.append_array([q.x, q.y, q.z])
	return o
func go() -> void:
	var w := Node3D.new(); root.add_child(w); await process_frame
	var hs: Node3D = load("res://slope_homes/slope_homes.tscn").instantiate(); w.add_child(hs)
	var hb: Node3D = load("res://house_11082/house_11082.tscn").instantiate(); w.add_child(hb)
	var old_s := {}
	var rm = preload("res://rooms/place_rooms.gd").new(); rm.put(hs, hb); await process_frame
	var idx := []; var bin := FileAccess.open("/室内/量门/t.bin", FileAccess.WRITE); var off := 0
	for h in rm.inside:
		var H: Node3D = rm.inside[h]; var inv := H.global_transform.affine_inverse(); var leaves := {}
		for d in H.plan.doors: var n = H._leaf(d); leaves[n] = [d, rad_to_deg(n.rotation.y), H.plan.doors[d].leaf[3] if H.plan.doors[d].leaf.size() > 3 else -88.0]
		for r in H.get_children():
			for g in ["房壳", "家具和物品", "会动的"]:
				if not r.has_node(g): continue
				for it in r.get_node(g).get_children():
					var a := tris(it, inv); bin.store_buffer(a.to_byte_array())
					var e := {"h": h, "name": String(it.name), "off": off, "n": a.size()}; off += a.size()
					if leaves.has(it): var t: Transform3D = inv * it.global_transform; e.door = leaves[it][0]; e.turn = leaves[it][2]; e.at = [t.origin.x, t.origin.y, t.origin.z]
					idx.append(e)
		for id in rm.OUTER:
			if rm.OUTER[id][0] != h: continue
			var n: Node3D; var turn: float
			if h == "11082": n = hb._leaf[rm.OUTER[id][1]]; turn = hb.LEAVES[rm.OUTER[id][1]][1]
			else: n = hs._leaf[id]; turn = hs.LEAVES[id][1]
			var a := tris(n, inv); bin.store_buffer(a.to_byte_array()); var t: Transform3D = inv * n.global_transform
			idx.append({"h": h, "name": "外门 " + id, "off": off, "n": a.size(), "door": id, "turn": turn, "at": [t.origin.x, t.origin.y, t.origin.z]}); off += a.size()
	bin.close(); var f := FileAccess.open("/室内/量门/i.json", FileAccess.WRITE); f.store_string(JSON.stringify(idx)); f.close(); print("好 ", idx.size(), " ", off / 9); quit()
