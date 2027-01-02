extends SceneTree
# 单独看一家：HID、SHOTS="名,ex,ey,ez,ax,ay,az,fov,太阳方位;…"
func _init() -> void: go()
func go() -> void:
	root.size = Vector2i(1400, 900); root.content_scale_mode = Window.CONTENT_SCALE_MODE_DISABLED; var w := Node3D.new(); root.add_child(w); await process_frame
	var id := OS.get_environment("HID"); var H: Node3D = load("res://maiqiu_houses/house_%s/house_%s.tscn" % [id, id]).instantiate(); w.add_child(H); H.set_light(.725, true)
	var gy := float(OS.get_environment("GY")); var g := MeshInstance3D.new(); var pm := PlaneMesh.new(); pm.size = Vector2(80, 80); g.mesh = pm; g.position.y = gy; var gm := StandardMaterial3D.new(); gm.albedo_color = Color("#7ba14c"); gm.roughness = 1.; g.material_override = gm; w.add_child(g)
	var e := WorldEnvironment.new(); var en := Environment.new(); en.background_mode = Environment.BG_COLOR; en.background_color = Color("#9ccdf2"); en.tonemap_mode = Environment.TONE_MAPPER_ACES; en.tonemap_exposure = .725; en.adjustment_enabled = true; en.adjustment_saturation = 1.1; en.adjustment_contrast = 1.03; en.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; en.ambient_light_color = Color("#a9b6d8"); en.ambient_light_energy = .7; e.environment = en; w.add_child(e)
	var s := DirectionalLight3D.new(); s.light_energy = 1.85; s.light_color = Color("#fff3dc"); s.shadow_enabled = true; s.shadow_bias = .032; s.shadow_normal_bias = 1.6; s.directional_shadow_max_distance = 60.0; w.add_child(s)
	var c := Camera3D.new(); c.near = .05; w.add_child(c); c.make_current()
	for q in OS.get_environment("SHOTS").split(";"):
		var v := q.split(","); var a := deg_to_rad(float(v[8])); s.look_at_from_position(Vector3(sin(a), .95, cos(a)), Vector3.ZERO, Vector3.UP)
		c.fov = float(v[7]); c.look_at_from_position(Vector3(float(v[1]), float(v[2]), float(v[3])), Vector3(float(v[4]), float(v[5]), float(v[6])), Vector3.UP)
		for i in 4: await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_jpg("/tmp/v/hs_%s_%s.jpg" % [id, v[0]], .92)
	quit()
