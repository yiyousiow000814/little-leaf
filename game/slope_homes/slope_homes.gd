## 麦丘村坡上两家，11084 和 11051，连同院子、围墙、门和后院水池。
## 放到世界：position = (7302.87, 63.50, 8640.87)，rotation_degrees.y = 154.58，scale = 1。X 是沿着街往左家走的方向，看说明.md 的图。
extends Node3D

## 编号: [节点名, 全开角度（度，绕 Y）, 门扇宽, 门扇高, 往哪边伸]
const LEAVES := {
	"11084_前门": ["house_84_door_S", 82.0, 1.100, 2.13, 1],
	"11084_后门": ["house_84_door_N", 82.0, 0.900, 2.08, 1],
	"11051_前门": ["house_51_door_S", 82.0, 1.100, 2.13, 1],
	"11051_后门": ["house_51_door_W", 82.0, 0.900, 2.08, 1],
	"11051_库房_左": ["house_51_store_a", -95.0, 0.750, 1.98, 1],
	"11051_库房_右": ["house_51_store_b", 95.0, 0.750, 1.98, -1],
	"11051_院门": ["gate_1", 86.0, 0.980, 1.19, 1],
	"11051_后院门": ["gate_2", -80.0, 0.980, 1.19, 1],
}
const CAR_GATE := Vector2(3.34, -3.36)  # 推拉大门：门长，打开时往旁边滑多少
## 这些门里面的房间还没有来（库房在重做），先开不了；室内放好以后叫 set_interior(true) 就可以开。
const WAIT_INSIDE := ["11084_前门", "11084_后门", "11051_前门", "11051_后门", "11051_库房_左", "11051_库房_右"]
## 窗里的光落到窗外的地上和墙上：[哪一家, 位置]
const SPILL := [
	[84, Vector3(4.15, 2.5, .75)], [84, Vector3(-4.25, 2.5, .75)], [84, Vector3(-1.42, 2.5, -9.45)],
	[51, Vector3(-14.72, 5.95, 1.39)], [51, Vector3(-21.36, 5.95, -4.97)], [51, Vector3(-8.56, 5.95, -11.97)],
]
const SPILL_POWER := 0.4
const NEAR_END := 90.0
const PLANT_END := 70.0

const SURFACE := preload("res://house_11082/materials/surface.gdshader")
const LEAF := preload("res://house_11082/materials/leaf.gdshader")
const GLASS := preload("res://house_11082/materials/glass.gdshader")
const ROOM := preload("res://slope_homes/materials/room.gdshader")
const WINDOW_ROOM := preload("res://slope_homes/materials/window_room.gdshader")
const SWAY := preload("res://slope_homes/materials/sway.gdshader")
const LILY := preload("res://slope_homes/materials/lily.gdshader")
const FISH := preload("res://slope_homes/materials/fish.gdshader")
const WATER := preload("res://slope_homes/materials/water.gdshader")

## 三条鱼自己游：[身长, 水面下多深, 圈的大小, 平常一秒游几米, 起点, 顺着还是倒着]
const SWIM := [
	[0.36, 0.10, 0.47, 0.17, 0.4, 1.0],
	[0.31, 0.155, 0.40, 0.14, 2.9, -1.0],
	[0.33, 0.215, 0.31, 0.12, 4.6, 1.0],
]
const POOL_MID := Vector3(0.1, -0.19, -15.8)  # 水池中间，高度是水面
const SWIM_RANGE := 40.0                      # 人离水池这么近，鱼才算、才画

static var _made := {}  # 材质名 → 材质，整套共用一份

var _spill: Array[OmniLight3D] = []
var _fish := []
var _clock := 0.0
var _leaf := {}
var _base := {}
var _open := {}
var _inside := false
var _car: Node3D
var _car_x := 0.0

