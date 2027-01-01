extends SceneTree
var b: CharacterBody3D
var s
var routes := {
 "广场到三号月台": [[0,-26],[0,-22],[0,-15.6],[5,-15.5],[5,-9.6],[0,-9],[0,4.5],[29,4.5],[30.4,1.95],[43,1.95],[44,1.95],[44,14.2],[42.5,14.2],[30,14.2],[30,11.5],[47.03,11.6],["等",0],[47.03,13.9],["坐",1],[44,14.2],[44,31.9],[42.5,31.9],[30,31.9],[30,28.5],[47.03,28.5],[47.03,29.6],["等",0],[47.03,31.6],["坐",1],[44,31.9]],
 "坡道": [[-9,-15.8],[-11.5,-16.3],[-11.5,-18.3],[-34.2,-18.3],[-34.2,-20.2],[-34.2,-21.5],[-30,-24],[0,-24]],
 "一号电梯": [[47.03,4.2],["等",0],[47.03,2.0],["坐",1],[44,1.75],["坐回",0]],
 "桥下面": [[30,4.9],[44,4.9],[60,3]],
}
var bad := {"撞坡道尽头":[[-34.2,-18.3],[-38,-18.3]],"撞广场南边":[[-37,-21.5],[-37,-18]],"撞一号月台尽头":[[60,3],[67,3]],"撞三号月台后面":[[10,34],[10,37]],"撞桥窗":[[44,8],[47,8]],"撞电梯门_车不在":[[44,1.75],[47,1.75]],"撞厕所旁边":[[32,-21.5],[32,-15.5]],"撞院子西边栏杆":[[28,-8],[31.5,-8]]}
func _init():
	_go.call_deferred()
func put(x, z, y):
	b.global_position = s.global_position + Vector3(x, y + .05, z)
	b.velocity = Vector3.ZERO
func step(v: Vector3):
	b.velocity = Vector3(v.x, b.velocity.y - 9.8 / 60., v.z)
	b.move_and_slide()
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
	s = load("res://terrain/stations/oasis/station.tscn").instantiate()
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
	get_root().add_child(b)
	await physics_frame
	var only := OS.get_cmdline_user_args()
	for k in routes:
		if only.size() and not k in only:continue
		for l in s.find_children("电梯_*", "", false, false):
			while l.state != 0:await physics_frame
		var r = routes[k]
		put(r[0][0], r[0][1], 1.5 if r[0][1] < -20 else 0.)
		var ok := true
		var lift
		for p in r:
			if p[0] is String:
				lift = s.get_node("电梯_1") if here().z < 6 else s.get_node("电梯_2") if here().z < 20 else s.get_node("电梯_3")
				var n := 0
				while not (lift.state == 2 and lift.level == p[1]) and n < 1800:
					if p[0] == "坐回":break
					await step(Vector3.ZERO)
					n += 1
				ok = n < 1800
				print("    ", p[0], " ", p[1], " 用了 %.1f 秒" % (n / 60.), " 站在 ", here())
			else:ok = await walk(float(p[0]), float(p[1]))
			if k == "坡道":print("    ", here())
			if not ok:
				print("  停在 ", here(), " 去 ", p)
				break
		print(k, " ", "走通" if ok else "不通", " 最后 ", here())
	for k in bad:
		if only.size() and not "撞" in only:break
		var r = bad[k]
		put(r[0][0], r[0][1], 5.45 if (r[0][0] == 44) else 2. if r[0][1] in [-18.3, -21.5] else 0.)
		for i in 20:await step(Vector3.ZERO)
		var ok = await walk(float(r[1][0]), float(r[1][1]), 300)
		print(k, " ", "漏了！" if ok or here().y < -.5 else "挡住", " ", here())
	quit()
