@tool
extends Node3D
## 高速隧道，每条都用这一个程序。模型、灯、碰撞从场景自己的文件夹里读，
## 节点放在 灯.json 的「原点」，高度 0，不用转。

@export_group("洞里的光")
@export var 灯的颜色 := Color("fff3dc"):
	set(v): 灯的颜色 = v; _light()
@export_range(0.0, 3.0) var 灯的亮度 := 1.30:
	set(v): 灯的亮度 = v; _light()
@export var 灯照不到的地方 := Color(0.100, 0.106, 0.140):
	set(v): 灯照不到的地方 = v; _light()
@export_range(0.0, 4.0) var 真灯的亮度 := 0.8          ## 只照车和人，不照墙
@export_group("外面的时刻")
@export var 天光 := Vector3.ONE:
	set(v): 天光 = v; _light()
@export var 太阳 := Vector3.ONE:
	set(v): 太阳 = v; _light()
@export var 曝光 := 0.725:
	set(v): 曝光 = v; _light()
@export_group("")
@export var 名字 := ""          ## 空着就用 灯.json 里的名字
@export var 名牌的字体: Font
@export var 风机转速 := 0.45          ## 每秒几圈

const G := "res://高速隧道/共用/"
var D := ""
var J := {}
var _fans: Array[Node3D] = []
var _doors := {}
var _look := {}

# 贴图、贴图多重、分格(宽, 高, 错开, 从多高开始)、缝宽一半、缝深、每块深浅、釉面倒影
const 材质表 := {
	"墙板": ["石", .03, Vector4(2.0, .7367, 0., .49), .004, .62, .012, .26],
	"拱顶": ["石", .025, Vector4(4., 1.55, 0., 2.85), .004, .26, .010, 0.],
	"石": ["石", .12], "铺石": ["石", .07], "水沟": ["石", .08, Vector4(1., 9., 0., 0.), .006, .8, .03, 0.], "护墙": ["石", .05, Vector4(4., 9., 0., 0.), .006, .6, .015, 0.],
	"柏油": ["土", .09, Vector4(5., 30., 0., -15.), .009, .62, .018, 0.],
	"标线": ["土", .05], "草地": ["草", .10], "沙地": ["土", .12], "漆": ["石", .03], "铁": ["石", .05],
}
var _m := {}
var _labels: Array[Label3D] = []

var _spots: Array[Light3D] = []
var _halo: ShaderMaterial

func _lamp_on() -> float:          # 黄昏和晚上开，白天和早上关
	return 1. - smoothstep(.74, .92, (天光.x + 天光.y + 天光.z) / 3.)

func _light() -> void:
	for s in _m.values(): _put(s)
	var d := clampf((天光.x + 天光.y + 天光.z) / 3., .30, 1.)
	for l in _spots:
		l.light_energy = 真灯的亮度 * 7. * _lamp_on()
		l.visible = _lamp_on() > .01
	if _halo: _halo.set_shader_parameter("on", _lamp_on())
	for l in _labels: l.modulate = Color(.29 * d, .267 * d, .22 * d)

func _put(s: ShaderMaterial) -> void:
	var c := 灯的颜色.srgb_to_linear()
	for k in _look: s.set_shader_parameter(k, _look[k])
	s.set_shader_parameter("lamp_color", Vector3(c.r, c.g, c.b))
	s.set_shader_parameter("lamp_power", 灯的亮度)
	s.set_shader_parameter("street_on", _lamp_on())
	s.set_shader_parameter("street_color", Vector3(c.r, c.g * .80, c.b * .42) * 灯的亮度 * 1.15)
	if s.resource_name == "路灯罩": s.set_shader_parameter("on", _lamp_on())
	s.set_shader_parameter("lamp_floor", Vector3(灯照不到的地方.r, 灯照不到的地方.g, 灯照不到的地方.b))
	s.set_shader_parameter("day_sky", 天光)
	s.set_shader_parameter("sun_k", 太阳)
	s.set_shader_parameter("exposure", 曝光)

## 统一画面：跟车站的 set_look 一样，照 look/画面参数.json 填。没叫过就是游戏现在的光。
func set_look(which := "白天", file := "res://look/画面参数.json") -> void:
	var t: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(file))[which]
	_look = {}
	for k in t:
		if k.begins_with("q_") or k in ["lit_k", "shade_sky", "shade_low"]:
			var v = t[k]
			_look[k] = v if not v is Array else Vector2(v[0], v[1]) if v.size() == 2 else Vector3(v[0], v[1], v[2])
	var a = t.get("day_sky", [1., 1., 1.])
	var b = t.get("sun_k", [1., 1., 1.])
	天光 = Vector3(a[0], a[1], a[2])
	太阳 = Vector3(b[0], b[1], b[2])

