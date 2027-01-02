extends SceneTree
# 站在一个地方看，画多少三角形、画几次（有太阳影子）。要有画面：xvfb-run godot --rendering-method gl_compatibility --path 项目 -s 数面数.gd -- 配置.json
# 配置：[{"名":"客厅","场景":"res://….tscn","相机":[x,y,z],"看":[x,y,z],"角":70,"开门":["厨房"]}]  （米，x 右、y 往屋里、z 高）
func D(a) -> Vector3: return Vector3(a[0], a[2], -a[1])
func _initialize() -> void: run.call_deferred()
func run() -> void:
	var s := DirectionalLight3D.new(); s.shadow_enabled = true; s.directional_shadow_max_distance = 60.0; root.add_child(s); s.look_at_from_position(Vector3(9, 7, 4.5), Vector3.ZERO)
	var c := Camera3D.new(); c.near = .05; root.add_child(c); c.make_current(); var had := ""; var t: Node
	for q in JSON.parse_string(FileAccess.get_file_as_string(OS.get_cmdline_user_args()[0])):
		if q["场景"] != had:
			if t: t.queue_free()
			t = load(q["场景"]).instantiate(); root.add_child(t); had = q["场景"]
		for d in q.get("开门", []): t.set_open(d, true, 0.01)
		c.fov = q.get("角", 70); c.look_at_from_position(D(q["相机"]), D(q["看"])); await create_timer(.5).timeout; await RenderingServer.frame_post_draw
		print(q["名"], "  三角形 ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME) / 1000, " 千  画 ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), " 次")
	quit()
