extends SceneTree
var b: CharacterBody3D
var R := {}
func _init() -> void:
	var s = load("res://枫林隧道28/枫林隧道28.tscn").instantiate(); root.add_child(s)
	b = CharacterBody3D.new(); var c := CollisionShape3D.new(); var k := CapsuleShape3D.new(); k.radius = .28; k.height = 1.6; c.shape = k; c.position.y = .8; b.add_child(c); root.add_child(b); b.floor_snap_length = .35; b.floor_max_angle = deg_to_rad(50)
	go.call_deferred()
func P(a) -> Vector3: return Vector3(a[0] - 25020., 0, a[1] - 7210.)
func put(a: Vector3, h: float) -> bool:
	await physics_frame
	var q := PhysicsRayQueryParameters3D.create(a + Vector3.UP * h, a + Vector3.UP * (h - 12.)); var r := root.world_3d.direct_space_state.intersect_ray(q)
	if r.is_empty(): return false
	b.global_position = r.position + Vector3.UP * .05; b.velocity = Vector3.ZERO; return true
func step_up(v: Vector3) -> void:   # 迈得上 .35 的台阶
	var t := b.global_transform; var m := v / 60.
	if b.test_move(t, m) and not b.test_move(t, Vector3.UP * .35) and not b.test_move(t.translated(Vector3.UP * .35), m): b.global_position += Vector3.UP * .35 + m
func route(n: String, L: Array, h: float) -> void:
	if not await put(L[0], h): print(n, " 起点没有地面"); return
	var hmin := 1e9; var hmax := -1e9
	for i in range(1, L.size()):
		var t := 0
		while Vector2(L[i].x - b.position.x, L[i].z - b.position.z).length() > .35:
			var d: Vector3 = L[i] - b.position; d.y = 0; var v := d.normalized() * 3.; if b.is_on_floor(): step_up(v)
			b.velocity = Vector3(v.x, b.velocity.y - 9.8 / 60., v.z); b.move_and_slide(); hmin = minf(hmin, b.position.y); hmax = maxf(hmax, b.position.y); t += 1
			if t % 8 == 0: await physics_frame
			if t > 900 or b.position.y < 5: print(n, " 卡在第", i, "段 ", b.position + Vector3(25020, 0, 7210)); return
	print(n, " 走通，高度 %.2f 到 %.2f" % [hmin, hmax])
func push(n: String, a: Vector3, d: Vector3, h: float) -> void:
	if not await put(a, h): print(n, " 没有地面"); return
	var s := b.position
	for t in 240:
		b.velocity = Vector3(d.x * 3, b.velocity.y - 9.8 / 60., d.z * 3); b.move_and_slide()
		if t % 8 == 0: await physics_frame
	print(n, " 推了 4 秒，走出去 %.2f，高度变了 %.2f" % [Vector2(b.position.x - s.x, b.position.z - s.z).length(), b.position.y - s.y])
func go() -> void:
	for i in 3: await physics_frame
	var j = JSON.parse_string(FileAccess.get_file_as_string("res://枫林隧道28/尺寸和位置.json"))
	for i in 2:
		var L := []; for q in j["小路"][i]: L.append(P(q))
		if L.size() > 3: L = L.slice(1, L.size() - 1)
		await route("小路 %d" % i, L, 26.); L.reverse(); await route("小路 %d 倒着" % i, L, 26.)
	for k in j["轨道中线"]:
		var L := []; for q in j["轨道中线"][k]: L.append(P(q))
		L = L.slice(2, L.size() - 3); await route("沿轨道 " + k, L, j["轨道中线"][k][2][2] + 1.5)
	for k in ["东岸洞口", "西岸洞口"]:
		var c = j[k]["中心"]; var o = j[k]["朝外"]; for s in [-4., 0., 4.]: await push(k + "顶上往外推 %d" % s, P(c) + Vector3(-o[0] * 2.5 - o[1] * s, 0, -o[1] * 2.5 + o[0] * s), Vector3(o[0], 0, o[1]), 21.)
	quit()
