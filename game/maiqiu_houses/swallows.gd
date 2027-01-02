## 养着燕子的人家：三只燕子在屋前来回飞，屋脊上的风向标跟着风转。
## 夜里燕子回窝：set_night(true)。下雨也可以叫它。
extends Node3D

## 飞的范围，在屋前：中心和半径（X 右、Y 上、Z 往街）
@export var centre := Vector3(0.0, 3.6, 5.6)
@export var radius := Vector3(5.5, 1.3, 3.8)
@export var speed := 1.0

var _t := 0.0
var _birds: Array[Node3D] = []

func _ready() -> void:
	for n in get_children():
		if n.name.begins_with("bird_"):
			_birds.append(n)

func set_night(on: bool) -> void:
	for b in _birds:
		b.visible = not on

## 横的八字，每只错开一段，高低也不一样
func _path(i: int, t: float) -> Vector3:
	var a := t * (0.62 + 0.07 * i) + i * 2.1
	return centre + Vector3(radius.x * sin(a), radius.y * sin(a * 1.7 + i) + 0.35 * i, radius.z * sin(a * 2.0) * 0.8 + 0.5 * i)

func _process(delta: float) -> void:
	_t += delta * speed
	for i in _birds.size():
		var b := _birds[i]
		if not b.visible:
			continue
		var p := _path(i, _t)
		var v := _path(i, _t + 0.05) - p
		var turn := (_path(i, _t + 0.10) - _path(i, _t + 0.05)) - v
		b.position = p
		# 模型的头朝 +Z
		var z := v.normalized()
		var x := Vector3.UP.cross(z).normalized()
		b.basis = Basis(x, z.cross(x), z).rotated(z, clampf(-turn.dot(x) * 40.0, -0.9, 0.9)).scaled_local(Vector3.ONE * 1.15)
		# 拍几下，滑一段
		var beat := smoothstep(-0.25, 0.35, sin(_t * 1.9 + i * 1.7) + maxf(0.0, v.y) * 6.0)
		var w := sin(_t * 34.0 + i) * 0.75 * beat + 0.12
		b.get_node("wing_r").rotation.z = w
		b.get_node("wing_l").rotation.z = -w
	$vane.rotation.y = -0.5 + 0.45 * sin(_t * 0.23) + 0.16 * sin(_t * 0.9 + 1.0) + 0.05 * sin(_t * 2.3)
