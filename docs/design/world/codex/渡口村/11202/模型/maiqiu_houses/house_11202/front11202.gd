## 11202 门前：地面、矮墙、门柱、栏杆的碰撞，和推拉大门。
## 坐标跟房子一样：原点在正面墙外皮正中、一楼地板；X 往右，Y 往上，Z 往街。
## 开关大门：$yard.set_car_gate(true)。开关小院门：$yard.set_small_gate(true)，铰链在右边，往院子里开 90 度。
## 屋门在房子上：set_open("M1", true)。
extends Node3D
const SLIDE := 3.42          # 大门往右推多少米，停在矮墙后面
## 每块：左、右、下、上、靠屋、靠街
const BLOCKS := [
	[-11.6, 8.1, -1.4, -0.93, 2.6, 4.9],      # 人行道靠墙一半和门里的平地
	[-11.6, -9.9, -1.4, -0.93, 4.9, 6.03], [-5.3, 8.1, -1.4, -0.93, 4.9, 6.03],
	[-9.16, 7.66, -1.5, -1.02, 0.0, 1.9], [-9.16, -5.8, -1.5, -1.02, -2.72, 0.0],
	[-10.9, -5.7, -1.4, -0.16, -16.0, -2.9], [5.62, 7.66, -1.4, -0.16, -14.0, -0.06], [-5.7, 5.7, -1.4, -0.16, -16.0, -10.96],
	[-5.64, -0.9, -1.1, 0.20, 3.17, 3.51], [0.78, 7.66, -1.1, 0.20, 3.17, 3.51], [-11.6, -9.57, -1.1, 0.25, 3.17, 3.51],
	[-1.06, -0.66, -1.1, 0.42, 3.14, 3.54], [0.54, 0.94, -1.1, 0.42, 3.14, 3.54],
	[-9.57, -9.11, -1.1, 0.65, 3.09, 3.55], [-6.07, -5.61, -1.1, 0.65, 3.09, 3.55],
	[7.65, 8.01, -1.3, 1.10, -13.2, 3.51], [-9.39, -9.05, -1.2, -0.45, -3.4, 0.16], [-11.1, -10.7, -1.2, 1.10, -3.57, 3.17],
	[-10.9, -8.05, -1.2, 1.10, -3.57, -3.23], [-9.05, -5.62, -1.2, -0.05, -2.89, -2.55], [5.64, 7.66, -1.2, -0.02, -0.02, 0.32],
	[-8.86, -5.7, -0.05, 0.95, -2.74, -2.70], [5.73, 7.57, -0.02, 0.95, 0.13, 0.17],
	[-0.78, 0.69, 0.0, 0.92, 1.16, 1.20], [0.65, 0.69, 0.0, 0.92, 0.0, 1.20],
]
var _gate: Node3D
var _shut_x := 0.0
var car_gate_open := false
var small_gate_open := false
var _small: Node3D

func _ready() -> void:
	var body := StaticBody3D.new()
	add_child(body)
	for b in BLOCKS:
		_box(body, Vector3(b[1] - b[0], b[3] - b[2], b[5] - b[4]), Vector3(b[0] + b[1], b[2] + b[3], b[4] + b[5]) * 0.5)
	_wedge(body, -9.16, 7.66, 1.9, -1.02, 2.6, -0.93)       # 走道往排水沟斜下去
	_wedge(body, -9.9, -5.3, 4.9, -0.93, 6.03, -1.015)     # 车进出的地方放低
	_gate = get_parent().get_node("Outside/car_gate")
	_shut_x = _gate.position.x
	var leaf := AnimatableBody3D.new()
	leaf.sync_to_physics = false
	_box(leaf, Vector3(3.34, 1.22, 0.08), Vector3(1.67, 0.61, 0))
	_gate.add_child(leaf)
	_small = get_parent().get_node("Outside/small_gate")
	var wing := AnimatableBody3D.new()
	wing.sync_to_physics = false
	_box(wing, Vector3(1.14, 1.02, 0.06), Vector3(-0.57, 0.51, 0))
	_small.add_child(wing)

func set_car_gate(open: bool, seconds := 2.2) -> void:
	car_gate_open = open
	create_tween().set_trans(Tween.TRANS_SINE).tween_property(_gate, "position:x", _shut_x + (SLIDE if open else 0.0), seconds)

func set_small_gate(open: bool, seconds := 0.7) -> void:
	small_gate_open = open
	create_tween().set_trans(Tween.TRANS_SINE).tween_property(_small, "rotation:y", deg_to_rad(-90.0) if open else 0.0, seconds)

func _box(body: Node3D, size: Vector3, at: Vector3) -> void:
	var c := CollisionShape3D.new()
	var s := BoxShape3D.new()
	s.size = size
	c.shape = s
	c.position = at
	body.add_child(c)

func _wedge(body: Node3D, x0: float, x1: float, z0: float, y0: float, z1: float, y1: float) -> void:
	var c := CollisionShape3D.new()
	var s := ConvexPolygonShape3D.new()
	var p := PackedVector3Array()
	for x in [x0, x1]:
		p.append_array([Vector3(x, y0, z0), Vector3(x, y1, z1), Vector3(x, -1.5, z0), Vector3(x, -1.5, z1)])
	s.points = p
	c.shape = s
	body.add_child(c)
