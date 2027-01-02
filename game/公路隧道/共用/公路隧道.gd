@tool
extends Node3D
## 公路隧道，每条都用这一个程序。模型、灯、碰撞从场景自己的文件夹里读，
## 节点位置就是 灯.json 里的“原点”，高度 0，不用转。

@export_group("洞里的光：全游戏的灯光定下来以后，只改这里")
@export var 灯的颜色 := Color("fff0d4"):
	set(v): 灯的颜色 = v; _light()
@export_range(0.0, 3.0) var 灯的亮度 := 1.25:          ## 画在墙上、顶上、路上的灯光
	set(v): 灯的亮度 = v; _light()
@export var 灯照不到的地方 := Color(0.095, 0.102, 0.145):   ## 线性
	set(v): 灯照不到的地方 = v; _light()
@export_range(0.0, 4.0) var 真灯的亮度 := 0.8          ## 只照车和人，不照墙，所以远近一样亮
@export_group("外面的时刻")
@export var 天光 := Vector3.ONE:          ## 跟别的成品一样，随时刻改：白天 1,1,1
	set(v): 天光 = v; _light()
@export var 太阳 := Vector3.ONE:
	set(v): 太阳 = v; _light()
@export var 曝光 := 0.725:
	set(v): 曝光 = v; _light()
@export_group("")
@export var 名字 := ""          ## 空着就用 灯.json 里的名字。换语言时改这里
@export var 名牌的字体: Font
@export var 风机转速 := 0.45          ## 每秒几圈

const G := "res://公路隧道/共用/"
var D := ""          # 这条隧道自己的文件夹
var J := {}
var _fans: Array[Node3D] = []

# 贴图、贴图多重、分格(宽, 高, 错开, 从多高开始)、缝宽一半、缝深、每块深浅、釉面倒影
const 材质表 := {
	"墙板": ["石", .03, Vector4(1.2, .7367, 0., .49), .004, .62, .012, .55],
	"石砌": ["石", .12, Vector4(.92, .46, .5, 0.), .008, .75, .045, 0.],
	"拱顶": ["石", .025, Vector4(2.5, 1.55, 0., 2.85), .004, .26, .010, 0.],
	"石": ["石", .12], "铺石": ["石", .07], "水沟": ["石", .08, Vector4(1., 9., 0., 0.), .006, .8, .03, 0.],
	"柏油": ["土", .09, Vector4(5., 3.6, 0., 0.), .009, .62, .018, 0.],          # 5 米一道横缝
	 "标线": ["土", .05], "草地": ["草", .10], "沙地": ["土", .10], "漆": ["石", .03], "铁": ["石", .05],
}
var _m := {}
var _labels: Array[Label3D] = []

func _light() -> void:
	for s in _m.values(): _put(s)
	var d := clampf((天光.x + 天光.y + 天光.z) / 3., .25, 1.)
	for l in _labels: l.modulate = Color(.29 * d, .267 * d, .22 * d)

func _put(s: ShaderMaterial) -> void:
	var c := 灯的颜色.srgb_to_linear()
	s.set_shader_parameter("lamp_color", Vector3(c.r, c.g, c.b))
	s.set_shader_parameter("lamp_power", 灯的亮度)
	s.set_shader_parameter("lamp_floor", Vector3(灯照不到的地方.r, 灯照不到的地方.g, 灯照不到的地方.b))
	s.set_shader_parameter("day_sky", 天光)
	s.set_shader_parameter("sun_k", 太阳)
	s.set_shader_parameter("exposure", 曝光)

func 材质(n: String, 件 := false) -> Material:
	var key := n + ("_件" if 件 else "")
	if _m.has(key): return _m[key]
	var s := ShaderMaterial.new()
	s.resource_name = n
	if n == "灯罩" or n == "反光":
		s.shader = load(G + "发光.gdshader")
		s.set_shader_parameter("own", 1. if n == "反光" else 0.)
	elif n == "玻璃": s.shader = load(G + "玻璃.gdshader")
	elif n == "叶": s.shader = load(G + "叶子.gdshader")
	elif n == "小草": s.shader = load(G + "小草.gdshader")
	else:
		s.shader = load(G + "隧道.gdshader")
		if n == "牌":
			s.set_shader_parameter("sign_tex", load(D + "牌子.png"))
			s.set_shader_parameter("is_sign", 1.)
		else:
			var q: Array = 材质表.get(n, ["石", .05])
			s.set_shader_parameter("brush", load(G + "贴图/" + q[0] + ".png"))
			s.set_shader_parameter("brush_amount", q[1])
			if n in ["草地", "沙地"]: s.set_shader_parameter("brush_size", 1.)
			if q.size() > 2:
				s.set_shader_parameter("grid", q[2])
				s.set_shader_parameter("grid_line", q[3])
				s.set_shader_parameter("grid_dark", q[4])
				s.set_shader_parameter("grid_tone", q[5])
				s.set_shader_parameter("sheen", q[6])
	if 件 and not n in ["灯罩", "反光", "玻璃"]: s.set_shader_parameter("inst", 1.)
	_m[key] = s
	_put(s)
	return s

