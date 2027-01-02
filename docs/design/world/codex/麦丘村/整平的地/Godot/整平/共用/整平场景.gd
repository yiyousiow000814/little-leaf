@tool
extends Node3D
## 放一个地方整平以后的成品：院子、车位、墙、台阶（整平.glb），加上重复的竖石和木柱（重复件.bin）。
## 坐标就是地图坐标：X = 地图 x，Y = 高度，Z = 地图 y。节点放在世界原点的地图 (0,0)。
@export var 模型: PackedScene
@export var 更多模型: Array[PackedScene] = []   ## 大的地方分成几个文件：整平_2.glb、整平_3.glb……
@export_file("*.bin") var 重复件 := ""
@export var 形状: PackedScene
@export var 明暗: Shader            ## 共用的手绘明暗（maiqiu_houses/materials/yard.gdshader）；不填就用普通材质
@export var 叶子: Shader            ## 树篱的叶子（maiqiu_houses/materials/leaf.gdshader）
@export var 树篱近看 := 45.0        ## 比这个近画一片一片的叶子，远一点画一团
@export_file("*.json") var 院门表 := ""   ## 每道院门在哪里、每扇转几度（院门.json）；平常都关着
@export var 近看距离 := 90.0       ## 比这个近才画一块一块的竖石，远一点用一条

func _ready() -> void:
	for 一份 in ([模型] if 模型 else []) + 更多模型:
		var m: Node = 一份.instantiate()
		add_child(m)
		for n in m.find_children("*", "MeshInstance3D", true, false):
			for i in n.mesh.get_surface_count():
				var q: Material = n.mesh.surface_get_material(i)
				if _wood == null and q and q.resource_name == "栏杆_木": _wood = q
		if 明暗:
			for n in m.find_children("*", "MeshInstance3D", true, false):
				for i in n.mesh.get_surface_count():
					n.set_surface_override_material(i, _shaded(n.mesh.surface_get_material(i)))
		for n in m.find_children("*_远看*", "GeometryInstance3D", true, false):
			n.visibility_range_begin = 近看距离
	if 院门表 != "": _gates()
	if 重复件 != "" and 形状:
		_repeat()

## 院门：平常关着。走到门口按一下开，再按一下关，接游戏自己的「开门」键：
##   var 号 := 场景.near_gate(人的位置)        # 没有门是 -1
##   场景.set_open(号, not 场景.is_open(号))
## 碰撞挂在门扇底下，跟着转。开的度数已经避开墙和停着的车。
signal gate_moved(号: int, 开: bool)
var gates := {}
func _gates() -> void:
	for q in JSON.parse_string(FileAccess.get_file_as_string(院门表)):
		var 扇 := []
		for z in q["扇"]:
			var n := find_child(z["名"], true, false) as Node3D
			if n: 扇.append([n, n.basis, deg_to_rad(z["度"])])
			else: push_error("整平：找不到院门 " + str(z["名"]))
		gates[int(q["号"])] = {at = Vector3(q["中"][0], q["中"][1], q["中"][2]), half = q["宽"] * 0.5, leaves = 扇, open = false, t = 0.0, tw = null}

func near_gate(p: Vector3, far := 2.2) -> int:   ## 最近的一道门，far 是离门多少米以内算
	var best := -1
	var d := far
	for k in gates:
		var g = gates[k]
		var w := maxf(0.0, g.at.distance_to(p) - g.half)
		if w < d:
			d = w
			best = k
	return best

func is_open(号: int) -> bool:
	return gates.has(号) and gates[号].open

func set_open(号: int, 开: bool, 秒 := 0.9) -> void:
	if not gates.has(号): return
	var g = gates[号]
	g.open = 开
	if g.tw: g.tw.kill()
	if 秒 <= 0.0: _turn(1.0 if 开 else 0.0, g)
	else:
		g.tw = create_tween().set_trans(Tween.TRANS_SINE)
		g.tw.tween_method(_turn.bind(g), g.t, 1.0 if 开 else 0.0, 秒)
	gate_moved.emit(号, 开)

func _turn(t: float, g: Dictionary) -> void:
	g.t = t
	for z in g.leaves: z[0].basis = z[1] * Basis(Vector3.UP, z[2] * t)

