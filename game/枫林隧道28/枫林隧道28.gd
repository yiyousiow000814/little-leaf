@tool
extends Node3D
## 枫林隧道 28：河两岸的洞口、翼墙、挖开的坡、河岸、栏杆、洞身、灯、轨道。整个场景放进世界就能用。
## 节点位置 = 地图 (25020, 7210)，高度 0。X = 地图 x，Z = 地图 y，朝向不用转。
## 放进去以前，先按 挖掉老地面的范围.json 把老地面、老轨道、老洞口、老电线杆拿掉。

@export_group("洞里的灯：整个游戏的灯光定下来以后，只改这里")
@export var 灯的颜色 := Color("ffd08a"):
	set(v): 灯的颜色 = v; _light()
@export_range(0.0, 3.0) var 灯的亮度 := 2.5:          ## 画在墙上、地上、轨道上的灯光
	set(v): 灯的亮度 = v; _light()
@export var 两灯中间的底光 := Color(0.085, 0.076, 0.096):   ## 线性
	set(v): 两灯中间的底光 = v; _light()
@export_range(0.0, 4.0) var 真灯的亮度 := 0.9          ## 只照火车和人，不再照墙，所以远近一样亮
@export_group("")
@export var 真灯看多远 := 70.0

const D := "res://枫林隧道28/"
const 材质表 := {"石": ["石", .13], "洞壁": ["洞壁", .34], "混凝土": ["石", .10], "道砟": ["道砟", .42], "枕木": ["木", .22], "木": ["木", .2], "钢轨": ["石", .05], "轨面": ["石", .03], "铁": ["石", .05], "瓷": ["石", .03], "草地": ["草", .20], "土": ["土", .17], "河床": ["道砟", .3], "水沟水": ["土", .10]}
var _m := {}

func _light() -> void:
	for s in _m.values(): _put(s)

func _put(s: ShaderMaterial) -> void:
	var c := 灯的颜色.srgb_to_linear()
	s.set_shader_parameter("lamp_color", Vector3(c.r, c.g, c.b))
	s.set_shader_parameter("lamp_power", 灯的亮度)
	s.set_shader_parameter("lamp_floor", Vector3(两灯中间的底光.r, 两灯中间的底光.g, 两灯中间的底光.b))

func 材质(n: String) -> Material:
	if _m.has(n): return _m[n]
	var s := ShaderMaterial.new()
	s.resource_name = n
	if n == "灯罩": s.shader = load(D + "灯罩.gdshader")
	elif n == "光晕": s.shader = load(D + "光晕.gdshader")
	elif n == "叶": s.shader = load(D + "叶子.gdshader"); s.set_shader_parameter("brush_amount", 0.0)
	elif n == "小草": s.shader = load(D + "小草.gdshader")
	elif n == "石子": s.shader = load(D + "石子.gdshader"); s.set_shader_parameter("brush_amount", 0.0)
	else:
		s.shader = load(D + "隧道.gdshader")
		var q: Array = 材质表.get(n, ["石", .05])
		s.set_shader_parameter("brush", load(D + "贴图/" + q[0] + ".png"))
		s.set_shader_parameter("brush_amount", q[1])
	_m[n] = s
	_put(s)
	return s

func _ready() -> void:
	for f in ["洞口和翼墙", "洞身", "轨道", "地面和河岸", "藤和灌木", "挡光壳"]:
		var g: Node3D = load(D + "模型/" + f + ".glb").instantiate()
		g.name = f
		add_child(g)
		for n: MeshInstance3D in g.find_children("*", "MeshInstance3D", true, false):
			if f == "挡光壳":
				n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
				continue
			for i in n.mesh.get_surface_count():
				n.set_surface_override_material(i, 材质(n.mesh.surface_get_material(i).resource_name))
			if n.name.begins_with("接触线"):
				n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF   # 线太细，影子会碎成点
			if f == "地面和河岸" and n.name.begins_with("地面"):
				n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	_instances()
	_lamps()
	_collide()

func _lamps() -> void:
	var j = JSON.parse_string(FileAccess.get_file_as_string(D + "灯.json"))
	for q in j["灯"]:
		var l := OmniLight3D.new()
		l.position = Vector3(q["位置"][0] - 25020.0, q["位置"][1], q["位置"][2] - 7210.0)
		l.light_color = 灯的颜色
		l.light_energy = 真灯的亮度
		l.omni_range = 9.0
		l.shadow_enabled = false
		l.distance_fade_enabled = true
		l.distance_fade_begin = 真灯看多远 * .7
		l.distance_fade_length = 真灯看多远 * .3
		add_child(l)
		var h := MeshInstance3D.new()          # 灯边上的一圈光晕
		h.mesh = QuadMesh.new()
		h.mesh.size = Vector2(1.5, 1.5)
		h.material_override = 材质("光晕")
		h.position = l.position
		h.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		h.visibility_range_end = 120.
		add_child(h)

