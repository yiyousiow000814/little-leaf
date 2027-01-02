## 麦丘村 11082 的外面。原点在正面墙外皮正中、一楼地板；X 往右（从街上看），-Z 往屋里。
## 放到世界：position = (7287.26, 64.20, 8528.13)，rotation_degrees.y = 231.34，scale = 1。
extends Node3D

## 编号: [节点名, 全开角度（度，绕 Y）, 一开始开着吗, 门扇宽, 门扇高, 往哪边伸]
const LEAVES := {
	"M1": ["door_M1", 100.0, false, 1.10, 2.18, 1],
	"M2": ["door_M2", 100.0, false, 0.90, 2.18, 1],
	"G1_左": ["gate_G1_left", 71.6, true, 0.915, 0.98, 1],
	"G1_右": ["gate_G1_right", -71.6, false, 0.915, 0.98, -1],
	"G2_左": ["gate_G2_left", 80.0, false, 1.685, 0.98, 1],
	"G2_右": ["gate_G2_right", -80.0, false, 1.685, 0.98, -1],
}
const PLANTS := ["flowers", "lavender", "vegetable_bed", "shrub_A", "shrub_B", "shrub_C", "shrub_D", "shrub_E"]
## 窗里的光落到窗外的地上和墙上
const SPILL := [Vector3(-3.55, 1.6, 1.35), Vector3(3.65, 1.6, 1.35), Vector3(-6.65, 1.6, -2.18), Vector3(-2.77, 1.6, -10.1)]
const SPILL_POWER := 0.4
const NEAR_END := 90.0
const PLANT_END := 70.0

const SURFACE := preload("res://house_11082/materials/surface.gdshader")
const LEAF := preload("res://house_11082/materials/leaf.gdshader")
const GLASS := preload("res://house_11082/materials/glass.gdshader")

static var _made := {}  # 材质名 → 材质，整套共用一份

var _spill: Array[OmniLight3D] = []
var _leaf := {}
var _base := {}
var _open := {}

func _ready() -> void:
	for id in LEAVES:
		var d: Array = LEAVES[id]
		var n: Node3D = $Outside.get_node_or_null(d[0])
		if n == null:
			push_error("11082 少了 " + d[0])
			continue
		_leaf[id] = n
		# 前门、后门导出时是关着的；院门左扇导出时开着 71.6 度
		_base[id] = n.rotation.y - (deg_to_rad(d[1]) if d[2] else 0.0)
		_open[id] = d[2]
		var body := AnimatableBody3D.new()
		body.sync_to_physics = false  # 门扇是跟着上一层转的
		var col := CollisionShape3D.new()
		var box := BoxShape3D.new()
		box.size = Vector3(d[3], d[4], 0.06)
		col.shape = box
		col.position = Vector3(d[5] * d[3] * 0.5, d[4] * 0.5, 0.0)
		body.add_child(col)
		n.add_child(body)
	for piece in $Outside.get_children():
		for m in piece.find_children("*", "MeshInstance3D", true, false):
			_dress(m)
			# 瓦和石头是一块一块的，自己投影会漏光、会在自己身上出条纹；
			# 影子由 roof_shadow（屋顶）和 wall_shadow（往里缩 6 厘米的实心墙）来投
			if piece.name in ["house_roof", "house_body", "yard_wall", "paving_steps", "vegetable_bed"]:
				m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			m.visibility_range_end = PLANT_END if piece.name in PLANTS else NEAR_END
			m.visibility_range_end_margin = 6.0
	for m in $window_rooms.find_children("*", "MeshInstance3D", true, false):
		_dress(m, true)
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for m in $ground.find_children("*", "MeshInstance3D", true, false):
		_dress(m)
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF  # 地面自己投影会出横纹
	$grass.material_override = _leaf_material()
	for m in $roof_shadow.find_children("*", "MeshInstance3D", true, false) + $wall_shadow.find_children("*", "MeshInstance3D", true, false):
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
		m.visibility_range_end = NEAR_END
	for m in $far.find_children("*", "MeshInstance3D", true, false):
		_dress(m)
	for m in $far.find_children("*", "MeshInstance3D", true, false):
		m.visibility_range_begin = NEAR_END
		m.visibility_range_begin_margin = 6.0

	for at in SPILL:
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
		l.position = at
		add_child(l)
		_spill.append(l)

## 晚上开灯 set_lamps(1.0)，睡了 set_lamps(0.0)。窗后面的房间变暖黄，窗外落一点光。
func set_lamps(on: float) -> void:
	for l in _spill:
		l.light_energy = SPILL_POWER * on
		l.visible = on > 0.01
	for id in _made:
		if id.ends_with("_room"):
			_made[id].set_shader_parameter("lamp", on)

## 室内模型加载好以后叫一次 set_interior(true)，窗后面的假房间就收起来。
func set_interior(loaded: bool) -> void:
	$window_rooms.visible = not loaded

func is_open(id: String) -> bool:
	return _open.get(id, false)

func set_open(id: String, open: bool, seconds := 0.7) -> void:
	if not _leaf.has(id) or _open[id] == open:
		return
	_open[id] = open
	var to: float = _base[id] + (deg_to_rad(LEAVES[id][1]) if open else 0.0)
	create_tween().set_trans(Tween.TRANS_SINE).tween_property(_leaf[id], "rotation:y", to, seconds)

func toggle(id: String) -> void:
	set_open(id, not is_open(id))

## 材质：模型里的 mq_ 材质换成动画风的。颜色来自模型的顶点颜色，贴图只有很轻的深浅。
## room：窗后面的房间，太阳照不进去。
func _dress(m: MeshInstance3D, room := false) -> void:
	for i in m.mesh.get_surface_count():
		var old := m.mesh.surface_get_material(i)
		if old == null:
			continue
		var id := old.resource_name + ("_room" if room else "")
		if not _made.has(id):
			var mat := ShaderMaterial.new()
			mat.resource_name = id
			match id:
				"mq_glass":
					mat.shader = GLASS
				"mq_leaf":
					mat.shader = LEAF
				_:
					mat.shader = SURFACE
			if old is BaseMaterial3D and old.albedo_texture:
				mat.set_shader_parameter("detail", old.albedo_texture)
			if room:
				mat.set_shader_parameter("sun_on", 0.0)
			mat.set_shader_parameter("ground", global_position.y - 0.15)
			_made[id] = mat
		m.set_surface_override_material(i, _made[id])

func _leaf_material() -> ShaderMaterial:
	if not _made.has("mq_leaf"):
		var mat := ShaderMaterial.new()
		mat.shader = LEAF
		_made["mq_leaf"] = mat
	return _made["mq_leaf"]

## 天色变的时候叫一次。exposure、aces：环境现在的 tonemap；day_sky：天光是中午的几倍；sun：太阳（中午 1,1,1，黄昏 1,.72,.45）。
## 晚上八点到早上五点（月光）：set_light(1.0, false, Vector3(.115,.19,.40), Vector3(.15,.22,.43))，再叫 set_lamps(1.0)。
static func set_light(exposure: float, aces := true, day_sky := Vector3.ONE, sun := Vector3.ONE) -> void:
	for mat in _made.values():
		mat.set_shader_parameter("exposure", exposure)
		mat.set_shader_parameter("aces", aces)
		mat.set_shader_parameter("day_sky", day_sky)
		mat.set_shader_parameter("sun_k", sun)