func 材质(n: String) -> Material:
	if _m.has(n): return _m[n]
	var s := ShaderMaterial.new()
	s.resource_name = n
	if n in ["灯罩", "反光", "路灯罩"]:
		s.shader = load(G + "发光.gdshader")
		s.set_shader_parameter("own", 1. if n == "反光" else 0.)
	elif n == "玻璃": s.shader = load(G + "玻璃.gdshader")
	elif n == "叶": s.shader = load(G + "叶子.gdshader")
	elif n == "小草": s.shader = load(G + "小草.gdshader")
	else:
		s.shader = load(G + "高速隧道.gdshader")
		if n in ["牌", "路牌"]:          # 路牌：整条高速共用的一张图
			s.set_shader_parameter("sign_tex", load(D + "牌子.png" if n == "牌" else G + "路牌.png"))
			s.set_shader_parameter("is_sign", 1.)
		else:
			var q: Array = 材质表.get(n, ["石", .05])
			s.set_shader_parameter("brush", load(G + "贴图/" + q[0] + ".png"))
			s.set_shader_parameter("brush_amount", q[1])
			if n == "草地": s.set_shader_parameter("brush_size", 1.)
			if q.size() > 2:
				s.set_shader_parameter("grid", q[2])
				s.set_shader_parameter("grid_line", q[3])
				s.set_shader_parameter("grid_dark", q[4])
				s.set_shader_parameter("grid_tone", q[5])
				s.set_shader_parameter("sheen", q[6])
	_m[n] = s
	_put(s)
	return s

func _ready() -> void:
	D = scene_file_path.get_base_dir() + "/"
	J = JSON.parse_string(FileAccess.get_file_as_string(D + "灯.json"))
	for f in ["洞身", "灯和牌子", "栏杆", "洞口", "盖土", "挡光壳"]:
		var g: Node3D = load(D + "模型/" + f + ".glb").instantiate()
		g.name = f
		add_child(g)
		for n: MeshInstance3D in g.find_children("*", "MeshInstance3D", true, false):
			if f == "挡光壳":
				n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
				continue
			n.layers = 1 << 9          # 第 10 层：真灯跳过这一层，只照车和人
			if f in ["洞身", "灯和牌子", "栏杆"]: n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF          # 洞里的明暗已经算在模型里
			if f == "灯和牌子" and not String(n.name).begins_with("灯"): n.visibility_range_end = 220.
			for i in n.mesh.get_surface_count():
				n.set_surface_override_material(i, 材质(n.mesh.surface_get_material(i).resource_name))
	_grass(D + "草.bin")
	_plants(D + "植物.bin")
	if J.has("路灯"): _street(J["路灯"])
	_lamps()
	_collide()
	_gear()

func _lamps() -> void:
	for q in J["灯"]:
		var l := OmniLight3D.new()
		l.position = Vector3(q["位置"][0], q["位置"][1], q["位置"][2])
		l.light_color = 灯的颜色
		l.light_energy = 真灯的亮度
		l.omni_range = 10.0
		l.shadow_enabled = false
		l.light_cull_mask = 0xFFFFF & ~(1 << 9)
		l.distance_fade_enabled = true
		l.distance_fade_begin = 32.
		l.distance_fade_length = 14.
		add_child(l)

func _gear() -> void:
	set_process(not J["风机"].is_empty() and not Engine.is_editor_hint())
	if not J["风机"].is_empty():
		var g: Node = load(D + "模型/风机叶.glb").instantiate()
		var m: Mesh = g.find_children("*", "MeshInstance3D", true, false)[0].mesh
		g.free()
		for q in J["风机"]:
			for e in [-1., 1.]:
				var n := MeshInstance3D.new()
				n.mesh = m
				n.set_surface_override_material(0, 材质("漆"))
				n.layers = 1 << 9
				n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				n.visibility_range_end = 90.
				var t := Vector3(q["沿线"][0], q["沿线"][1], q["沿线"][2])
				var o := Vector3(q["位置"][0], q["位置"][1], q["位置"][2])
				add_child(n)
				n.look_at_from_position(o + t * e * q["叶离中心"], o + t * 50.)
				_fans.append(n)
	for q in J["名牌"]:
		var l := Label3D.new()
		l.text = 名字 if 名字 != "" else str(J["名字"])
		if 名牌的字体: l.font = 名牌的字体
		l.font_size = 160
		l.pixel_size = .0046
		l.outline_size = 0
		l.double_sided = false
		l.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
		l.visibility_range_end = 200.
		var o := Vector3(q["位置"][0], q["位置"][1], q["位置"][2])
		add_child(l)
		l.look_at_from_position(o, o - Vector3(q["朝"][0], 0., q["朝"][1]))
		_labels.append(l)
	# 逃生门：每扇自己一块碰撞，开了就让人过
	for q in J["逃生门"]:
		var n: Node3D = find_child(q["门扇"], true, false)
		var b := StaticBody3D.new()
		var c := CollisionShape3D.new()
		var s := BoxShape3D.new()
		s.size = Vector3(q["宽"], q["高"], .06)
		c.shape = s
		b.add_child(c)
		n.add_child(b)
		var u := Vector3(q["朝"][0], q["朝"][1], q["朝"][2])
		b.transform = Transform3D(Basis(u, Vector3.UP, u.cross(Vector3.UP)), u * q["宽"] * .5 + Vector3(0., q["高"] * .5, 0.))
		_doors[q["门扇"]] = {"n": n, "开": float(q["开"]), "s": c, "臂": find_child(q.get("门臂", "-"), true, false)}
	_light()

