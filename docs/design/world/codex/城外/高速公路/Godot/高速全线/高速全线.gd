@tool
extends "res://高速隧道/共用/高速隧道.gd"
## 整条高速。节点放在原点，不用转：地图 x 就是 X，海拔是 Y，地图 y 是 Z。
## 相机走到哪里就读哪里的段（每段 400 米），走远了放掉。材质、光照跟高速隧道同一套，set_look 也一样用。

@export var 读多远 := 1200.0          ## 离相机多远以内的段读进来
@export var 跟着相机 := true
@export var 要碰撞 := true

const H := "res://高速全线/"
const 看多远 := {"绿篱0": 95., "绿篱1": 95., "篱花": 95., "路钉": 120., "桥排水口": 60., "花0": 80., "花1": 80., "花2": 80., "花3": 80., "旱花0": 80., "旱花1": 80., "急流槽": 500., "石墙头": 300., "护栏头": 300., "护栏尾柱": 250., "格子": 700., "桥灯托座": 250., "灯杆": 900., "灯圈": 900., "桥台": 900., "石墙0": 600., "石墙1": 600., "石墙2": 600., "石墙3": 600., "挡土墙": 700., "隔音墙": 700.}
var IX := {}
var _mesh := {}
var _col := {}
var _seg := {}
var _pool: Array[SpotLight3D] = []
var _lampat := {}
var _hm: ShaderMaterial
var _fm: StandardMaterial3D
var _far := {}          ## 远处的小模型，近的段读进来就藏

func _ready() -> void:
	IX = JSON.parse_string(FileAccess.get_file_as_string(H + "段/索引.json"))
	for f in ["零件", "植物"]:
		var r: Node = load(H + f + ".glb").instantiate()
		for n: MeshInstance3D in r.find_children("*", "MeshInstance3D", true, false):
			for i in n.mesh.get_surface_count(): n.mesh.surface_set_material(i, 材质(n.mesh.surface_get_material(i).resource_name))
			_mesh[String(n.name)] = n.mesh
		r.free()
	var q: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(H + "零件.json"))["碰撞"]
	for k in q:
		var v := PackedVector3Array()
		for p in q[k]: v.append(Vector3(p[0], p[1], p[2]))
		_col[k] = v
	_hm = ShaderMaterial.new()
	_hm.shader = load(G + "光晕.gdshader")
	_halo = _hm
	if not Engine.is_editor_hint():
		for i in 14:
			var l := SpotLight3D.new()
			l.light_color = Color(灯的颜色.r, 灯的颜色.g * .97, 灯的颜色.b * .88)
			l.spot_range = 19.
			l.spot_angle = 68.
			l.spot_attenuation = .8
			l.light_cull_mask = 0xFFFFF & ~(1 << 9)
			l.rotation.x = -PI / 2.
			add_child(l)
			_pool.append(l)
			_spots.append(l)
	_fm = StandardMaterial3D.new()
	_fm.vertex_color_use_as_albedo = true
	_fm.vertex_color_is_srgb = true
	_fm.roughness = 1.
	_fm.cull_mode = BaseMaterial3D.CULL_DISABLED
	for k in IX["远"]:
		var d := FileAccess.get_file_as_bytes(H + "段/远_%03d.bin" % int(k)).to_float32_array()
		var V := PackedVector3Array()
		var C := PackedColorArray()
		for i in range(0, d.size(), 6):
			V.append(Vector3(d[i], d[i + 1], d[i + 2]))
			C.append(Color(d[i + 3], d[i + 4], d[i + 5]))
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		for i in V.size():
			st.set_color(C[i])
			st.add_vertex(V[i])
		st.generate_normals()
		var m := MeshInstance3D.new()
		m.mesh = st.commit()
		m.material_override = _fm
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		m.position = Vector3(IX["段"][int(k)]["原点"][0], 0., IX["段"][int(k)]["原点"][2])
		add_child(m)
		_far[int(k)] = m
	_light()

func 材质(n: String) -> Material:
	if n == "路牌2" and not _m.has(n):
		var s := ShaderMaterial.new()
		s.resource_name = n
		s.shader = load(G + "高速隧道.gdshader")
		s.set_shader_parameter("sign_tex", load(H + "路牌2.png"))
		s.set_shader_parameter("is_sign", 1.)
		_m[n] = s
		_put(s)
	return super(n)

func _process(_d: float) -> void:
	if not 跟着相机 or Engine.is_editor_hint(): return
	var c := get_viewport().get_camera_3d()
	if c: 走到(c.global_position)

