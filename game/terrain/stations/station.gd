extends Node3D
## 一个车站的成品。放到 meta「origin」写的世界坐标，不转、不缩放。每分钟调用一次 set_hour(几点) 就行。
var lamps := []
var panes := []
var hands := []
var boards := []

func _ready():
	lamps = find_children("灯光*", "OmniLight3D", true, false)
	boards = find_children("光板*", "MeshInstance3D", true, false)
	for m in find_children("*", "MeshInstance3D", true, false):
		if m.has_meta("turn"):hands.append([m, m.get_meta("turn")])
		if not m.mesh:continue
		for i in m.mesh.get_surface_count():
			var c = m.mesh.surface_get_material(i)
			if c is ShaderMaterial and c.get_shader_parameter("daylight") != null and not c in panes:panes.append(c)
	set_hour(14.)

func set_hour(hour: float):
	var night := 1. - smoothstep(-.09, .17, sin((hour - 6.) * PI / 12.))
	for c in panes:c.set_shader_parameter("daylight", 1. - night)
	for b in boards:b.visible = night > .4
	for l in lamps:
		l.visible = night > .02
		l.light_energy = l.get_meta("energy", 1.) * night
	for h in hands:h[0].rotation.z = -hour * TAU / h[1]
