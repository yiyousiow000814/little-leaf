extends SceneTree
# 在真的 Godot 里看成品：眼、看向（世界坐标）、上下视角
var V := [["井",[14226.5,87.9,8177.6],[14228,86.9,8180],45],["厕所",[14266.5,88.9,8163.5],[14265,88.6,8171],50],["查西",[14178,94,8168],[14186,84.5,8186],60],["查东",[14268,93,8166],[14256,84.5,8178],60],["查西低",[14180,87.6,8187],[14192,85,8186],60],["正门",[14221.2,89.1,8164.4],[14229.6,90.2,8192],56.1],["全站",[14278,113.3,8140],[14226,86,8202],47.5],["桥",[14253,102.9,8167],[14268.5,88.6,8205],42.6],["月台",[14196.3,87.6,8205],[14242,88.1,8207.2],53.7],["轿厢",[14274.75,87.53,8205],[14275.3,87.2,8207],64.7],["电梯门",[14274,87.43,8202],[14275.2,87.1,8206],56.1],["院子",[14224.1,87.6,8175.3],[14233.2,89,8189],56.1],["坡道",[14190,90.5,8166],[14204,86.5,8176],55],["坡道下",[14220.5,87.7,8178.3],[14213,86.2,8173.5],60],["坡道尽头",[14188,89.5,8178.5],[14193,86.9,8172.5],60],["灯",[14255.5,88,8190],[14260,87.6,8193],60],["桥里",[14272.4,93,8225.6],[14271.3,92.7,8200],58.7]]
func _init():
	_go.call_deferred()
func _go():
	get_root().size = Vector2i(1600, 900)
	var s = load("res://terrain/stations/oasis/station.tscn").instantiate()
	s.position = s.get_meta("origin")
	get_root().add_child(s)
	var w := WorldEnvironment.new()
	w.environment = Environment.new()
	w.environment.background_mode = Environment.BG_COLOR
	w.environment.background_color = Color("8ec4ec")
	w.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	w.environment.ambient_light_color = Color("a69fb1")
	w.environment.ambient_light_energy = 1.
	w.environment.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	get_root().add_child(w)
	var d := DirectionalLight3D.new()
	d.look_at_from_position(Vector3.ZERO, Vector3(.48, -.695, .535), Vector3.UP)
	d.light_energy = .15
	d.light_color = Color("fffeb2")
	d.shadow_enabled = true
	d.directional_shadow_max_distance = 90.
	get_root().add_child(d)
	var g := MeshInstance3D.new()
	g.mesh = PlaneMesh.new()
	g.mesh.size = Vector2(700, 700)
	g.position = Vector3(14228, 83.9, 8192)
	g.material_override = StandardMaterial3D.new()
	g.material_override.albedo_color = Color("dcbd86")
	get_root().add_child(g)
	var c := Camera3D.new()
	c.near = .05
	c.far = 900.
	get_root().add_child(c)
	c.current = true
	for i in 3:await process_frame
	s.get_node("电梯_2").call_to(0)
	s.get_node("电梯_2").hold_time = 999.
	s.get_node("电梯_2").door_time = .01
	for i in 30:await physics_frame
	var only := OS.get_cmdline_user_args()
	if "晚上" in only:
		s.set_hour(21.)
		w.environment.background_color = Color("1f2c4e")
		w.environment.ambient_light_color = Color("4c5a8c")
		w.environment.ambient_light_energy = .8
		d.visible = false
	if "镜子" in only:
		c.fov = 64.7
		c.look_at_from_position(Vector3(14274.75, 87.53, 8205.0), Vector3(14275.3, 87.2, 8207))
		RenderingServer.global_shader_parameter_set("leaf_eye_base", c.global_position)
		for i in 6:await process_frame
		await RenderingServer.frame_post_draw
		var im: Image = s.get_node("电梯_2").view.get_texture().get_image()
		im.generate_mipmaps()
		ResourceSaver.save(ImageTexture.create_from_image(im), "res://terrain/stations/oasis/material/mirror_still.res", ResourceSaver.FLAG_COMPRESS)
		im.save_png("res://mirror_still.png")
		quit()
		return
	for v in V:
		if only.size() and not v[0] in only:continue
		c.fov = v[3]
		c.look_at_from_position(Vector3(v[1][0], v[1][1], v[1][2]), Vector3(v[2][0], v[2][1], v[2][2]))
		RenderingServer.global_shader_parameter_set("leaf_eye_base", c.global_position)
		for i in 4:await process_frame
		await RenderingServer.frame_post_draw
		get_root().get_texture().get_image().save_jpg("res://看_" + ("夜_" if "晚上" in only else "") + v[0] + ".jpg", .9)
	quit()
