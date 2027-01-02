## 麦丘村房子共用的脚本。原点在正面墙外皮正中、一楼地板；X 往右（从街上看），-Z 往屋里。
## 每家放在哪里写在那一家场景根节点的 world_position 和 world_rotation_y 里。
extends Node3D

@export var world_position := Vector3.ZERO
@export var world_rotation_y := 0.0
## 编号: [节点名, 全开角度（度，绕 Y）, 门扇宽, 门扇高, 一开始开着吗]
@export var leaves := {}
## 离远了先收起来的小东西
@export var small_things: PackedStringArray = []
## 窗里的光落到窗外的地上和墙上，窗外 75 厘米
@export var spill: PackedVector3Array = []
const SPILL_POWER := 0.4
const NO_SHADOW := ["house_roof", "house_body"]
const NEAR_END := 90.0
const SMALL_END := 70.0

const SURFACE := preload("res://maiqiu_houses/materials/surface.gdshader")
const LEAF := preload("res://maiqiu_houses/materials/leaf.gdshader")
const GLASS := preload("res://maiqiu_houses/materials/glass.gdshader")

static var _made := {}  # 材质名 → 材质，整套共用一份

var _spill: Array[OmniLight3D] = []
var _leaf := {}
var _base := {}
var _open := {}

func _ready() -> void:
	for id in leaves:
		var d: Array = leaves[id]
		var n: Node3D = $Outside.get_node_or_null(d[0])
		if n == null:
			push_error(name + " 少了 " + d[0])
			continue
		_leaf[id] = n
		_base[id] = n.rotation.y
		_open[id] = d[4]
		if d[4]:
			n.rotation.y += deg_to_rad(d[1])
		var body := AnimatableBody3D.new()
		body.sync_to_physics = false  # 门扇是跟着上一层转的
		var col := CollisionShape3D.new()
		var box := BoxShape3D.new()
		box.size = Vector3(d[2], d[3], 0.06)
		col.shape = box
		col.position = Vector3(d[2] * 0.5, d[3] * 0.5, 0.0)
		body.add_child(col)
		n.add_child(body)
	for piece in $Outside.get_children():
		for m in piece.find_children("*", "MeshInstance3D", true, false):
			_dress(m)
			# 瓦和石头是一块一块的，自己投影会漏光、会出条纹；影子由 roof_shadow 和 wall_shadow 来投
			if piece.name in NO_SHADOW:
				m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			m.visibility_range_end = SMALL_END if piece.name in small_things else NEAR_END
			m.visibility_range_end_margin = 6.0
	for m in $window_rooms.find_children("*", "MeshInstance3D", true, false):
		_dress(m, true)
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for m in $roof_shadow.find_children("*", "MeshInstance3D", true, false) + $wall_shadow.find_children("*", "MeshInstance3D", true, false):
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
		m.visibility_range_end = NEAR_END
	for m in $far.find_children("*", "MeshInstance3D", true, false):
		_dress(m)
		m.visibility_range_begin = NEAR_END
		m.visibility_range_begin_margin = 6.0

	for at in spill:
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

## 晚上开灯 set_lamps(1.0)，只管这一家，睡了 set_lamps(0.0)。窗后面的房间变暖黄，窗外落一点光。
func set_lamps(on: float) -> void:
	for l in _spill:
		l.light_energy = SPILL_POWER * on
		l.visible = on > 0.01
	for id in _made:
		if id.contains("_room@%.1f" % global_position.y):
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
	var to: float = _base[id] + (deg_to_rad(leaves[id][1]) if open else 0.0)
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
		# 墙脚的暖色从各家自己的地面算起，所以高度不同的房子各用一份
		var id := "%s%s@%.1f" % [old.resource_name, "_room" if room else "", global_position.y]
		if not _made.has(id):
			var mat := ShaderMaterial.new()
			mat.resource_name = id
			match old.resource_name:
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

## 天色变的时候叫一次。exposure、aces：环境现在的 tonemap；day_sky：天光是中午的几倍；sun：太阳（中午 1,1,1，黄昏 1,.72,.45）。院子的材质也在这里一起换。
## 晚上八点到早上五点（月光）：set_light(1.0, false, Vector3(.115,.19,.40), Vector3(.15,.22,.43))，再叫每一家的 set_lamps(1.0)。
static func set_light(exposure: float, aces := true, day_sky := Vector3.ONE, sun := Vector3.ONE) -> void:
	for mat in _made.values():
		mat.set_shader_parameter("exposure", exposure)
		mat.set_shader_parameter("aces", aces)
		mat.set_shader_parameter("day_sky", day_sky)
		mat.set_shader_parameter("sun_k", sun)
