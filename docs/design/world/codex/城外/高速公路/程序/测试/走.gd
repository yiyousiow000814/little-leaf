extends SceneTree
# 让人和车的大小照路线走过去，碰到东西就记下来
func _init(): _go.call_deferred()
func _go():
	var t = load(JSON.parse_string(FileAccess.get_file_as_string("res://cam.json")).scene).instantiate()
	t.position = Vector3.ZERO
	get_root().add_child(t)
	var C = JSON.parse_string(FileAccess.get_file_as_string("res://路线.json"))
	for i in 3: await physics_frame
	var sp = get_root().get_world_3d().direct_space_state
	for r in C.r:
		for d in C.doors: t.逃生门(d, r.door)
		for i in 2: await physics_frame
		var hit := 0
		var gap := 0
		var jump := 0.
		var last = null
		var where := ""
		for p in r.p:
			var a := {}
			for o in [Vector3.ZERO, Vector3(.03, 0, .02), Vector3(-.03, 0, .05), Vector3(.01, 0, -.06)]:
				a = sp.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(p[0], p[1] + .9, p[2]) + o, Vector3(p[0], p[1] - 1., p[2]) + o))
				if not a.is_empty(): break
			if a.is_empty():
				gap += 1
				where += " 空[%.1f,%.1f]" % [p[0], p[2]]
				continue
			if last != null: jump = maxf(jump, absf(a.position.y - last))
			last = a.position.y
			var s := PhysicsShapeQueryParameters3D.new()
			var b := BoxShape3D.new()
			var up := .3
			b.size = Vector3(r.w, r.h - up, minf(r.w, 1.))
			s.shape = b
			s.transform = Transform3D(Basis(Vector3.UP, p[3]), Vector3(p[0], a.position.y + up + (r.h - up) / 2., p[2]))
			if not sp.intersect_shape(s, 1).is_empty():
				hit += 1
				var ri = sp.get_rest_info(s)
				if hit < 6 and ri: where += " [%.2f, %.2f, %.2f]" % [ri.point.x, ri.point.y, ri.point.z]
		print("走 ", r.n, " 点 ", r.p.size(), " 没有地面 ", gap, " 碰到 ", hit, " 最大一步高 %.3f" % jump, where.left(160))
	quit()
