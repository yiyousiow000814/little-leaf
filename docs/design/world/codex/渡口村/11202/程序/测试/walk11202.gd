extends Node3D
## 11202 试走：玩家大小的胶囊，门关着要挡住，开了要走得通
func walk(name_: String, pts: Array, r := .28, h := 1.5):
	var c := CharacterBody3D.new(); var s := CollisionShape3D.new(); var cap := CapsuleShape3D.new()
	cap.radius = r; cap.height = h; s.shape = cap; s.position.y = h / 2; c.add_child(s)
	c.floor_max_angle = deg_to_rad(50); c.floor_snap_length = .25; add_child(c); c.position = pts[0]
	var ok := true
	for i in range(1, pts.size()):
		var n := 0
		while Vector2(c.position.x - pts[i].x, c.position.z - pts[i].z).length() > .12 and n < 300:
			var d: Vector3 = pts[i] - c.position; d.y = 0
			c.velocity = d.normalized() * 2.4 + Vector3(0, (c.velocity.y - 9.8 / 60.) if not c.is_on_floor() else -.5, 0)
			c.move_and_slide(); n += 1; await get_tree().physics_frame
		if n >= 300: ok = false; print("WALK ", name_, " 卡住 第", i, "点 ", c.position.snappedf(.01)); break
	if ok: print("WALK ", name_, " 走得通 终点高 ", snappedf(c.position.y, .01))
	c.queue_free()
func _ready():
	Engine.physics_ticks_per_second = 60; Engine.time_scale = 1.
	var H = load("res://maiqiu_houses/house_11202/house_11202.tscn").instantiate(); add_child(H)
	await get_tree().create_timer(.3).timeout
	print("网格 ", H.find_children("*", "MeshInstance3D", true, false).size(), " 碰撞 ", H.find_children("*", "CollisionShape3D", true, false).size())
	var S := Vector3(-.06, -.9, 5.0); var IN := Vector3(-.06, -.9, 2.2)
	var up := [S, IN, Vector3(-3.0, -1., 1.6), Vector3(-2.9, -1., .62), Vector3(-.5, 0, .62), Vector3(-.02, 0, .62)]
	await walk("小门关着（应该卡住）", [S, IN])
	await walk("大门关着（应该卡住）", [Vector3(-7.5, -.9, 5.), Vector3(-7.5, -1., 1.)])
	H.get_node("yard").set_small_gate(true, .05); H.get_node("yard").set_car_gate(true, .05); await get_tree().create_timer(.3).timeout
	await walk("屋门关着（应该卡住）", up + [Vector3(-.02, 0, -1.3)])
	H.set_open("M1", true, .05); await get_tree().create_timer(.3).timeout
	await walk("人行道 小门 石阶 进屋", up + [Vector3(-.02, 0, -1.3)])
	await walk("人行道 车位 石阶 平台", [Vector3(-7.5, -.9, 5.), Vector3(-7.5, -1., 1.)] + up.slice(2))
	await walk("平台往外（栏杆应该挡住）", [Vector3(0, .05, .62), Vector3(0, 0, 3.)])
	await walk("车位往后（墙应该挡住）", [Vector3(-7.5, -.9, 0.), Vector3(-7.5, -1., -4.)])
	get_tree().quit()
