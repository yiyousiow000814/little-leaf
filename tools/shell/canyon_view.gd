extends SceneTree
func _initialize():
	make_view.call_deferred()
func make_view():
	var world=load("res://terrain/world.gd").new()
	root.add_child(world)
	world.set_process(false)
	var cam=world.cam
	cam.projection=Camera3D.PROJECTION_ORTHOGONAL
	cam.keep_aspect=Camera3D.KEEP_WIDTH
	cam.size=1390.
	cam.look_at_from_position(Vector3(14737,938,6563),Vector3(14737,0,6563),Vector3.FORWARD)
	world.update_lod(true)
	world.atmosphere(0.)
	for i in 5:await RenderingServer.frame_post_draw
	quit(root.get_texture().get_image().save_jpg(OS.get_environment("CAFE_OUT")+"/RedRock.jpg",.974))
