# 一眼看过去真的画多少面：xvfb-run godot --rendering-driver opengl3 -s 一眼画多少面.gd -- 站id（场景在 res://terrain/stations/站id/station.tscn；看别的成品改路径和 q 里的位置）
extends SceneTree
func _init():
	_go.call_deferred()
func _go():
	var s = load("res://terrain/stations/%s/station.tscn" % OS.get_cmdline_user_args()[0]).instantiate()
	get_root().add_child(s)
	var c := Camera3D.new()
	c.far = 4000.
	c.fov = 55.
	get_root().add_child(c)
	c.make_current()
	s.set_hour(14.)
	var o := ""
	for q in [["门前", Vector3(-6, 3, -30), Vector3(0, 4, 0)], ["桥里", Vector3(44, 7.1, 2), Vector3(44, 6.9, 30)], ["60米", Vector3(-30, 14, -65), Vector3(0, 3, 0)], ["150米", Vector3(-60, 30, -140), Vector3(0, 3, 5)], ["300米", Vector3(-120, 60, -280), Vector3(0, 3, 5)], ["600米", Vector3(-240, 90, -560), Vector3(0, 3, 5)]]:
		c.look_at_from_position(q[1], q[2])
		for i in 4:await process_frame
		o += "%s %d面/%d次 " % [q[0], RenderingServer.viewport_get_render_info(get_root().get_viewport_rid(), 0, 1), RenderingServer.viewport_get_render_info(get_root().get_viewport_rid(), 0, 2)]
	print("一眼 ", o)
	quit()
