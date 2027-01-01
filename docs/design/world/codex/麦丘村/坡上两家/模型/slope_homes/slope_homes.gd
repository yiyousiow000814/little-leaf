## 麦丘村坡上两家，11084 和 11051，连同院子、围墙、门和后院水池。
## 放到世界：position = (7302.87, 63.50, 8640.87)，rotation_degrees.y = 154.58，scale = 1。X 是沿着街往左家走的方向，看说明.md 的图。
extends Node3D

## 编号: [节点名, 全开角度（度，绕 Y）, 门扇宽, 门扇高, 往哪边伸]
const LEAVES := {
	"11084_前门": ["house_84_door_S", 100.0, 1.100, 2.13, 1],
	"11084_后门": ["house_84_door_N", 100.0, 0.900, 2.08, 1],
	"11051_前门": ["house_51_door_S", 100.0, 1.100, 2.13, 1],
	"11051_后门": ["house_51_door_W", 100.0, 0.900, 2.08, 1],
	"11051_库房_左": ["house_51_store_a", -95.0, 0.750, 1.98, 1],
	"11051_库房_右": ["house_51_store_b", 95.0, 0.750, 1.98, -1],
	"11051_院门": ["gate_1", 86.0, 0.980, 1.19, 1],
	"11051_后院门": ["gate_2", -80.0, 0.980, 1.19, 1],
}
const CAR_GATE := Vector2(3.34, -3.36)  # 推拉大门：门长，打开时往旁边滑多少
## 这些门里面的房间还没有来（库房在重做），先开不了；室内放好以后叫 set_interior(true) 就可以开。
const WAIT_INSIDE := ["11084_前门", "11084_后门", "11051_前门", "11051_后门", "11051_库房_左", "11051_库房_右"]
const NEAR_END := 90.0
const PLANT_END := 70.0

const SURFACE := preload("res://house_11082/materials/surface.gdshader")
const LEAF := preload("res://house_11082/materials/leaf.gdshader")
const GLASS := preload("res://house_11082/materials/glass.gdshader")
const ROOM := preload("res://slope_homes/materials/room.gdshader")
const WATER := preload("res://slope_homes/materials/water.gdshader")

static var _made := {}  # 材质名 → 材质，整套共用一份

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
			# 瓦、砖是一块一块的，自己投影会在自己身上出条纹；影子由下面的 shadow 来投
			if piece.name in ["house_84", "house_51", "walls"]:
				m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			m.visibility_range_end = PLANT_END if piece.name in ["plants", "pond", "pond_reed"] else NEAR_END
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
	$grass.material_override = _leaf_material()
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
	if open and not _inside and id in WAIT_INSIDE:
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
		var id: String = old.resource_name + ("_lamp" if m.layers == 2 else "_room" if room else "")
		if not _made.has(id):
			var mat := ShaderMaterial.new()
			mat.resource_name = id
			match old.resource_name:
				"mq_glass": mat.shader = GLASS
				"mq_leaf": mat.shader = LEAF
				"mq_water": mat.shader = WATER
				_: mat.shader = ROOM if room and m.layers == 2 else SURFACE
			if old is BaseMaterial3D and old.albedo_texture:
				mat.set_shader_parameter("detail", old.albedo_texture)
			mat.set_shader_parameter("ground", global_position.y - 0.12)
			mat.set_shader_parameter("sun_on", 0.0 if room else 1.0)
			_made[id] = mat
		m.set_surface_override_material(i, _made[id])

func _leaf_material() -> ShaderMaterial:
	if not _made.has("mq_leaf"):
		var mat := ShaderMaterial.new()
		mat.shader = LEAF
		_made["mq_leaf"] = mat
	return _made["mq_leaf"]

## 天色变的时候叫一次，跟 11082 同一个用法。
static func set_light(exposure: float, aces := true, day_sky := Vector3.ONE, sun := Vector3.ONE) -> void:
	for mat in _made.values():
		mat.set_shader_parameter("exposure", exposure)
		mat.set_shader_parameter("aces", aces)
		mat.set_shader_parameter("day_sky", day_sky)
		mat.set_shader_parameter("sun_k", sun)