## 开或关逃生门。离东口：灯.json 里「逃生门」的数；两个洞的门一起动。多少：0 关，1 全开
func 逃生门(离东口: float, 多少: float) -> void:
	for q in J["逃生门"]:
		if absf(q["离东口"] - 离东口) < .1:
			var r: Dictionary = _doors[q["门扇"]]
			r.n.rotation.y = r["开"] * 多少 * PI * .5
			if r["臂"]:          # 闭门器的臂：一头跟着门，一头在门框的滑轨里
				var c := Vector3(q["朝"][0], 0., q["朝"][2]).normalized()
				var i: Vector3 = Vector3(q["往里"][0], 0., q["往里"][2]).normalized()
				var t := 多少 * PI * .5
				var at: Vector3 = c * (q["臂座"] * cos(t) - .010 * sin(t)) + i * (q["臂座"] * sin(t) + .010 * cos(t))
				var d: float = .010 - at.dot(i)
				var l: float = q["臂长"]
				r["臂"].position = r.n.position + at
				r["臂"].rotation.y = c.signed_angle_to(c * sqrt(maxf(l * l - d * d, 0.)) + i * d, Vector3.UP)

func _process(dt: float) -> void:
	for n in _fans: n.rotate_object_local(Vector3.BACK, dt * 风机转速 * TAU)

func _collide() -> void:
	var v := FileAccess.get_file_as_bytes(D + "碰撞.bin").to_float32_array()
	var p := PackedVector3Array()
	p.resize(v.size() / 3)
	for i in p.size(): p[i] = Vector3(v[i * 3], v[i * 3 + 1], v[i * 3 + 2])
	var s := ConcavePolygonShape3D.new()
	s.backface_collision = true
	s.set_faces(p)
	var b := StaticBody3D.new()
	b.name = "碰撞"
	var c := CollisionShape3D.new()
	c.shape = s
	b.add_child(c)
	add_child(b)
func _tuft() -> Mesh:          # 一丛草：九片弯的叶子
	var s := SurfaceTool.new()
	s.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in 9:
		var a := i * 2.4
		var o := Vector3(cos(a * 1.7), 0, sin(a * 1.7)) * .09
		var d := Vector3(cos(a), 0, sin(a))
		var w := Vector3(-d.z, 0, d.x) * .012
		var h := .15 + .05 * (i % 3)
		var m := o + d * .03 + Vector3(0, h * .55, 0)
		var t := o + d * .085 + Vector3(0, h, 0)
		for q in [[o - w, 0.], [o + w, 0.], [m + w * .8, .55], [o - w, 0.], [m + w * .8, .55], [m - w * .8, .55], [m - w * .8, .55], [m + w * .8, .55], [t, 1.]]:
			s.set_uv(Vector2(0, q[1])); s.set_normal(Vector3.UP); s.add_vertex(q[0])
	return s.commit()

func _grass(file: String) -> void:
	var d := FileAccess.get_file_as_bytes(file).to_float32_array()
	var g := {}
	for i in range(0, d.size(), 9):
		var k := Vector2i(floori(d[i] / 16.), floori(d[i + 2] / 16.))
		if not g.has(k): g[k] = PackedInt32Array()
		g[k].append(i)
	var t := _tuft()
	for k in g:
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_colors = true
		mm.use_custom_data = true
		mm.mesh = t
		mm.instance_count = g[k].size()
		var o := Vector3((k.x + .5) * 16., 0, (k.y + .5) * 16.)
		var n := 0
		for i in g[k]:
			mm.set_instance_transform(n, Transform3D(Basis(Vector3.UP, d[i + 3]).scaled(Vector3.ONE * d[i + 4]), Vector3(d[i], d[i + 1], d[i + 2]) - o))
			mm.set_instance_color(n, Color(d[i + 5], d[i + 6], d[i + 7]))
			mm.set_instance_custom_data(n, Color(d[i + 8], 0, 0, 0))
			n += 1
		var h := MultiMeshInstance3D.new()
		h.multimesh = mm
		h.material_override = 材质("小草")
		h.position = o
		h.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		h.layers = 1 << 9
		h.visibility_range_end = 85.
		add_child(h)