func _ready() -> void:
	for id in LEAVES:
		var d: Array = LEAVES[id]
		var n: Node3D = $Near.get_node(NodePath(d[0]))
		_leaf[id] = n
		_base[id] = n.rotation.y
		_open[id] = false
		_block(n, Vector3(d[2], d[3], 0.06), Vector3(d[4] * d[2] * 0.5, d[3] * 0.5, 0.0))
	_car = $Near/gate_car
	_car_x = _car.position.x
	_open["11084_车门"] = false
	_block(_car, Vector3(CAR_GATE.x, 1.15, 0.08), Vector3(CAR_GATE.x * 0.5, 0.62, 0.0))
	for piece in $Near.get_children():
		for m in piece.find_children("*", "MeshInstance3D", true, false):
			if piece.name == "inside_51":
				m.layers = 2  # 只有这一层吃挂灯，灯光不会漏到外面
			_dress(m, piece.name == "inside_51")
			if piece.name in ["pond_reed", "pond_lily", "plants"]:  # 会被风吹动、会漂的叶子
				_alive(m, piece.name)
			# 瓦、砖是一块一块的，自己投影会在自己身上出条纹；影子由下面的 shadow 来投
			if piece.name in ["house_84", "house_51", "walls"]:
				m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			m.visibility_range_end = PLANT_END if piece.name in ["plants", "pond", "pond_reed", "pond_lily"] else NEAR_END
			m.visibility_range_end_margin = 6.0
			if piece.name == "pond_reed":  # 细叶子的影子落在石头上会碎成一块块
				m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for m in $shadow.find_children("*", "MeshInstance3D", true, false):
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
		m.visibility_range_end = NEAR_END
	for p in [$window_rooms, $ground, $pond_water, $far]:
		for m in p.find_children("*", "MeshInstance3D", true, false):
			_dress(m, p == $window_rooms)
			if p == $far:
				m.visibility_range_begin = NEAR_END
				m.visibility_range_begin_margin = 6.0
			if p == $pond_water:
				m.visibility_range_end = PLANT_END
				m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for d in SPILL:
		var l := OmniLight3D.new()
		l.light_color = Color("#ffc888")
		l.light_energy = 0.0
		l.omni_range = 5.0
		l.omni_attenuation = 1.3
		l.shadow_enabled = false  # 不要开影子，gl_compatibility 里会直接加上去变白
		l.distance_fade_enabled = true
		l.distance_fade_begin = 30.0
		l.distance_fade_length = 10.0
		l.visible = false
		l.position = d[1]
		l.set_meta("home", d[0])
		add_child(l)
		_spill.append(l)
	for i in SWIM.size():
		var n: Node3D = $Pond.get_node("fish_%d" % (i + 1))
		var mat := ShaderMaterial.new()
		mat.shader = FISH
		mat.set_shader_parameter("len", SWIM[i][0])
		mat.set_shader_parameter("sun_on", 1.0)
		mat.set_shader_parameter("ground", global_position.y - 0.6)
		mat.set_shader_parameter("detail_on", 0.0)
		_made["fish_%d" % i] = mat
		for m in n.find_children("*", "MeshInstance3D", true, false):
			m.material_override = mat
			m.visibility_range_end = SWIM_RANGE
			m.extra_cull_margin = 0.2
		_fish.append({"node": n, "mat": mat, "way": SWIM[i][4], "phase": i * 2.1, "speed": 0.0, "yaw": 0.0, "turn": 0.0, "give": 0.0})
	_swim(0.0)
	set_process(true)
	$grass.material_override = _sway_material("grass")
	$grass.visibility_range_end = 45.0

func _block(n: Node3D, size: Vector3, at: Vector3) -> void:
	var body := AnimatableBody3D.new()
	body.sync_to_physics = false
	var col := CollisionShape3D.new()
	var b := BoxShape3D.new()
	b.size = size
	col.shape = b
	col.position = at
	body.add_child(col)
	n.add_child(body)

## 室内模型加载好以后叫一次 set_interior(true)，窗后面的假房间就收起来。
func set_interior(loaded: bool) -> void:
	_inside = loaded
	$window_rooms.visible = not loaded

func is_open(id: String) -> bool:
	return _open.get(id, false)