func 走到(p: Vector3) -> void:
	for k in IX["段"].size():
		if IX["段"][k] == null: continue
		var o = IX["段"][k]["原点"]
		var d := Vector2(o[0] - p.x, o[2] - p.z).length()
		if d < 读多远 and not _seg.has(k): 读段(k)
		elif d > 读多远 + 300. and _seg.has(k):
			_seg[k].queue_free()
			_seg.erase(k)
			if _far.has(k): _far[k].visible = true
			_lampat.erase(k)
	var near := []
	for k in _lampat:
		for q in _lampat[k]:
			var d: float = q.distance_squared_to(p)
			if d < 8100.: near.append([d, q])
	near.sort_custom(func(a, b): return a[0] < b[0])
	for i in _pool.size():
		_pool[i].visible = i < near.size() and _lamp_on() > .01
		if i < near.size(): _pool[i].global_position = near[i][1]

func 读段(k: int) -> void:
	var g := Node3D.new()
	var o := Vector3(IX["段"][k]["原点"][0], 0., IX["段"][k]["原点"][2])
	g.position = o
	g.name = "段%d" % k
	add_child(g)
	_seg[k] = g
	if _far.has(k): _far[k].visible = false
	var nm := H + "段/段_%03d" % k
	var r: Node3D = load(nm + ".glb").instantiate()
	g.add_child(r)
	for n: MeshInstance3D in r.find_children("*", "MeshInstance3D", true, false):
		n.layers = 1 << 9
		for i in n.mesh.get_surface_count(): n.set_surface_override_material(i, 材质(n.mesh.surface_get_material(i).resource_name))
	var d := FileAccess.get_file_as_bytes(nm + ".bin").to_float32_array()
	var b := {}
	var tri := FileAccess.get_file_as_bytes(nm + "_碰撞.bin").to_float32_array() if 要碰撞 else PackedFloat32Array()
	var V := PackedVector3Array()
	for i in range(0, tri.size(), 3): V.append(Vector3(tri[i], tri[i + 1], tri[i + 2]))
	var lp := []
	for i in range(0, d.size(), 13):
		var n: String = IX["零件"][int(d[i])]
		var key := [n, floori(d[i + 1] / 100.), floori(d[i + 3] / 100.)]
		if not b.has(key): b[key] = []
		var a := d[i + 4]
		var t := Transform3D(Basis(Vector3(cos(a), d[i + 5], sin(a)) * d[i + 6], Vector3(0, d[i + 7], 0), Vector3(-sin(a), 0, cos(a)) * d[i + 8]), Vector3(d[i + 1], d[i + 2], d[i + 3]))
		b[key].append([t, Color(d[i + 10], d[i + 11], d[i + 12]), d[i + 9]])
		if 要碰撞 and _col.has(n):
			for p in _col[n]: V.append(t * p)
		if n == "灯杆": lp.append(t * Vector3(2.75, 10.86, 0.))
	for key in b:
		if not _mesh.has(key[0]): continue
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_colors = true
		mm.use_custom_data = true
		mm.mesh = _mesh[key[0]]
		mm.instance_count = b[key].size()
		var c := Vector3((key[1] + .5) * 100., b[key][0][0].origin.y, (key[2] + .5) * 100.)
		for i in b[key].size():
			var t: Transform3D = b[key][i][0]
			t.origin -= c
			mm.set_instance_transform(i, t)
			mm.set_instance_color(i, b[key][i][1])
			mm.set_instance_custom_data(i, Color(b[key][i][2], 0, 0, 0))
		var h := MultiMeshInstance3D.new()
		h.multimesh = mm
		h.position = c
		h.layers = 1 << 9
		h.visibility_range_end = 看多远.get(key[0], 450.) + 70.
		if key[0].begins_with("花") or key[0].begins_with("旱花") or key[0] in ["篱花", "路钉", "灯圈"]: h.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		g.add_child(h)
	if lp.size():
		var qm := QuadMesh.new()
		qm.size = Vector2(3.4, 3.4)
		qm.material = _hm
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = qm
		mm.instance_count = lp.size()
		for i in lp.size(): mm.set_instance_transform(i, Transform3D(Basis(), lp[i]))
		var h := MultiMeshInstance3D.new()
		h.multimesh = mm
		h.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		g.add_child(h)
		_lampat[k] = lp.map(func(q): return q + o)
	if 要碰撞 and V.size():
		var body := StaticBody3D.new()
		var cs := CollisionShape3D.new()
		var sh := ConcavePolygonShape3D.new()
		sh.set_faces(V)
		sh.backface_collision = true
		cs.shape = sh
		body.add_child(cs)
		g.add_child(body)