func _collide() -> void:
	var v := FileAccess.get_file_as_bytes(D + "碰撞.bin").to_float32_array()
	var p := PackedVector3Array()
	p.resize(v.size() / 3)
	for i in p.size(): p[i] = Vector3(v[i * 3], v[i * 3 + 1], v[i * 3 + 2])
	var s := ConcavePolygonShape3D.new()
	s.set_faces(p)
	s.backface_collision = true
	var b := StaticBody3D.new()
	b.name = "碰撞"
	var c := CollisionShape3D.new()
	c.shape = s
	b.add_child(c)
	add_child(b)

func _mesh(k: int) -> Mesh:
	var s := SurfaceTool.new()
	s.begin(Mesh.PRIMITIVE_TRIANGLES)
	if k == 0:          # 道砟的石子：六个面，压扁
		var P := [Vector3(1, 0, .2), Vector3(.2, 0, 1), Vector3(-.9, 0, .5), Vector3(-.6, 0, -.8), Vector3(.5, 0, -.9), Vector3(.1, .95, .05)]
		for i in 5:
			s.set_color(Color(1, 1, 1, .95)); s.set_uv2(Vector2(0, 1))
			s.add_vertex(P[5]); s.add_vertex(P[i]); s.add_vertex(P[(i + 1) % 5])
		s.generate_normals()
	elif k == 1:        # 一丛草：九片弯的叶子
		for i in 9:
			var a := i * 2.4
			var o := Vector3(cos(a * 1.7), 0, sin(a * 1.7)) * .09
			var d := Vector3(cos(a), 0, sin(a))
			var w := Vector3(-d.z, 0, d.x) * .011
			var h := .15 + .05 * (i % 3)
			var m := o + d * .03 + Vector3(0, h * .55, 0)
			var t := o + d * .085 + Vector3(0, h, 0)
			for q in [[o - w, 0.], [o + w, 0.], [m + w * .8, .55], [o - w, 0.], [m + w * .8, .55], [m - w * .8, .55], [m - w * .8, .55], [m + w * .8, .55], [t, 1.]]:
				s.set_uv(Vector2(0, q[1])); s.set_normal(Vector3.UP); s.add_vertex(q[0])
	else:               # 落下来的枫叶
		var P := [Vector2(0, -.6), Vector2(.12, -.15), Vector2(.6, -.25), Vector2(.35, .08), Vector2(.62, .42), Vector2(.2, .3), Vector2(0, .8), Vector2(-.2, .3), Vector2(-.62, .42), Vector2(-.35, .08), Vector2(-.6, -.25), Vector2(-.12, -.15)]
		for i in 12:
			for q in [Vector2.ZERO, P[i], P[(i + 1) % 12]]:
				s.set_color(Color(1, 1, 1, 1)); s.set_uv2(Vector2(0, 1)); s.set_normal(Vector3.UP); s.add_vertex(Vector3(q.x, abs(q.x) * .25, q.y))
	return s.commit()

func _instances() -> void:
	var d := FileAccess.get_file_as_bytes(D + "重复件.bin").to_float32_array()
	var g := {}
	for i in range(0, d.size(), 12):
		var k := Vector3i(int(d[i]), floori(d[i + 1] / 16.), floori(d[i + 3] / 16.))
		if not g.has(k): g[k] = PackedInt32Array()
		g[k].append(i)
	var ms := [_mesh(0), _mesh(1), _mesh(2)]
	for k in g:
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_colors = true
		mm.use_custom_data = true
		mm.mesh = ms[k.x]
		mm.instance_count = g[k].size()
		var o := Vector3((k.y + .5) * 16., 0, (k.z + .5) * 16.)
		var n := 0
		for i in g[k]:
			var b := Basis(Vector3.UP, d[i + 4])
			if k.x == 2: b = b * Basis(Vector3.RIGHT, d[i + 6])
			mm.set_instance_transform(n, Transform3D(b * Basis.from_scale(Vector3(d[i + 5], d[i + 5] * (d[i + 6] if k.x < 2 else 1.), d[i + 5])), Vector3(d[i + 1], d[i + 2], d[i + 3]) - o))
			mm.set_instance_color(n, Color(d[i + 7], d[i + 8], d[i + 9], 1.))
			mm.set_instance_custom_data(n, Color(d[i + 10], d[i + 11], 0, 0))
			n += 1
		var q := MultiMeshInstance3D.new()
		q.multimesh = mm
		q.position = o
		q.material_override = 材质(["石子", "小草", "叶"][k.x])
		q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		q.visibility_range_end = [45., 85., 60.][k.x]
		add_child(q)
