extends Node3D
## 一个车站的成品。放到 meta「origin」写的世界坐标，不转、不缩放。每分钟调用一次 set_hour(几点) 就行。
var lamps := []
var panes := []
var coats := []
var hands := []
var boards := []

func _ready():
	lamps = find_children("灯光*", "OmniLight3D", true, false)
	boards = find_children("光板*", "MeshInstance3D", true, false)
	for m in find_children("*", "MeshInstance3D", true, false):
		if m.has_meta("turn"):hands.append([m, m.get_meta("turn")])
		if not m.mesh:continue
		if m.material_override is ShaderMaterial and m.material_override.get_shader_parameter("daylight") != null and not m.material_override in panes:panes.append(m.material_override)
		for i in m.mesh.get_surface_count():
			var c = m.mesh.surface_get_material(i)
			if c is ShaderMaterial and not c in coats:coats.append(c)
			if c is ShaderMaterial and c.get_shader_parameter("daylight") != null and not c in panes:panes.append(c)
	set_hour(14.)

func set_hour(hour: float):
	var night := 1. - smoothstep(-.09, .17, sin((hour - 6.) * PI / 12.))
	var sky := Vector3(1., 1., 1.).lerp(Vector3(.115, .19, .40), night)          # 晚上的天光和月光：跟 共用/颜色和光线/说明.md 同一组
	var sun := Vector3(1., 1., 1.).lerp(Vector3(.15, .22, .43), night)
	for c in panes:c.set_shader_parameter("daylight", 1. - night)
	for c in coats:
		c.set_shader_parameter("day_sky", sky)
		c.set_shader_parameter("sun_k", sun)
	for b in boards:b.visible = night > .4
	for l in lamps:
		l.visible = night > .02
		l.light_energy = l.get_meta("energy", 1.) * night
	for h in hands:h[0].rotation.z = -hour * TAU / h[1]

## 统一画面：照 look/画面参数.json 填材质，which 是 白天、早上、傍晚、晚上。
## 没叫过 set_look 就是游戏现在的画面。要先在有显卡的电脑上量过帧率，够 60 才叫它。
## 太阳方向、影子边、天空是整个世界的，不在车站里，数字也在同一份 json。
func set_look(which := "白天", file := "res://look/画面参数.json"):
	var t: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(file))[which]
	set_hour(t.get("hour", 14.))
	var all := {}
	for m in find_children("*", "GeometryInstance3D", true, false):
		var l := [m.material_override]
		if m is MeshInstance3D and m.mesh:
			for i in m.mesh.get_surface_count():l += [m.get_surface_override_material(i), m.mesh.surface_get_material(i)]
		for c in l:
			if c is ShaderMaterial:all[c] = true
	for k in t:
		if not (k.begins_with("q_") or k in ["lit_k", "shade_sky", "shade_low", "sun_k", "day_sky"]):continue
		var v = t[k]
		if v is Array:v = Vector2(v[0], v[1]) if v.size() == 2 else Vector3(v[0], v[1], v[2])
		for c in all:c.set_shader_parameter(k, v)
	var plain_rail := not find_children("栏杆影*", "MeshInstance3D", true, false).is_empty()
	for m in find_children("护栏*", "MeshInstance3D", true, false):          # 栏杆太细：本体不投影，另放一份淡的
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if plain_rail:continue          # 这个车站另有一份只投扶手和柱子的影子
		if not m.has_node("淡影"):
			var z := MeshInstance3D.new()
			z.name = "淡影"
			z.mesh = m.mesh
			z.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
			var zm := ShaderMaterial.new()
			zm.shader = load("res://terrain/stations/rail_shadow.gdshader")
			for i in z.mesh.get_surface_count():z.set_surface_override_material(i, zm)
			m.add_child(z)
		m.get_node("淡影").get_surface_override_material(0).set_shader_parameter("q_rail", t.get("q_rail", 0.) * t.get("q_line", 1.))
