## 一家院子的成品：院墙、大门、车位、门前石板、台阶、草。坐标就是地图坐标，节点放在 (0, 0, 0)，不要转。
extends Node3D

## 大门: [节点名, 全开角度（度，绕 Y，往院里开）, 门扇宽]
@export var gates := {}
@export var ground := 62.53  ## 院子的海拔，墙脚的暖色从这里算起
const NEAR := 90.0           ## 比这个近才画一块一块的竖石，远一点用一整条
const GRASS_END := 45.0
const FLOOR := ["外面_草", "院子_草", "车位_石板", "小路_石板", "门口_石板", "台阶_石", "人行道补边"]  ## 走得上去的地
const HOUSE := preload("res://maiqiu_houses/house.gd")
const YARD := preload("res://maiqiu_houses/materials/yard.gdshader")
const SWAY := preload("res://maiqiu_houses/materials/sway.gdshader")

var _base := {}
var _open := {}

func _ready() -> void:
	var floor_body := StaticBody3D.new()
	add_child(floor_body)
	for m in $pieces.find_children("*", "MeshInstance3D", true, false):
		_floor(m, floor_body)
		for i in m.mesh.get_surface_count():
			m.set_surface_override_material(i, _shaded(m.mesh.surface_get_material(i)))
		if "远看" in m.name:
			m.visibility_range_begin = NEAR
	for n in $repeat.get_children():
		n.material_override = _shaded(n.multimesh.mesh.surface_get_material(0))
		n.visibility_range_end = 160.0 if "post" in n.name else NEAR
	var id := "yard_grass"
	if not HOUSE._made.has(id):
		var g := ShaderMaterial.new()
		g.shader = SWAY
		g.set_shader_parameter("detail_on", 0.0)
		g.set_shader_parameter("base_y", 0.0)
		g.set_shader_parameter("span", 0.15)
		g.set_shader_parameter("bend", 0.022)
		HOUSE._made[id] = g
	$grass.material_override = HOUSE._made[id]
	$grass.visibility_range_end = GRASS_END
	for g in gates:
		var n: Node3D = $pieces.find_child(gates[g][0], true, false)
		var old: Node = $pieces.find_child(gates[g][0] + "_碰撞", true, false)
		if old:
			old.queue_free()
		_base[g] = n.rotation.y
		_open[g] = false
		var body := AnimatableBody3D.new()
		body.sync_to_physics = false
		var col := CollisionShape3D.new()
		var box := BoxShape3D.new()
		box.size = Vector3(gates[g][2], 1.0, 0.07)
		col.shape = box
		col.position = Vector3(gates[g][2] * 0.5, 0.57, 0.0)
		body.add_child(col)
		n.add_child(body)

## 院子、车位、石板和台阶的碰撞，从看得到的地面直接做。
func _floor(m: MeshInstance3D, body: StaticBody3D) -> void:
	var faces := PackedVector3Array()
	for i in m.mesh.get_surface_count():
		var q := m.mesh.surface_get_material(i)
		if q == null or not q.resource_name in FLOOR:
			continue
		var a := m.mesh.surface_get_arrays(i)
		for k in a[Mesh.ARRAY_INDEX]:
			faces.append(a[Mesh.ARRAY_VERTEX][k])
	if faces.is_empty():
		return
	var col := CollisionShape3D.new()
	var shape := ConcavePolygonShape3D.new()
	shape.set_faces(faces)
	col.shape = shape
	body.add_child(col)
	col.global_transform = m.global_transform

func is_open(id: String) -> bool:
	return _open.get(id, false)

func set_open(id: String, open: bool, seconds := 1.2) -> void:
	if not _open.has(id) or _open[id] == open:
		return
	_open[id] = open
	var n: Node3D = $pieces.find_child(gates[id][0], true, false)
	create_tween().set_trans(Tween.TRANS_SINE).tween_property(n, "rotation:y", _base[id] + (deg_to_rad(gates[id][1]) if open else 0.0), seconds)

func toggle(id: String) -> void:
	set_open(id, not is_open(id))

func _shaded(q: Material) -> Material:
	if not q is BaseMaterial3D:
		return q
	var id := "yard_%s@%.1f" % [q.resource_name, ground]
	if not HOUSE._made.has(id):
		var s := ShaderMaterial.new()
		s.resource_name = id
		s.shader = YARD
		var c: Color = q.albedo_color.srgb_to_linear()
		s.set_shader_parameter("tint", Vector3(c.r, c.g, c.b))
		s.set_shader_parameter("ground", ground)
		if q.albedo_texture:
			s.set_shader_parameter("albedo_tex", q.albedo_texture)
		if q.normal_enabled and q.normal_texture:
			s.set_shader_parameter("normal_tex", q.normal_texture)
			s.set_shader_parameter("normal_on", q.normal_scale)
		HOUSE._made[id] = s
	return HOUSE._made[id]