func set_open(id: String, open: bool, seconds := 0.7) -> void:
	if not _open.has(id) or _open[id] == open:
		return
	if open and id in WAIT_INSIDE and (not _inside or (id.begins_with("11051_") and get_meta(&"a18_11051_interior_held",false))):
		return
	_open[id] = open
	var t := create_tween().set_trans(Tween.TRANS_SINE)
	if id == "11084_车门":
		t.tween_property(_car, "position:x", _car_x + (CAR_GATE.y if open else 0.0), seconds * 3.0)
	else:
		t.tween_property(_leaf[id], "rotation:y", _base[id] + (deg_to_rad(LEAVES[id][1]) if open else 0.0), seconds)

func toggle(id: String) -> void:
	set_open(id, not is_open(id))

## room：屋里，太阳照不进去。
func _dress(m: MeshInstance3D, room := false) -> void:
	for i in m.mesh.get_surface_count():
		var old := m.mesh.surface_get_material(i)
		if old == null:
			continue
		var id: String = old.resource_name + ("_lamp" if m.layers == 2 else "_win" if room else "")
		if not _made.has(id):
			var mat := ShaderMaterial.new()
			mat.resource_name = id
			match old.resource_name:
				"mq_glass": mat.shader = GLASS
				"mq_leaf": mat.shader = LEAF
				"mq_water": mat.shader = WATER
				_: mat.shader = SURFACE if not room else ROOM if m.layers == 2 else WINDOW_ROOM
			if old is BaseMaterial3D and old.albedo_texture:
				mat.set_shader_parameter("detail", old.albedo_texture)
			mat.set_shader_parameter("ground", global_position.y - 0.12)
			mat.set_shader_parameter("sun_on", 0.0 if room else 1.0)
			_made[id] = mat
		m.set_surface_override_material(i, _made[id])

func _process(delta: float) -> void:
	var cam := get_viewport().get_camera_3d()
	if cam == null or cam.global_position.distance_squared_to(to_global(POOL_MID)) > SWIM_RANGE * SWIM_RANGE:
		return
	_swim(minf(delta, 0.1))

## 鱼走的路：绕着水池，一圈跟一圈不一样，不会走到石头和鸢尾里。way 是走了多少弧度。
func _lane(i: int, way: float) -> Vector2:
	var q: float = way * SWIM[i][5]
	var r: float = 1.95 * (1.0 + .34 * cos(q - .25) ** 2 + .13 * cos(3.0 * q + .9) - .10 * sin(2.0 * q + .4) + .05 * cos(5.0 * q))
	var s: float = SWIM[i][2] * (1.0 + .26 * sin(way * .382 + i * 2.0) + .20 * sin(way * .786 + i))
	return Vector2(POOL_MID.x + .12 * sin(way * .271 + i * 1.7) + 1.22 * r * s * cos(q), POOL_MID.z + .10 * sin(way * .217 + i) - .93 * r * s * sin(q))

