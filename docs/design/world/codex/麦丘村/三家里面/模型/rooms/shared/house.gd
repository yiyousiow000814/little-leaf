@tool
extends Node3D
## 一家人的整个屋里。每一家用同一个程序，房间、门、范围写在 plan 里。
## 跟外面那套用同一个原点、同一个方向放。
## 开屋里的门：set_open("M4", true)。大门、后门、库房门在外面那套里，开关的时候也叫一次 set_outer("M1", true)，
## 这样开着门时才看得到里面。看不见的房间会自己收起来；人离开 24 米以外，全部收起来。
@export var hide_rooms := true
## rooms: {房号: [u0, v0, u1, v1, 地板高, 净高]}　windows: {房号: "SNWE 哪几面有窗"}
## doors: {门号: {leaf: [房号, 模型名, 关着的角度], rooms: [两边的房号], hole: [中心u, 中心v, 墙厚, 是不是直墙]}}
## outer: {门号: 里面那间}　joined: [[一直通着的两间]]
@export var plan := {}
var open := {}
var _t := 0.0
var _gap := {}
var _out := [0.0, 0.0, 0.0, 0.0]
func _ready() -> void:
	var first := true
	for r in plan.rooms:
		var b: Array = plan.rooms[r]
		if first: _out = [b[0], b[1], b[2], b[3]]; first = false
		_out = [minf(_out[0], b[0]), minf(_out[1], b[1]), maxf(_out[2], b[2]), maxf(_out[3], b[3])]
	for d in plan.doors: open[d] = false
	for d in plan.outer: open[d] = false
	if Engine.is_editor_hint(): return
	var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.albedo_color = Color("#3a2a20")
	for d in plan.doors:      # 门缝后面放一片暗木色，隔壁收起来的时候不会看到天
		var h: Array = plan.doors[d].hole; var g := Node3D.new(); g.name = "门缝_" + d; add_child(g); g.position = Vector3(h[0], 1.1 + plan.rooms[plan.doors[d].rooms[0]][4], -h[1]); g.rotation.y = PI / 2 if h[3] else 0.0
		for side in [1.0, -1.0]:       # 两片，各只有一面，看得到门缝，挡不到门
			var q := MeshInstance3D.new(); var qm := QuadMesh.new(); qm.size = Vector2(0.97, 2.24); qm.material = m; q.mesh = qm; q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			q.position.z = -side * (h[2] / 2 + 0.012); q.rotation.y = 0.0 if side > 0 else PI; g.add_child(q)
		var fl := MeshInstance3D.new(); var fm := PlaneMesh.new(); fm.size = Vector2(0.97, h[2] + 0.16); fm.material = m; fl.mesh = fm; fl.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; fl.position.y = -1.1 - 0.012; g.add_child(fl)      # 门底下那条缝
		_gap[d] = g
		_solid(d, h)
## 门扇的碰撞跟着门转；门洞底下补一条地，跟地板一样高，两间房中间不会踩空
func _solid(d: String, h: Array) -> void:
	var n := _leaf(d); var y: float = plan.rooms[plan.doors[d].rooms[0]][4]
	if n:
		var box := AABB(); var first := true; var inv := n.global_transform.affine_inverse()
		for m: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
			var a: AABB = (inv * m.global_transform) * m.get_aabb(); box = a if first else box.merge(a); first = false
		var b := AnimatableBody3D.new(); b.name = "门扇碰撞"; b.sync_to_physics = false; var cs := CollisionShape3D.new(); var bs := BoxShape3D.new(); var sz := box.size; var thin := 0 if sz.x < sz.z else 2
		sz[thin] = minf(sz[thin], 0.05); bs.size = sz; cs.shape = bs; cs.position = box.get_center(); b.add_child(cs); n.add_child(b)
	var s := StaticBody3D.new(); s.name = "门洞地_" + d; var c := CollisionShape3D.new(); var fb := BoxShape3D.new(); fb.size = Vector3(0.97, 0.10, h[2] + 0.30); c.shape = fb; s.add_child(c); add_child(s)
	s.position = Vector3(h[0], y - 0.05, -h[1]); s.rotation.y = PI / 2 if h[3] else 0.0
func _room(r: String) -> Node3D:
	for c in get_children(): if String(c.name).begins_with(r + "_"): return c
	return null
func _leaf(d: String) -> Node3D:
	if not plan.doors.has(d): return null
	var r := _room(plan.doors[d].leaf[0])
	for c in r.get_node("会动的").get_children(): if String(c.name).contains(plan.doors[d].leaf[1]): return c
	return null
## 天色变、换画面设置的时候叫一次：exposure、aces 跟环境一样；day 1 = 白天，0 = 夜里
func set_light(exposure: float, aces := true, day := 1.0) -> void:
	for r in plan.rooms:
		var n := _room(r)
		if n: n.set_tonemap(exposure, aces); n.day = day
## 换时刻："早上"、"白天"、"傍晚"、"晚上"
func set_time(t: String) -> void:
	for r in plan.rooms:
		var n := _room(r)
		if n: n.set_time(t)
func set_outer(d: String, on: bool) -> void: open[d] = on
func set_open(d: String, on: bool, seconds := 0.7) -> void:
	open[d] = on; var n := _leaf(d)
	if _gap.has(d):
		if on: _gap[d].visible = false
		else: get_tree().create_timer(maxf(seconds, 0.01)).timeout.connect(func(): _gap[d].visible = not open[d])
	if n == null: return
	var to := deg_to_rad(plan.doors[d].leaf[2] + ((plan.doors[d].leaf[3] if plan.doors[d].leaf.size() > 3 else -88.0) if on else 0.0))
	if seconds <= 0.0 or not is_inside_tree(): n.rotation.y = to; return
	create_tween().set_trans(Tween.TRANS_SINE).tween_property(n, "rotation:y", to, seconds)
func shown(p: Vector3) -> Array:      # p：相机在房子坐标里的位置
	var u := p.x; var v := -p.z; var s := {}
	for r in plan.rooms:
		var b: Array = plan.rooms[r]
		if u > b[0] - 0.13 and u < b[2] + 0.13 and v > b[1] - 0.13 and v < b[3] + 0.13 and p.y > b[4] - 0.3 and p.y < b[4] + b[5] + 0.3: s[r] = true
	if s.is_empty():
		var o := _out
		if Vector2(maxf(maxf(o[0] - u, u - o[2]), 0.0), maxf(maxf(o[1] - v, v - o[3]), 0.0)).length() > 24.0: return []
		for r in plan.windows:
			var w: String = plan.windows[r]
			if (v < o[1] and "S" in w) or (v > o[3] and "N" in w) or (u < o[0] and "W" in w) or (u > o[2] and "E" in w): s[r] = true
		for d in plan.outer: if open[d]: s[plan.outer[d]] = true
	for i in 3:
		for j in plan.joined: if s.has(j[0]) or s.has(j[1]): s[j[0]] = true; s[j[1]] = true
		for d in plan.doors:
			var a: Array = plan.doors[d].rooms
			if open[d] and (s.has(a[0]) or s.has(a[1])): s[a[0]] = true; s[a[1]] = true
	return s.keys()
func _process(dt: float) -> void:
	_t -= dt
	if _t > 0.0 or not hide_rooms or Engine.is_editor_hint(): return
	_t = 0.15; var c := get_viewport().get_camera_3d()
	if c == null: return
	var s := shown(global_transform.affine_inverse() * c.global_position)
	for r in plan.rooms:
		var n := _room(r)
		if n: n.show_inside(r in s)
