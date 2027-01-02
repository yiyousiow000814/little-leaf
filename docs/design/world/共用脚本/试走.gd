extends SceneTree
# 一个人（半径 .28、高 1.7）在场景里真的走一遍，再量每层走得到哪里。
# godot --headless --path 项目 -s 试走.gd -- 配置.json
# 配置（米，x 往右、y 往屋里、z 高）：{"场景":"res://…tscn","开门方法":"set_open","全画":"inside","地":[[中x,中y,顶z,宽,深],…],"斜地":[[[x,y,z],…],…],
#  "步骤":[["开",["大门"]],["走","名字",[[x,y],…],起点高,"通过|卡住"],["铺","一楼",[x,y],楼面高,{"床边":[x,y]},[x0,y0,x1,y1],[[不量的框],…]],["关",[…]]]}
# 只印不合格的和最后一行总数。
var sp: PhysicsDirectSpaceState3D
var bad := 0
var ok := 0
func D(x, y, z) -> Vector3: return Vector3(x, z, -y)
func _initialize() -> void: run.call_deferred()
func who(k) -> String: return str(k.collider.shape_owner_get_owner(k.collider.shape_find_owner(k.shape)).name) + "@" + str(k.collider.get_parent().name)
func mark(good: bool, t: String) -> void:
	if good: ok += 1
	else: bad += 1; print("不对：", t)
func flood(nm: String, start: Array, z: float, goals: Dictionary, box: Array, skip: Array) -> void:
	var c := CapsuleShape3D.new(); c.radius = .28; c.height = 1.55; var q := PhysicsShapeQueryParameters3D.new(); q.shape = c
	var seen := {}; var s := Vector2i(roundi(start[0] * 10), roundi(start[1] * 10)); var todo := [s]; seen[s] = true
	while todo.size():
		var a: Vector2i = todo.pop_back()
		for d in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
			var b: Vector2i = a + d; var x := b.x / 10.0; var y := b.y / 10.0
			if seen.has(b) or x < box[0] or y < box[1] or x > box[2] or y > box[3] or skip.any(func(k): return x > k[0] and y > k[1] and x < k[2] and y < k[3]): continue
			q.transform = Transform3D(Basis(), D(x, y, z + .86))
			if sp.intersect_shape(q, 1).is_empty(): seen[b] = true; todo.append(b)
	for g in goals:
		var w: Array = goals[g]; var near := 9.0
		for b in seen: near = minf(near, Vector2(b.x / 10.0 - w[0], b.y / 10.0 - w[1]).length())
		q.transform = Transform3D(Basis(), D(w[0], w[1], z + .86))
		mark(near < .25, "%s 走不到 %s，最近 %.2f 米，那里有 %s" % [nm, g, near, str(sp.intersect_shape(q, 4).map(who))])
	print(nm, " 走得到约 ", snappedf(seen.size() * .01, .1), " 平方米")
func walk(nm: String, pts: Array, z0: float, want: String) -> void:
	var b := CharacterBody3D.new(); var c := CollisionShape3D.new(); var s := CapsuleShape3D.new(); s.radius = .28; s.height = 1.7; c.shape = s; c.position.y = .85; b.add_child(c); root.add_child(b)
	b.floor_max_angle = deg_to_rad(50); b.safe_margin = .01; b.floor_snap_length = .25; b.global_position = D(pts[0][0], pts[0][1], z0 + .03); var v := 1.6; var why := ""
	for i in range(1, pts.size()):
		var to := Vector2(pts[i][0], -pts[i][1]); var stuck := 0; var last := b.global_position
		while why == "":
			var d := to - Vector2(b.global_position.x, b.global_position.z)
			if d.length() < .07: break
			d = d.normalized() * v; b.velocity = Vector3(d.x, (b.velocity.y - 9.8 / 60.0) if not b.is_on_floor() else 0.0, d.y); b.move_and_slide(); await physics_frame
			if (b.global_position - last).length() < v / 60.0 * .2:
				stuck += 1
				if b.is_on_wall() and stuck == 2:       # 一级台阶 20 厘米以内，抬脚
					var up := b.global_transform; up.origin.y += .20; var f := Vector3(d.x, 0, d.y) * .04
					if not b.test_move(up, f): b.global_position = up.origin + f
			else: stuck = 0
			last = b.global_position
			if stuck > 20 or b.global_position.y < z0 - 6.0:
				var hit := []
				for k in b.get_slide_collision_count(): var q := b.get_slide_collision(k); hit.append(str(q.get_collider_shape().name) + "@" + str(q.get_collider().get_parent().name))
				why = "%s 卡在 (%.2f, %.2f, 高 %.2f) 去 %s，碰到 %s" % [nm, b.global_position.x, -b.global_position.z, b.global_position.y, str(pts[i]), str(hit)]
	mark((why == "") == (want != "卡住"), why if why != "" else nm + " 应该被挡住，却走过去了"); b.queue_free(); await physics_frame; await physics_frame
func box(x, y, z, w, d) -> void:
	var g := StaticBody3D.new(); var c := CollisionShape3D.new(); var s := BoxShape3D.new(); s.size = Vector3(w, .2, d); c.shape = s; c.position = D(x, y, z - .1); g.add_child(c); root.add_child(g)
func run() -> void:
	var J: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(OS.get_cmdline_user_args()[0]))
	var t: Node = load(J["场景"]).instantiate(); root.add_child(t)
	if J.get("全画", "") != "": t.get(J["全画"]).hide_rooms = false
	for q in J.get("地", []): box(q[0], q[1], q[2], q[3], q[4])
	for q in J.get("斜地", []):
		var g := StaticBody3D.new(); var c := CollisionShape3D.new(); var s := ConvexPolygonShape3D.new(); var p := PackedVector3Array()
		for a in q: p.append(D(a[0], a[1], a[2])); p.append(D(a[0], a[1], a[2] - .3))
		s.points = p; c.shape = s; g.add_child(c); root.add_child(g)
	for i in 8: await physics_frame
	sp = root.world_3d.direct_space_state
	for s in J["步骤"]:
		match s[0]:
			"开", "关":
				for d in s[1]: t.call(J["开门方法"], d, s[0] == "开", 0.3)
				for i in 50: await physics_frame
			"走": await walk(s[1], s[2], s[3], s[4] if s.size() > 4 else "通过")
			"铺": flood(s[1], s[2], s[3], s[4], s[5], s[6] if s.size() > 6 else [])
	print("合格 ", ok, "，不合格 ", bad); quit(mini(bad, 1))
