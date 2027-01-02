extends SceneTree
var b: CharacterBody3D
var s
var routes := {}
var bad := {}
var C
func _init():
	_go.call_deferred()
func put(x, z, y):
	b.global_position = s.global_position + Vector3(x, y + .05, z)
	b.velocity = Vector3.ZERO
func step(v: Vector3):
	b.velocity = Vector3(v.x, b.velocity.y - 9.8 / 60., v.z)
	b.move_and_slide()
	RenderingServer.render_loop_enabled = false		# 走路测试不用画面；要配 --fixed-fps
	await physics_frame
func here() -> Vector3:return b.global_position - s.global_position
func walk(x, z, lim := 1500) -> bool:
	var stuck := 0
	for i in lim:
		var d := Vector3(x, 0, z) - here()
		d.y = 0
		if d.length() < .12:return true
		var p := here()
		await step(d.normalized() * minf(3., d.length() * 60.))
		stuck = stuck + 1 if here().distance_to(p) < .004 else 0
		if stuck > 90:
			for c in b.get_slide_collision_count():
				var q = b.get_slide_collision(c)
				print("    碰到 ", q.get_collider().name, "/", q.get_collider_shape().name if q.get_collider_shape() else "?", " 点 ", q.get_position() - s.global_position, " 法 ", q.get_normal())
			return false
	return false
func _go():
	var only := OS.get_cmdline_user_args()
	C = JSON.parse_string(FileAccess.get_file_as_string("res://walk_%s.json" % only[0]))
	only.remove_at(0)
	routes = C["走"]
	bad = C["撞"]
	s = load("res://terrain/stations/%s/station.tscn" % C.id).instantiate()
	s.position = s.get_meta("origin")
	get_root().add_child(s)
	b = CharacterBody3D.new()
	var c := CollisionShape3D.new()
	c.shape = CapsuleShape3D.new()
	c.shape.radius = .3
	c.shape.height = 1.65
	c.position.y = .825
	b.add_child(c)
	b.floor_snap_length = .36
	b.floor_max_angle = .83
	b.safe_margin = .01
	get_root().add_child(b)
	await physics_frame
	for k in routes:
		if only.size() and not k in only:continue
		for l in s.find_children("电梯_*", "", false, false):
			while l.state != 0:await physics_frame
		var r = routes[k]
		put(r[0][0], r[0][1], r[0][2])
		var ok := true
		var lift
		for p in r:
			if p[0] is String:
				for l in s.find_children("电梯_*", "", false, false):
					var gap := func(o):return Vector2(o.position.x - here().x, o.position.z - here().z).length()
					if not lift or gap.call(l) < gap.call(lift):lift = l
				var n := 0
				while not (lift.state == 2 and lift.level == p[1]) and n < 1800:
					if p[0] == "坐回":break
					await step(Vector3.ZERO)
					n += 1
				ok = n < 1800
				print("    ", p[0], " ", p[1], " 用了 %.1f 秒" % (n / 60.), " 站在 ", here())
			else:ok = await walk(float(p[0]), float(p[1]))
			if not ok:
				print("  停在 ", here(), " 去 ", p)
				break
		print(k, " ", "走通" if ok else "不通", " 最后 ", here())
	for k in bad:
		if only.size() and not "撞" in only:break
		var r = bad[k]
		put(r[0][0], r[0][1], r[0][2])
		for i in 20:await step(Vector3.ZERO)
		var ok = await walk(float(r[1][0]), float(r[1][1]), 300)
		print(k, " ", "漏了！" if ok or here().y < r[0][2] - 1.2 else "挡住", " ", here())
	quit()