## 山坡上的灌木、野花、石头：植物.bin 每行 第几种、x、y、z、转、大小
func _plants(file: String) -> void:
	var r: Node = load(D + "模型/植物.glb").instantiate()
	var M := []
	for n: MeshInstance3D in r.find_children("*", "MeshInstance3D", true, false):
		for i in n.mesh.get_surface_count(): n.mesh.surface_set_material(i, 材质(n.mesh.surface_get_material(i).resource_name))
		M.append([n.mesh, String(n.name)])
	r.free()
	var d := FileAccess.get_file_as_bytes(file).to_float32_array()
	var g := {}
	for i in range(0, d.size(), 7):
		var k := Vector3i(int(d[i]), floori(d[i + 1] / 32.), floori(d[i + 3] / 32.))
		if not g.has(k): g[k] = PackedInt32Array()
		g[k].append(i)
	for k in g:
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_colors = true          # 不开的话，有些画法会当成黑色
		mm.use_custom_data = true
		mm.mesh = M[k.x][0]
		mm.instance_count = g[k].size()
		var o := Vector3((k.y + .5) * 32., 0, (k.z + .5) * 32.)
		for n in g[k].size():
			var i: int = g[k][n]
			mm.set_instance_transform(n, Transform3D(Basis(Vector3.UP, d[i + 4]).scaled(Vector3.ONE * d[i + 5]), Vector3(d[i + 1], d[i + 2], d[i + 3]) - o))
			mm.set_instance_color(n, Color.WHITE)
			mm.set_instance_custom_data(n, Color(d[i + 6], 0, 0, 0))
		var h := MultiMeshInstance3D.new()
		h.multimesh = mm
		h.position = o
		h.layers = 1 << 9
		var fl: bool = M[k.x][1].begins_with("花")
		if fl: h.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		h.visibility_range_end = 90. if fl else 260.
		add_child(h)

## 高速路灯：灯.json 的「路灯」。地上的光算在模型里（只有洞口外 34 米），车和人靠真的灯
func _street(list: Array) -> void:
	var r: Node = load(D + "模型/高速路灯.glb").instantiate()
	var m: Mesh = r.find_children("*", "MeshInstance3D", true, false)[0].mesh
	r.free()
	for i in m.get_surface_count(): m.surface_set_material(i, 材质(m.surface_get_material(i).resource_name))
	_halo = ShaderMaterial.new()
	_halo.shader = load(G + "光晕.gdshader")
	var qm := QuadMesh.new()
	qm.size = Vector2(3.4, 3.4)
	qm.material = _halo
	var body := StaticBody3D.new()
	body.name = "路灯杆碰撞"
	add_child(body)
	for q in list:
		var x := Vector3(q["朝路"][0], 0., q["朝路"][1]).normalized()
		var n := MeshInstance3D.new()
		n.mesh = m
		n.layers = 1 << 9
		n.visibility_range_end = 400.
		add_child(n)
		n.transform = Transform3D(Basis(x, Vector3.UP, x.cross(Vector3.UP)), Vector3(q["位置"][0], q["位置"][1], q["位置"][2]))
		var c := CollisionShape3D.new()
		var s := CylinderShape3D.new()
		s.radius = .17
		s.height = 4.
		c.shape = s
		c.position = n.position + Vector3.UP * 2.
		body.add_child(c)
		var h := MeshInstance3D.new()
		h.mesh = qm
		h.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(h)
		h.position = n.position + x * 2.75 + Vector3.UP * 10.86
		var l := SpotLight3D.new()
		l.light_color = Color(灯的颜色.r, 灯的颜色.g * .97, 灯的颜色.b * .88)
		l.spot_range = 19.
		l.spot_angle = 68.
		l.spot_attenuation = .8
		l.shadow_enabled = false
		l.light_cull_mask = 0xFFFFF & ~(1 << 9)
		l.distance_fade_enabled = true
		l.distance_fade_begin = 45.
		l.distance_fade_length = 15.
		add_child(l)
		l.look_at_from_position(h.position, h.position - Vector3.UP * 5. + x * .01, x)
		_spots.append(l)
	_light()
