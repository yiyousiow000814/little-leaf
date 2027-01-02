extends Node3D
## 整间茶亭：外面 + 里面。拖进去就能用，原点在正面墙外皮正中、一楼地板，X 往右，-Z 往屋里。
## 门："大门"、"厕所"、"孩子洗澡间" 是转的，"厨房"、"自家人" 是滑的：set_open("厨房", true)。
@onready var outside: Node3D = $House2012
@onready var inside: Node3D = $Inside
func _ready() -> void: outside.set_interior(true)
## 离得远，里面收起来的时候，窗后面换成外面那套的假房间
var _t := 0.0
func _process(dt: float) -> void:
	_t -= dt
	if _t > 0.0 or not inside.hide_rooms: return
	_t = 0.15; var c := get_viewport().get_camera_3d()
	if c: outside.set_interior(not inside.shown(inside.global_transform.affine_inverse() * c.global_position).is_empty())
func set_open(d: String, on: bool, seconds := 0.8) -> void:
	if d == "大门": outside.set_open("M1", on, maxf(seconds, 0.01)); inside.set_outer(on)
	else: inside.set_open(d, on, seconds)
func is_open(d: String) -> bool: return outside.is_open("M1") if d == "大门" else inside.is_open(d)
## 屋里换时刻："早上"、"白天"、"傍晚"、"晚上"。平常不用叫，set_light 会照天色自己换
var _when := "白天"
func set_time(t: String) -> void:
	if t != _when: _when = t; inside.set_time(t)
## 参数跟麦丘村 house.gd 的 set_light 一样，天色变的时候叫
func set_light(exposure: float, aces := true, day_sky := Vector3.ONE, sun := Vector3.ONE) -> void:
	outside.set_light(exposure, aces, day_sky, sun); inside.set_light(exposure, aces)
	set_time("晚上" if day_sky.y < .35 else "傍晚" if sun.y < .85 else "白天")
## 晚上开灯 1.0，睡了 0.0
func set_lamps(on: float) -> void: outside.set_lamps(on)
