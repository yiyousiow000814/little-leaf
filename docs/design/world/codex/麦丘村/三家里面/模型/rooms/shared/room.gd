@tool
extends Node3D
## 放一间设计好的房间。房子放在哪里、转到哪个方向都可以，光会跟着房间走。
## 坐标跟 麦丘.json 一样：x = u，y = 离一楼地板的高，z = -v。
@export var light_l0: Texture3D
@export var light_l1: Texture3D
@export var box_min := Vector3.ZERO
@export var box_size := Vector3.ONE
## 这间房多亮算「正常」：暗的房间小一点，眼睛会适应
@export var ref_light := 0.058
## 主要那扇窗的中心（u, 高, v）：釉和搪瓷上的亮点
@export var window_pos := Vector3(3.65, 1.55, 0.25)
## 地面和桌面的软影子，和它盖住的范围（u, 高反过来的 v, 长, 宽）
@export var floor_map: Texture2D
@export var floor_rect := Vector4.ZERO
## 开着：进场时把不会动的东西按材质合起来画，快很多；关掉可以一件一件改
@export var merge := true
## 1 = 白天，0 = 晚上
@export_range(0.0, 1.0) var day := 1.0:
	set(v):
		day = v
		for m in _mats.values(): m.set_shader_parameter("day", v)
var _mats := {}
## 全游戏共用的光。改时刻叫 set_time("早上"、"白天"、"傍晚"、"晚上")，房子那边叫一次就够
const LOOK := {"lit_k": Vector3(1.26, 1.10, .86), "q_sun": .84, "q_up": 1.19, "q_edge": Vector2(.05, .95), "q_gold": 1.0, "q_air": .095, "q_foot": 1.5}
const TIMES := {
	"白天": {"sun_k": Vector3(1, 1, 1), "day_sky": Vector3(1, 1, 1), "q_win": 1.0, "q_pool": 0.0, "q_glow": .12, "q_gold": 1.0, "day": 1.0},
	"早上": {"sun_k": Vector3(1.06, .94, .74), "day_sky": Vector3(.90, .95, 1.04), "q_win": 1.12, "q_pool": 0.0, "q_glow": .12, "q_gold": 1.0, "day": 1.0},
	"傍晚": {"sun_k": Vector3(1.12, .74, .42), "day_sky": Vector3(.70, .64, .80), "q_win": 1.0, "q_pool": .8, "q_glow": 1.0, "q_gold": 1.0, "day": .5},
	"晚上": {"sun_k": Vector3(.15, .225, .44), "day_sky": Vector3(.125, .20, .41), "q_win": 1.0, "q_pool": 1.5, "q_glow": 1.0, "q_gold": 0.0, "day": 0.0}}
func set_time(t: String) -> void:
	for k in TIMES[t]:
		if k == "day": day = TIMES[t][k]
		else:
			for m in _mats.values(): m.set_shader_parameter(k, TIMES[t][k])
## 跟场景的 env.tonemap_exposure 一样；没有用 ACES 就把 aces 设成 false
func set_tonemap(exposure: float, aces := true) -> void:
	for m in _mats.values(): m.set_shader_parameter("exposure", exposure); m.set_shader_parameter("aces", aces)
var _fire: OmniLight3D
var _fe := 0.0
## 炉火的光跟着火轻轻跳
func _process(_d: float) -> void:
	if _fire == null or Engine.is_editor_hint() or not _fire.is_visible_in_tree(): return
	var t := Time.get_ticks_msec() * 0.001; _fire.light_energy = _fe * (1.0 + 0.10 * sin(t * 7.3) + 0.07 * sin(t * 12.7 + 1.0) + 0.05 * sin(t * 3.1))