func _repeat() -> void:
	var src := 形状.instantiate()
	var names := ["竖石_0", "竖石_1", "竖石_2", "木柱", "树篱_0", "树篱_1", "树篱头", "树篱_远看"]
	var meshes: Array[Mesh] = []
	for s in names:
		meshes.append((src.find_child(s, true, false) as MeshInstance3D).mesh)
	var d := FileAccess.get_file_as_bytes(重复件).to_float32_array()
	var groups := {}
	for i in range(0, d.size(), 10):
		var c := 16.0 if d[i] >= 4.0 else 64.0        # 树篱分得细一点，走近了才准
		var k := Vector3i(int(d[i]), floori(d[i + 1] / c), floori(d[i + 3] / c))
		if not groups.has(k): groups[k] = PackedInt32Array()
		groups[k].append(i)
	for k in groups:
		var c := 16.0 if k.x >= 4 else 64.0
		var o := Vector3((k.y + 0.5) * c, 0, (k.z + 0.5) * c)
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_colors = true
		mm.mesh = meshes[k.x]
		mm.instance_count = groups[k].size()
		var n := 0
		for i in groups[k]:
			# kind, x, y, z, 转向, 斜, 宽, 高, 厚, 深浅
			var r := Basis(Vector3.UP, d[i + 4])
			var b := r * Basis(Vector3(1, 0, 0), Vector3(d[i + 5], 1, 0), Vector3(0, 0, 1)) * Basis.from_scale(Vector3(d[i + 6], d[i + 7], d[i + 8]))
			mm.set_instance_transform(n, Transform3D(b, Vector3(d[i + 1], d[i + 2], d[i + 3]) - o))
			mm.set_instance_color(n, Color(d[i + 9], d[i + 9], d[i + 9]))
			n += 1
		var node := MultiMeshInstance3D.new()
		node.multimesh = mm
		node.position = o
		if k.x >= 4:
			node.material_override = _leaf(meshes[k.x])
			node.visibility_range_end = 树篱近看
			node.visibility_range_end_margin = 4.0
			add_child(node)
			if k.x < 6:
				var fm := mm.duplicate() as MultiMesh
				fm.mesh = meshes[7]
				var far := MultiMeshInstance3D.new()
				far.multimesh = fm
				far.position = o
				far.material_override = node.material_override
				far.visibility_range_begin = 树篱近看
				far.visibility_range_begin_margin = 4.0
				far.visibility_range_end = 400.0
				add_child(far)
			continue
		node.material_override = _post(meshes[3]) if k.x == 3 else _tinted(meshes[k.x])
		node.visibility_range_end = 近看距离 if k.x < 3 else 160.0
		add_child(node)
	src.free()

var _wood: Material        # 这个地方栏杆的木头颜色，木柱跟它一样

func _post(m: Mesh) -> Material:
	if _wood == null: return _tinted(m)
	if 明暗: return _shaded(_wood)
	var q := _wood.duplicate() as BaseMaterial3D
	q.vertex_color_use_as_albedo = true
	return q

func _leaf(m: Mesh) -> Material:
	if not _mats.has("leaf"):
		if 叶子:
			var s := ShaderMaterial.new()
			s.shader = 叶子
			s.set_shader_parameter("detail_on", 0.0)
			_mats["leaf"] = s
		else:
			var q := m.surface_get_material(0).duplicate() as BaseMaterial3D
			q.vertex_color_use_as_albedo = true
			q.albedo_color = Color.WHITE
			q.cull_mode = BaseMaterial3D.CULL_DISABLED
			_mats["leaf"] = q
	return _mats["leaf"]

## 天光和太阳跟着时间走。进场景叫一次，以后每次换时间或天气再叫一次，用的数字跟 11090、人行道那两包一样：
##   白天 set_light(0.725)；晚上 set_light(0.725, true, Vector3(.115,.19,.40), Vector3(.15,.22,.43))
## 不叫的话，晚上的草和石墙会像白天一样亮。
func set_light(exposure: float, aces := true, day_sky := Vector3.ONE, sun := Vector3.ONE) -> void:
	for 材质 in _mats.values():
		if 材质 is ShaderMaterial:
			材质.set_shader_parameter("exposure", exposure)
			材质.set_shader_parameter("aces", aces)
			材质.set_shader_parameter("day_sky", day_sky)
			材质.set_shader_parameter("sun_k", sun)

var _mats := {}
func _shaded(q: Material) -> Material:
	if q == null: return null
	if not _mats.has(q):
		var b := q as BaseMaterial3D
		var s := ShaderMaterial.new()
		s.shader = 明暗
		var c := b.albedo_color.srgb_to_linear()
		s.set_shader_parameter("tint", Vector3(c.r, c.g, c.b))
		if b.albedo_texture: s.set_shader_parameter("albedo_tex", b.albedo_texture)
		if b.normal_enabled and b.normal_texture:
			s.set_shader_parameter("normal_tex", b.normal_texture)
			s.set_shader_parameter("normal_on", b.normal_scale)
		_mats[q] = s
	return _mats[q]

func _tinted(m: Mesh) -> Material:
	if 明暗: return _shaded(m.surface_get_material(0))
	if not _mats.has(m):
		var q := m.surface_get_material(0).duplicate() as BaseMaterial3D
		q.vertex_color_use_as_albedo = true
		_mats[m] = q
	return _mats[m]