func _ready() -> void:
	D = scene_file_path.get_base_dir() + "/"
	J = JSON.parse_string(FileAccess.get_file_as_string(D + "灯.json"))
	for f in ["洞身", "灯和牌子", "栏杆", "洞口和翼墙", "盖土", "挡光壳", "远处"]:
		if f == "远处" and not ResourceLoader.exists(D + "模型/远处.glb"): continue
		var g: Node3D = load(D + "模型/" + f + ".glb").instantiate()
		g.name = f
		add_child(g)
		for n: MeshInstance3D in g.find_children("*", "MeshInstance3D", true, false):
			if f == "挡光壳":
				n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
				continue
			n.layers = 1 << 9          # 第 10 层：真灯跳过这一层，只照车和人
			if f in ["洞身", "灯和牌子", "栏杆"]: n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF          # 洞里的明暗已经算在模型里
			if f == "灯和牌子": n.visibility_range_end = 160.
			for i in n.mesh.get_surface_count():
				n.set_surface_override_material(i, 材质(n.mesh.surface_get_material(i).resource_name))
	_parts()
	_far()
	_grass()
	_lamps()
	_collide()
	_gear()

# 远近两套：离模型最外边 150 米以外换成简单的。细的先多留 3 米，不会两个都没有
func _far() -> void:
	if not has_node("远处"): return
	var far := {}
	for n: MeshInstance3D in get_node("远处").find_children("*", "MeshInstance3D", true, false): far[String(n.name)] = n
	for f in ["洞身", "洞口和翼墙", "盖土"]:
		for n: MeshInstance3D in get_node(f).find_children("*", "MeshInstance3D", true, false):
			var k := String(n.name)
			if k.begins_with("翼墙_"): k = "洞口_" + k.split("_")[1]
			if k.begins_with("盖土"): k = "盖土"
			if k.begins_with("藤"): n.visibility_range_end = 150.; continue
			var p: MeshInstance3D = far.get("远" + k)
			if p == null: continue
			var c := _box(p)
			var r := 150. + c.size.length() * .5 + (c.get_center() - _box(n).get_center()).length()
			n.visibility_range_end = r + 3.
			p.visibility_range_begin = 150. + c.size.length() * .5
			p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF if k.begins_with("洞身") else GeometryInstance3D.SHADOW_CASTING_SETTING_ON

	# 灯、牌子、凹洞跟着自己那一段洞身走：凹洞先不见的话，墙上会看到一个洞
	for n: GeometryInstance3D in get_node("灯和牌子").find_children("*", "MeshInstance3D", true, false) + get_node("零件").get_children():
		var p: MeshInstance3D = far.get("远洞身_" + (str(n.get_meta("seg")) if n.has_meta("seg") else String(n.name).get_slice("_", 1)))
		if p == null or String(n.name).begins_with("门扇"): n.visibility_range_end = 190.; continue
		var c := _box(p)
		n.visibility_range_end = 150. + c.size.length() * .5 + (c.get_center() - _box(n).get_center()).length() + 3.

# 模型的顶点存成整数，节点带缩放，所以算大小要乘回去
func _box(n: GeometryInstance3D) -> AABB:
	return n.transform * n.get_aabb()

# 重复的零件：灯、栏杆柱、箅子、路钉、消防箱……形状在 共用/零件.glb，每条隧道只存位置（零件.bin）和哪一段有几件（零件.json）
static var _lib := {}
func _parts() -> void:
	if _lib.is_empty():
		var g: Node = load(G + "零件.glb").instantiate()
		for n: MeshInstance3D in g.find_children("*", "MeshInstance3D", true, false): _lib[String(n.name)] = n.mesh
		g.free()
	var root := Node3D.new()
	root.name = "零件"
	add_child(root)
	var d := FileAccess.get_file_as_bytes(D + "零件.bin").to_float32_array()
	for q in JSON.parse_string(FileAccess.get_file_as_string(D + "零件.json")):          # [零件, 材质, 第几段, 从第几件, 几件]
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_colors = true          # 不开的话，兼容渲染器会拿错的数当颜色
		mm.use_custom_data = true
		mm.mesh = _lib[q[0]]
		mm.instance_count = int(q[4])
		mm.buffer = d.slice(int(q[3]) * 20, (int(q[3]) + int(q[4])) * 20)
		var n := MultiMeshInstance3D.new()
		n.name = "%s_%d" % [q[0], q[2]]
		n.set_meta("seg", int(q[2]))
		n.multimesh = mm
		n.material_override = 材质(q[1], true)
		n.layers = 1 << 9
		n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		root.add_child(n)