func _swim(delta: float) -> void:
	_clock += delta
	for i in _fish.size():
		var f: Dictionary = _fish[i]
		# 有时快一点，有时慢慢停下来漂着，过一会再走
		var mood: float = .5 + .5 * sin(_clock * (.21 + .03 * i) + i * 2.3) * sin(_clock * .13 + i * 1.1) + .25 * sin(_clock * .47 + i)
		var want: float = SWIM[i][3] * lerpf(.10, 1.4, smoothstep(.20, .72, mood))
		f.speed = lerpf(f.speed, want, 1.0 - exp(-delta * 1.1)) if delta > 0.0 else want
		var a: Vector2 = _lane(i, f.way)
		var step: Vector2 = (_lane(i, f.way + .01) - a) / .01
		f.way += f.speed * delta / maxf(step.length(), .05)
		a = _lane(i, f.way)
		step = _lane(i, f.way + .01) - a
		var yaw: float = atan2(-step.y, step.x)
		var bend: float = angle_difference(f.yaw, yaw) / maxf(delta, .001) if delta > 0.0 else 0.0
		f.yaw = yaw
		f.turn = lerpf(f.turn, clampf(bend * .9, -.5, .5), 1.0 - exp(-delta * 2.5))
		f.phase = fmod(f.phase + delta * (1.6 + 42.0 * f.speed), TAU * 2.0)
		var n: Node3D = f.node
		# 两条碰到一起的时候，深的那条再沉一点，浅的让上去一点，不会穿过去
		var give := 0.0
		for j in _fish.size():
			if j != i:
				var o: Vector3 = _fish[j].node.position
				var near: float = 1.0 - smoothstep(.16, .42, Vector2(o.x - a.x, o.z - a.y).length())
				give += near * (-.035 if j < i else .02 if i > 0 else 0.0)
		f.give = lerpf(f.give, clampf(give, -.04, .02), 1.0 - exp(-delta * 4.0))
		n.position = Vector3(a.x, POOL_MID.y - SWIM[i][1] + f.give + .008 * sin(_clock * .5 + i * 2.0), a.y)
		n.rotation = Vector3(0.0, yaw, 0.0)
		f.mat.set_shader_parameter("phase", f.phase)
		f.mat.set_shader_parameter("beat", clampf(.22 + f.speed / SWIM[i][3] * .75, .22, 1.25))
		f.mat.set_shader_parameter("turn", f.turn)

## 风变的时候叫一次，方向和大小跟游戏的 leaf_breeze 前两个数一样。平常是 (.85, .53)。
static func set_wind(wind: Vector2) -> void:
	for mat in _made.values():
		if mat.shader == SWAY:
			mat.set_shader_parameter("wind", wind)

func _alive(m: MeshInstance3D, piece: String) -> void:
	m.extra_cull_margin = 0.3
	for i in m.mesh.get_surface_count():
		if piece == "plants" and m.mesh.surface_get_material(i).resource_name != "mq_leaf":
			continue
		m.set_surface_override_material(i, _sway_material(piece))

func _sway_material(id: String) -> ShaderMaterial:
	if not _made.has("sway_" + id):
		var mat := ShaderMaterial.new()
		mat.resource_name = "sway_" + id
		mat.shader = LILY if id == "pond_lily" else SWAY
		if id == "grass":  # 草：根在地上，梢歪一点点
			mat.set_shader_parameter("base_y", 0.0)
			mat.set_shader_parameter("span", 0.15)
			mat.set_shader_parameter("bend", 0.022)
		elif id == "pond_reed":  # 鸢尾：水面以下不动
			mat.set_shader_parameter("span", 0.8)
			mat.set_shader_parameter("bend", 0.10)
		elif id == "plants":  # 花盆和花坛里的叶子：枝子不动，叶子轻轻晃一厘米
			mat.set_shader_parameter("base_y", -5.0)
			mat.set_shader_parameter("bend", 0.005)
		_made["sway_" + id] = mat
	return _made["sway_" + id]

func set_lamps(home_84: float, home_51: float) -> void:
	for l in _spill:
		l.light_energy = SPILL_POWER * (home_84 if l.get_meta("home") == 84 else home_51)
		l.visible = l.light_energy > .01
	for mat in _made.values():
		if mat.shader == WINDOW_ROOM:
			mat.set_shader_parameter("lamp", Vector2(home_84, home_51))

## 天色变的时候叫一次，跟 11082 同一个用法。
## 下午两点：set_light(1.0, false)。晚上八点到早上五点：set_light(1.0, false, Vector3(.115,.19,.40), Vector3(.15,.22,.43))，再叫 set_lamps(1.0, 1.0)。
static func set_light(exposure: float, aces := true, day_sky := Vector3.ONE, sun := Vector3.ONE) -> void:
	for mat in _made.values():
		mat.set_shader_parameter("exposure", exposure)
		mat.set_shader_parameter("aces", aces)
		mat.set_shader_parameter("day_sky", day_sky)
		mat.set_shader_parameter("sun_k", sun)