func _ready() -> void:
	_fire = get_node_or_null("炉火的光"); set_process(_fire != null)
	if _fire: _fe = _fire.light_energy
	set_notify_transform(true)
	var lamps := PackedVector4Array()
	for c in get_children(): if c is OmniLight3D and String(c.name).begins_with("灯的光") and lamps.size() < 8: lamps.append(Vector4(c.position.x, c.position.y, -c.position.z, c.omni_range))
	var ln := lamps.size()
	while lamps.size() < 8: lamps.append(Vector4.ZERO)
	for n in find_children("*", "MeshInstance3D", true, false):
		for i in n.mesh.get_surface_count():
			var m: Material = n.get_surface_override_material(i) if n.get_surface_override_material(i) else n.mesh.surface_get_material(i)
			if m is ShaderMaterial:
				if not _mats.has(m):
					var c: ShaderMaterial = m.duplicate()
					c.set_shader_parameter("light_l0", light_l0); c.set_shader_parameter("light_l1", light_l1)
					c.set_shader_parameter("box_min", box_min); c.set_shader_parameter("box_size", box_size); c.set_shader_parameter("day", day); c.set_shader_parameter("ref_light", ref_light); c.set_shader_parameter("window_pos", window_pos)
					if floor_map: c.set_shader_parameter("floor_map", floor_map); c.set_shader_parameter("floor_rect", floor_rect)
					for k in LOOK: c.set_shader_parameter(k, LOOK[k])
					var nm := m.resource_name; if nm.begins_with("纱_") or nm in ["linen", "oat", "enamel", "white"] or nm.begins_with("glaze"): c.set_shader_parameter("shade", 1.0)
					c.set_shader_parameter("lamps", lamps); c.set_shader_parameter("lamp_n", ln)
					_mats[m] = c
				n.set_surface_override_material(i, _mats[m])
	if merge and not Engine.is_editor_hint(): _merge()
	_place(); set_time("白天")
func _notification(w: int) -> void:
	if w == NOTIFICATION_TRANSFORM_CHANGED: _place()
func _place() -> void:
	# 房间自己的 (u, 高, v)：z 反过来
	var t := Transform3D(Basis(Vector3(1, 0, 0), Vector3(0, 1, 0), Vector3(0, 0, -1)), Vector3.ZERO) * global_transform.affine_inverse()
	for m in _mats.values(): m.set_shader_parameter("to_room", t)

## 比这个小的东西不投太阳影子（米）。脚下的软影子是烤在地面图里的，照样有
const SMALL := 0.25
## 有窗、或者有门通到外面的房间，太阳才照得进来
func _sun_gets_in() -> bool:
	var h := get_parent(); var r := String(name).get_slice("_", 0)
	if h == null or not ("plan" in h) or h.plan.is_empty(): return true
	return h.plan.windows.has(r) or r in h.plan.outer.values()
func _merge() -> void:
	var st := {}; var back := global_transform.affine_inverse(); var sun := _sun_gets_in()
	for gn in ["房壳", "家具和物品"]:
		var g := get_node_or_null(gn)
		if g == null: continue
		for n in g.find_children("*", "MeshInstance3D", true, false):
			var small: bool = n.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			var cast: int = n.cast_shadow      # 太阳影子只留看得到的：房壳有「挡光」替它挡；照不进太阳的房间和小东西不用
			if cast != GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY and (gn == "房壳" or not sun or (back * n.global_transform * n.get_aabb()).get_longest_axis_size() < SMALL): cast = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			for i in n.mesh.get_surface_count():
				var m: Material = n.get_surface_override_material(i) if n.get_surface_override_material(i) else n.mesh.surface_get_material(i)
				var k := [m, small, cast]
				if not st.has(k): var s := SurfaceTool.new(); s.begin(Mesh.PRIMITIVE_TRIANGLES); st[k] = s
				st[k].append_from(n.mesh, i, back * n.global_transform)
			n.visible = false
	var h := Node3D.new(); h.name = "合起来画的"; add_child(h)
	for k in st:
		var v := MeshInstance3D.new(); v.mesh = st[k].commit(); v.mesh.surface_set_material(0, k[0]); v.cast_shadow = k[2]; v.visibility_range_end = 30.0; v.visibility_range_end_margin = 2.0; h.add_child(v)
## 收起来的时候门扇还留着，别的都不画
func show_inside(on: bool) -> void:
	for c in get_children():
		if c.name == "会动的":
			for d in c.get_children():
				if not String(d.name).contains("门"): d.visible = on
		elif c is Node3D and not (c is StaticBody3D) and c.name != "挡光": c.visible = on
