## 整个村的人行道、路缘石、排水石、盲道、落水篦。坐标就是地图坐标，节点放在 (0, 0, 0)，不要转。
## 每 32 米一块，走近才画一块一块磨圆的石头，远处换成同样颜色的平面。碰撞是另外一份一米一格的平顺面。
extends Node3D

const NEAR := 46.0  ## 离这一块的中心多近换成细的；「画质」设置可以改
const FAR := 420.0
const HOUSE := preload("res://maiqiu_houses/house.gd")
const SHADER := preload("res://maiqiu_houses/materials/pavement.gdshader")

func _ready() -> void:
	if not HOUSE._made.has("pavement"):
		var s := ShaderMaterial.new()
		s.resource_name = "pavement"
		s.shader = SHADER
		HOUSE._made["pavement"] = s
	for m: MeshInstance3D in find_children("*", "MeshInstance3D", true, false):
		if m.name.begins_with("碰撞"):
			var body := StaticBody3D.new()
			var col := CollisionShape3D.new()
			col.shape = m.mesh.create_trimesh_shape()
			body.add_child(col)
			m.add_sibling(body)
			body.name = "人行道"
			m.queue_free()
			continue
		m.material_override = HOUSE._made["pavement"]
		if m.name.begins_with("远"):
			m.visibility_range_begin = NEAR
			m.visibility_range_end = FAR
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		else:
			m.visibility_range_end = NEAR
			if not m.name.begins_with("近_路缘"):
				m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

## 下雨 1，天晴 0
func set_wet(w: float) -> void:
	HOUSE._made["pavement"].set_shader_parameter("wet", w)
