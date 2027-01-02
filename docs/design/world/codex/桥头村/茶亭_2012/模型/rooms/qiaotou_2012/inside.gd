@tool
extends Node3D
## 桥头村茶亭 2012 的里面。一楼：T8A 茶室、T8B 厨房、T8C 厕所、T8S 楼梯间；二楼（地板高 3.2）：T9L 客厅厨房过道、
## T9P 爸妈的房间、T9Q 爸妈的洗澡间、T9W 衣帽间、T9C 孩子的洗澡间、T9K 孩子的房间。
## 一楼屋里三扇门：set_open("厨房", true) 和 set_open("自家人", true) 是滑的，set_open("厕所", true) 是转的；二楼 set_open("孩子洗澡间", true) 也是转的。
## 二楼其他房门平常开着、靠着墙。大门在外面那套里，开关的时候这里也叫一次 set_outer(true)；teahouse.gd 会一起叫。
@export var hide_rooms := true
const SLIDE := {"厨房": ["T8B", 0.925], "自家人": ["T8S", 0.885]}     # 在哪间, 往右滑多少米
const UP := 3.2
const FAR := 24.0
## 每间的范围（u 从、v 从、u 到、v 到），跟平面图一样
const REG := {"T8A": [[-5, .4, 5, 5.45], [-5, 5.4, 2.68, 6.12]], "T8B": [[-5, 6.12, 1.16, 9.2]], "T8C": [[1.16, 6.12, 2.68, 9.2]], "T8S": [[2.68, 5.45, 5, 9.2]],
	"T9L": [[-5, .4, 2.68, 5.05], [-.96, 5, 2.68, 6.12], [2.68, 3.96, 5, 9.2], [.04, 6.06, 1.04, 7.06]], "T9P": [[-5, 6.12, .04, 7.06], [-5, 7.0, -.81, 9.2]], "T9Q": [[-.81, 7.06, 1.04, 9.2]], "T9C": [[1.04, 6.12, 2.68, 9.2]], "T9W": [[-5, 5.05, -.96, 6.12]], "T9K": [[2.68, .4, 5, 3.96]]}
## 站在这一间，还看得到哪几间（二楼的门都开着）
const SEE := {"T9L": ["T8S", "T9P", "T9K"], "T9P": ["T9L", "T9Q", "T9W"], "T9Q": ["T9P"], "T9C": ["T9L"], "T9W": ["T9P"], "T9K": ["T9L"], "T8S": ["T9L"]}
const TURN := {"厕所": [["T8A", "T8C"], 86.0], "孩子洗澡间": [["T9C", "T9L"], -86.0]}     # 在哪间, 转多少度
var open := {"厨房": false, "自家人": false, "厕所": false, "孩子洗澡间": false}
var outer := false
var _shut := {}
var _t := 0.0
func _room(r: String) -> Node3D:
	for c in get_children(): if String(c.name).begins_with(r + "_"): return c
	return null
func _leaf(d: String) -> Node3D:
	for r in ([SLIDE[d][0]] if SLIDE.has(d) else TURN[d][0]):
		var n := _room(r)
		if n == null: continue
		for c in n.get_node("会动的").get_children():
			if String(c.name).contains("动_滑门" if SLIDE.has(d) else "动_室内门"): return c
	return null
func _ready() -> void:
	for d in open:
		var n := _leaf(d)
		if n: _shut[d] = n.position.x if SLIDE.has(d) else n.rotation.y
func set_open(d: String, on: bool, seconds := 0.9) -> void:
	open[d] = on; _t = 0.0; var n := _leaf(d)
	if n == null: return
	var sl := SLIDE.has(d); var to: float = _shut[d] + ((SLIDE[d][1] if sl else deg_to_rad(TURN[d][1])) if on else 0.0)
	if seconds <= 0.0 or not is_inside_tree():
		if sl: n.position.x = to
		else: n.rotation.y = to
		return
	create_tween().set_trans(Tween.TRANS_SINE).tween_property(n, "position:x" if sl else "rotation:y", to, seconds)
func is_open(d: String) -> bool: return open[d]
func set_outer(on: bool) -> void: outer = on; _t = 0.0
## 环境的曝光或算法变了叫一次；换时刻："早上"、"白天"、"傍晚"、"晚上"
func set_light(exposure: float, aces := true) -> void:
	for n in get_children(): if n.has_method("set_tonemap"): n.set_tonemap(exposure, aces)
func set_time(t: String) -> void:
	for n in get_children(): if n.has_method("set_time"): n.set_time(t)
## p：镜头在房子坐标里的位置（x 往右、y 高、z 往街）
func shown(p: Vector3) -> Array:
	var v := -p.z; var s := {}
	var off := Vector2(maxf(absf(p.x) - 5.4, 0.0), maxf(maxf(-v, v - 9.6), 0.0)).length()
	if off > FAR: return []
	if off > 0.0 or p.y > 5.9:            # 在外面：从窗看得到的
		if v < .4: for r in ["T8A", "T9L", "T9K"]: s[r] = true
		if v > 9.2: for r in ["T8B", "T8C", "T9P", "T9Q", "T9C", "T9L"]: s[r] = true
		if p.x < -5.0: for r in ["T8A", "T8B", "T9L", "T9P"]: s[r] = true
		if p.x > 5.0: s["T8A"] = true
	else:
		var f := "T9" if p.y > UP - .15 else "T8"
		for r in REG:
			if String(r).begins_with(f): for b in REG[r]: if p.x > b[0] and p.x < b[2] and v > b[1] and v < b[3]: s[r] = true
		if s.is_empty(): s["T8A" if f == "T8" else "T9L"] = true          # 站在墙里面、窗洞里
		for r in s.keys(): for q in SEE.get(r, []): s[q] = true
	for d in [["厨房", "T8A", "T8B"], ["厕所", "T8A", "T8C"], ["自家人", "T8A", "T8S"], ["孩子洗澡间", "T9L", "T9C"]]:
		if open[d[0]] and (s.has(d[1]) or s.has(d[2])): s[d[1]] = true; s[d[2]] = true
	if s.has("T8S") and not s.has("T9L"): s["T9L"] = true
	return s.keys()
func _process(dt: float) -> void:
	_t -= dt
	if _t > 0.0 or not hide_rooms or Engine.is_editor_hint(): return
	_t = 0.15; var c := get_viewport().get_camera_3d()
	if c == null: return
	var s := shown(global_transform.affine_inverse() * c.global_position)
	for r in REG:
		var n := _room(r)
		if n: n.show_inside(r in s)
