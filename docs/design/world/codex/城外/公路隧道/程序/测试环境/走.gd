extends SceneTree
# 让一个人和一辆车的大小走过去：人 0.35 半径 1.7 高，走道两边；车 1.9 宽 2.0 高、卡车 2.5 宽 4.0 高走车道
func _init(): _go.call_deferred()
func _go():
	var t = load(JSON.parse_string(FileAccess.get_file_as_string("res://cam.json")).scene).instantiate(); t.position = Vector3.ZERO; get_root().add_child(t)
	for i in 3: await physics_frame
	var sp = get_root().get_world_3d().direct_space_state
	var C = JSON.parse_string(FileAccess.get_file_as_string("res://路线.json"))
	for r in C:
		var hit := 0; var gap := 0; var jump := 0.; var last = null; var where = ""
		for p in r.p:
			var q := PhysicsRayQueryParameters3D.create(Vector3(p[0], p[1] + 1., p[2]), Vector3(p[0], p[1] - 1., p[2]))
			var a = sp.intersect_ray(q)
			if a.is_empty(): q.from += Vector3(.004, 0, .003); q.to += Vector3(.004, 0, .003); a = sp.intersect_ray(q)
			if a.is_empty(): gap += 1; where = str(p); continue
			if last != null and abs(a.position.y - last) > jump: jump = abs(a.position.y - last)
			last = a.position.y
			var s := PhysicsShapeQueryParameters3D.new(); var b := BoxShape3D.new(); b.size = Vector3(r.w, r.h - .35, r.w); s.shape = b
			s.transform = Transform3D(Basis(Vector3.UP, p[3]), Vector3(p[0], a.position.y + .35 + (r.h - .35) / 2., p[2]))
			var h_ = sp.intersect_shape(s, 1)
			if not h_.is_empty(): hit += 1; var ri = sp.get_rest_info(s); where += " [%.2f, %.2f, %.2f]" % [ri.point.x, ri.point.y, ri.point.z] if ri else ""
		print("走 ", r.n, " 点 ", r.p.size(), " 没有地面 ", gap, " 碰到 ", hit, " 最大一步高 %.3f " % jump, where)
	quit()
