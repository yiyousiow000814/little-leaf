## 院子里会自己动的小东西。按名字开头分：
## peck_ 鸡低头啄食；nod_ 狗歪头；wag_ 狗摇尾巴；hang_ 挂着的毛线随风摆；wave_ 信号旗；signal_arm 臂板信号机
## 夜里 set_night(true)：鸡和旗停下来，其他照旧。
extends Node3D

@export var wind := 1.0

var _t := 0.0
var _base := {}
var _night := false

func _ready() -> void:
	for n in get_children():
		_base[n] = n.basis

func set_night(on: bool) -> void:
	_night = on

func _process(delta: float) -> void:
	_t += delta
	var i := 0
	for n: Node3D in _base:
		i += 1
		var turn := Vector3.ZERO
		var name_: String = n.name
		if name_.begins_with("peck_"):
			if not _night:
				# 先抬头左右看，再低头连啄三下
				var c := fposmod(_t * 0.27 + i * 0.37, 1.0)
				var down := smoothstep(0.50, 0.56, c) * (1.0 - smoothstep(0.90, 0.97, c))
				turn.x = down * (1.25 + 0.22 * sin(_t * 13.0))
				turn.y = (1.0 - down) * 0.5 * signf(sin(_t * 1.1 + i * 2.0)) * smoothstep(0.2, 0.6, absf(sin(_t * 1.1 + i * 2.0)))
		elif name_.begins_with("nod_"):
			var tilt := smoothstep(0.55, 0.75, sin(_t * 0.42)) * 0.26
			turn = Vector3(0.03 * sin(_t * 2.1), 0.14 * sin(_t * 0.33), tilt)
		elif name_.begins_with("wag_"):
			turn.y = 0.34 * sin(_t * 9.0) * smoothstep(-0.2, 0.4, sin(_t * 0.7))
		elif name_.begins_with("hang_"):
			turn.x = wind * (0.035 * sin(_t * 1.25 + i * 0.55) + 0.015 * sin(_t * 2.9 + i))
			turn.z = wind * 0.012 * sin(_t * 1.7 + i * 1.3)
		elif name_.begins_with("wave_"):
			if not _night:
				turn.y = -0.42 + wind * (0.24 * sin(_t * 1.9) + 0.08 * sin(_t * 4.3))  # 只往街那边飘，不穿进墙里
		elif name_ == "signal_arm":
			# 一分钟一回：抬起来十四秒，再放平
			var c := fposmod(_t, 60.0)
			turn.z = 0.72 * smoothstep(6.0, 7.2, c) * (1.0 - smoothstep(21.0, 21.8, c))
		n.basis = _base[n] * Basis.from_euler(turn)
