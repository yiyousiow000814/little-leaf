extends SceneTree
# 正投影：plans.json 里每一张 [名字, 眼(站内坐标), 朝哪边(+X -X +Z -Z 或 下), 宽米, 高米, 每米像素, 要藏的节点]
func _init():
	_go.call_deferred()
func _go():
	var s = load("res://terrain/stations/%s/station.tscn" % OS.get_cmdline_user_args()[0]).instantiate()
	get_root().add_child(s)
	for m in s.find_children("*", "GeometryInstance3D", true, false):          # 图纸上不要影子里的偏色
		var ms := []
		if m is MeshInstance3D and m.mesh:
			for i in m.mesh.get_surface_count():ms.append(m.get_active_material(i))
		for q in ms:
			if q is ShaderMaterial and q.get_shader_parameter("shade_tint") != null:q.set_shader_parameter("shade_tint", Vector3(1., 1., 1.))
	var w := WorldEnvironment.new()
	w.environment = Environment.new()
	w.environment.background_mode = Environment.BG_COLOR
	w.environment.background_color = Color("f6f2e8")
	w.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	w.environment.ambient_light_color = Color("dcd8e0")
	w.environment.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	get_root().add_child(w)
	var d := DirectionalLight3D.new()
	d.look_at_from_position(Vector3.ZERO, Vector3(.48, -.695, .2), Vector3.UP)
	d.light_energy = .09
	d.light_color = Color("fffeb2")
	get_root().add_child(d)
	var v := SubViewport.new()
	v.msaa_3d = Viewport.MSAA_4X
	v.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	v.world_3d = get_root().world_3d
	get_root().add_child(v)
	var c := Camera3D.new()
	c.projection = Camera3D.PROJECTION_ORTHOGONAL
	c.near = .01
	c.far = 260.
	v.add_child(c)
	c.current = true
	for m in s.find_children("*", "GeometryInstance3D", true, false):
		m.visibility_range_end = 0.
	var args := OS.get_cmdline_user_args()
	var number := -1
	for p in JSON.parse_string(FileAccess.get_file_as_string("res://plans_%s.json" % OS.get_cmdline_user_args()[0])):
		number += 1          # plan.gd id 第几份 共几份：分开同时画
		if args.size() > 2 and number % int(args[2]) != int(args[1]):continue
		if args.size() > 3 and FileAccess.file_exists("res://图_%s_%s.png" % [args[0], p[0]]):continue
		var hid := []
		for h in p[6]:
			for n in s.find_children(h, "", true, false):
				if n is Node3D and n.visible:
					n.visible = false
					hid.append(n)
		v.size = Vector2i(int(p[3] * p[5]), int(p[4] * p[5]))
		c.size = p[4]
		var e := Vector3(p[1][0], p[1][1], p[1][2])
		var dir: Vector3 = {"+X":Vector3.RIGHT,"-X":Vector3.LEFT,"+Z":Vector3.BACK,"-Z":Vector3.FORWARD,"下":Vector3.DOWN}[p[2]]
		c.look_at_from_position(e, e + dir, Vector3.FORWARD if p[2] == "下" else Vector3.UP)
		for i in 3:await process_frame
		await RenderingServer.frame_post_draw
		v.get_texture().get_image().save_png("res://图_%s_" % OS.get_cmdline_user_args()[0] + p[0] + ".png")
		for n in hid:n.visible = true
	quit()