# 山坡换成地图自己的地面，边上就没有界线。盖土照地面的 768 米一页分开，名字是「盖土_列_行」
# 页：{"19_8": 那一页地面正在用的 material_override}；远：没有载入那一页时用的 mats[0]
var 山坡材质: Array[ShaderMaterial] = []          # 复制出来的；地图每一帧给地面设的东西（clock_s 之类）也要给它们设
func 接地面(页: Dictionary, 远: ShaderMaterial) -> void:
	山坡材质.clear()
	var black := Image.create_empty(1, 1, false, Image.FORMAT_R8)
	var hole := ImageTexture.create_from_image(black)
	for f in ["盖土", "远处"]:
		if not has_node(f): continue
		for n: MeshInstance3D in get_node(f).find_children("*盖土*", "MeshInstance3D", true, false):
			var src: ShaderMaterial = 页.get(String(n.name).trim_prefix("盖土_"), 远)
			var m: ShaderMaterial = src.duplicate()
			山坡材质.append(m)
			m.set_shader_parameter("layer", 4)          # 4：照模型自己的高度，不贴回高度图
			m.set_shader_parameter("tunnel_cut", hole)          # 老地面挖掉的地方，正好是这片山坡
			for i in n.mesh.get_surface_count(): n.set_surface_override_material(i, m)

func _lamps() -> void:
	for q in J["灯"]:
		var l := OmniLight3D.new()
		l.position = Vector3(q["位置"][0] - J["原点"][0], q["位置"][1], q["位置"][2] - J["原点"][1])
		l.light_color = 灯的颜色
		l.light_energy = 真灯的亮度
		l.omni_range = 9.0
		l.shadow_enabled = false
		l.light_cull_mask = 0xFFFFF & ~(1 << 9)
		l.distance_fade_enabled = true
		l.distance_fade_begin = 32.
		l.distance_fade_length = 14.
		add_child(l)

# 风机的叶片慢慢转，洞口名牌上的字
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
				n.visibility_range_end = 70.
				var t := Vector3(q["沿线"][0], q["沿线"][1], q["沿线"][2])
				add_child(n)
				n.look_at_from_position(Vector3(q["位置"][0] - J["原点"][0], q["位置"][1], q["位置"][2] - J["原点"][1]) + t * e * q["叶离中心"], Vector3(q["位置"][0] - J["原点"][0], q["位置"][1], q["位置"][2] - J["原点"][1]) + t * 50.)
				_fans.append(n)
	for q in J["名牌"]:
		var l := Label3D.new()
		l.text = 名字 if 名字 != "" else str(J["名字"])
		if 名牌的字体: l.font = 名牌的字体
		l.font_size = 96
		l.pixel_size = .0036
		l.outline_size = 0
		l.modulate = Color("4a4438")
		l.double_sided = false
		l.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
		l.visibility_range_end = 120.
		var o := Vector3(q["位置"][0] - J["原点"][0], q["位置"][1], q["位置"][2] - J["原点"][1])
		add_child(l)
		l.look_at_from_position(o, o - Vector3(q["朝"][0], 0., q["朝"][1]))
		_labels.append(l)
	_light()

func _process(dt: float) -> void:
	for n in _fans: n.rotate_object_local(Vector3.BACK, dt * 风机转速 * TAU)

func _collide() -> void:
	var f := FileAccess.get_file_as_bytes(D + "碰撞.bin")          # 几个点、几个号码；点；每三个号码一个三角形
	var m := f.decode_u32(0)
	var v := f.slice(8, 8 + m * 12).to_float32_array()
	var t := f.slice(8 + m * 12).to_int32_array()
	var p := PackedVector3Array()
	p.resize(t.size())
	for i in t.size(): p[i] = Vector3(v[t[i] * 3], v[t[i] * 3 + 1], v[t[i] * 3 + 2])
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

func _grass() -> void:
	var b := FileAccess.get_file_as_bytes(D + "草.bin")          # 几丛、最小的位置、格距；位置 3 个 16 位；转角、大小、颜色各 8 位
	var e := b.slice(0, 28).to_float32_array()
	var m := int(e[0])
	if m == 0: return
	var d := PackedFloat32Array()
	d.resize(m * 8)
	for i in m:
		for j in 3: d[i * 8 + j] = e[1 + j] + b.decode_u16(28 + i * 6 + j * 2) * e[4 + j]
		var c := 28 + m * 6 + i * 5
		d[i * 8 + 3] = b[c] / 255. * TAU
		d[i * 8 + 4] = .8 + b[c + 1] / 255.
		for j in 3: d[i * 8 + 5 + j] = b[c + 2 + j] / 255.
	var g := {}
	for i in range(0, d.size(), 8):
		var k := Vector2i(floori(d[i] / 16.), floori(d[i + 2] / 16.))
		if not g.has(k): g[k] = PackedInt32Array()
		g[k].append(i)
	var t := _tuft()
	for k in g:
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_colors = true
		mm.mesh = t
		mm.instance_count = g[k].size()
		var o := Vector3((k.x + .5) * 16., 0, (k.y + .5) * 16.)
		var n := 0
		for i in g[k]:
			mm.set_instance_transform(n, Transform3D(Basis(Vector3.UP, d[i + 3]).scaled(Vector3.ONE * d[i + 4]), Vector3(d[i], d[i + 1], d[i + 2]) - o))
			mm.set_instance_color(n, Color(d[i + 5], d[i + 6], d[i + 7]))
			n += 1
		var h := MultiMeshInstance3D.new()
		h.multimesh = mm
		h.material_override = 材质("小草")
		h.position = o
		h.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		h.layers = 1 << 9
		h.visibility_range_end = 85.
		add_child(h)
