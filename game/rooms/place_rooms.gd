extends RefCounted
## 把三家的里面放进已经摆好的外面，位置、方向、门和灯都接好。整个游戏叫一次：
##   var rooms = preload("res://rooms/place_rooms.gd").new()
##   rooms.put(坡上两家的节点, 样板11082的节点)      # 两个都已经在场景里；少一个就给 null
## 以后开门、换时刻都叫这里，里面和外面一起动：
##   rooms.set_open("11051_前门", true)    rooms.set_time("晚上")
const AT := {
	"11051": Transform3D(Basis(Vector3(-.417409, 0, .908719), Vector3(0, 1, 0), Vector3(-.908719, 0, -.417409)), Vector3(-18.8601, 4.5, -8.6102)),
	"11084": Transform3D(Basis.IDENTITY, Vector3(0, 1.07, 0)),
	"11082": Transform3D.IDENTITY}
## 外面那扇门的名字: [哪一家, 里面的门号]
const OUTER := {
	"11051_前门": ["11051", "M1"], "11051_后门": ["11051", "M2"], "11051_库房_左": ["11051", "M3"], "11051_库房_右": ["11051", "M3"],
	"11084_前门": ["11084", "M1"], "11084_后门": ["11084", "M2"],
	"11082_前门": ["11082", "M1"], "11082_后门": ["11082", "M2"]}
var inside := {}      # 门牌: 里面的节点
var _slope: Node3D
var _house: Node3D
func put(slope: Node3D, house_11082: Node3D) -> Dictionary:
	_slope = slope; _house = house_11082
	if slope:
		_clear_old(slope)
		for h in ["11051", "11084"]: _add(slope, h)
		slope.set_interior(true)
		_sills(slope)
	if house_11082: _add(house_11082, "11082"); house_11082.set_interior(true)
	return inside
## 原来库房、楼梯、过道的粗模型，它们的碰撞和三盏灯
func _clear_old(s: Node3D) -> void:
	var old: Array[Node] = []
	for n in ["Near/inside_51", "lamp_corridor", "lamp_store", "lamp_store_2"]:
		if s.has_node(n): old.append(s.get_node(n))
	for c in s.get_node("Solid").get_children(): if String(c.name).begins_with("inside_") or c.name == "stairs_164": old.append(c)
	for n in old: n.get_parent().remove_child(n); n.queue_free()
## 外门门槛底下的碰撞：屋里的地和门口的平台之间有 1 到 4 厘米的缝，人会卡住，这里铺平。看不见，只有碰撞
## 每扇门: [宽, 往屋里, 往屋外]，米，从合页那一边和门扇中线量；顶跟门口的地一样高
const SILL := {"11051_前门": [1.06, .5, .2], "11051_后门": [.86, .5, .2], "11051_库房_左": [1.5, .6, .0], "11084_前门": [1.06, .2, .3], "11084_后门": [.86, .2, .3]}
func _sills(s: Node3D) -> void:
	var b := StaticBody3D.new(); b.name = "门槛碰撞"
	var solid := s.get_node("Solid") as CollisionObject3D
	b.collision_layer = solid.collision_layer; b.collision_mask = solid.collision_mask; s.add_child(b)
	for id in SILL:
		var w: Array = SILL[id]; var leaf: Node3D = s._leaf[id]
		var t := Transform3D(Basis(Vector3.UP, s._base[id]), leaf.position)      # Near 没有移动过，所以就是坡上两家自己的坐标
		var box := BoxShape3D.new(); box.size = Vector3(w[0], .2, w[1] + w[2])
		var c := CollisionShape3D.new(); c.name = id; c.shape = box
		c.transform = t * Transform3D(Basis.IDENTITY, Vector3(.02 + w[0] * .5, -.1, (w[2] - w[1]) * .5)); b.add_child(c)
func _add(parent: Node3D, h: String) -> void:
	var r: Node3D = load("res://rooms/maiqiu_%s/inside_%s.tscn" % [h, h]).instantiate()
	r.name = "里面_" + h; r.transform = AT[h]; parent.add_child(r); inside[h] = r
## 大门、后门、库房门。名字在 OUTER；院子里的门照旧叫外面那套的 set_open
func set_open(id: String, on: bool, seconds := 0.7) -> void:
	var o: Array = OUTER[id]; var out := _house if o[0] == "11082" else _slope
	var key: String = o[1] if o[0] == "11082" else id
	if o[1] == "M3": out.set_open(id, on, seconds)
	elif out._open[key] != on:      # 大门、后门只开到 82 度：再开，门扇会切进木门套和墙
		out._open[key] = on
		out.create_tween().set_trans(Tween.TRANS_SINE).tween_property(out._leaf[key], "rotation:y", out._base[key] + (deg_to_rad(82.0) if on else 0.0), seconds)
	var any := on
	if o[1] == "M3": any = out.is_open("11051_库房_左") or out.is_open("11051_库房_右")
	if any: inside[o[0]].set_outer(o[1], true)
	else: out.get_tree().create_timer(maxf(seconds, .01)).timeout.connect(func(): if not _any(o, id, out): inside[o[0]].set_outer(o[1], false))
## 库房有两扇，有一扇开着就算开着
func _any(o: Array, id: String, out: Node3D) -> bool:
	if o[1] == "M3": return out.is_open("11051_库房_左") or out.is_open("11051_库房_右")
	return out.is_open(o[1] if o[0] == "11082" else id)
## 屋里的门：set_door("11051", "M5", true)
func set_door(h: String, d: String, on: bool, seconds := 0.7) -> void: inside[h].set_open(d, on, seconds)
## "早上"、"白天"、"傍晚"、"晚上"。只换屋里；外面照外面的说明
func set_time(t: String) -> void: for h in inside: inside[h].set_time(t)
## 环境的曝光和算法变了叫一次，跟环境的 tonemap 一样
func set_tonemap(exposure: float, aces: bool) -> void:
	for h in inside: for r in inside[h].get_children(): if r.has_method("set_tonemap"): r.set_tonemap(exposure, aces)
