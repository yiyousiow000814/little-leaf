## 11090 跟麦丘村整平的地（A12）、人行道（A16）一起放的时候用这一份：只有大门口的石板、人行道到墙脚的补边和草丛。
## 院墙、大门、车位、台阶、护栏都在 A12 里，不要再放 yard_11090.tscn，不然会重复。
## 节点放在世界的 (0, 0, 0)，不转，里面已经是地图坐标。
extends Node3D

const GROUND := 62.53    ## 院子的海拔，石板的暖色从这里算起
const YARD := preload("res://maiqiu_houses/materials/yard.gdshader")
const SWAY := preload("res://maiqiu_houses/materials/sway.gdshader")

func _ready() -> void:
	for m: MeshInstance3D in $pieces.find_children("*", "MeshInstance3D", true, false):
		var body := StaticBody3D.new()
		var col := CollisionShape3D.new()
		col.shape = m.mesh.create_trimesh_shape()
		body.add_child(col)
		for i in m.mesh.get_surface_count():
			m.set_surface_override_material(i, _shaded(m.mesh.surface_get_material(i)))
		m.add_child(body)
	var g := ShaderMaterial.new()
	g.shader = SWAY
	_lit.append(g)
	g.set_shader_parameter("detail_on", 0.0)
	g.set_shader_parameter("base_y", 0.0)
	g.set_shader_parameter("span", 0.15)
	g.set_shader_parameter("bend", 0.022)
	$grass.material_override = g
	$grass.visibility_range_end = 45.0

## 晚上和阴天跟 house.gd 的 set_light 一起叫，数字一样；不叫的话晚上门前的石板和草会像白天一样亮。
func set_light(exposure: float, aces := true, day_sky := Vector3.ONE, sun := Vector3.ONE) -> void:
	for 材质 in _lit:
		材质.set_shader_parameter("exposure", exposure)
		材质.set_shader_parameter("aces", aces)
		材质.set_shader_parameter("day_sky", day_sky)
		材质.set_shader_parameter("sun_k", sun)

var _lit: Array[ShaderMaterial] = []

func _shaded(q: BaseMaterial3D) -> Material:
	var s := ShaderMaterial.new()
	s.shader = YARD
	_lit.append(s)
	var c := q.albedo_color.srgb_to_linear()
	s.set_shader_parameter("tint", Vector3(c.r, c.g, c.b))
	s.set_shader_parameter("ground", GROUND)
	if q.albedo_texture:
		s.set_shader_parameter("albedo_tex", q.albedo_texture)
	if q.normal_enabled and q.normal_texture:
		s.set_shader_parameter("normal_tex", q.normal_texture)
		s.set_shader_parameter("normal_on", q.normal_scale)
	return s
