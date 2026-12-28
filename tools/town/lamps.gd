extends SceneTree
## Fixed frame step for review. The normal game clock drives the fault.
func _initialize():
	capture.call_deferred()

func capture():
	var scene=load("res://town/coast.tscn").instantiate()
	root.add_child(scene)
	scene.preview=true
	await process_frame
	scene.frame("Weak")
	var dest=OS.get_environment("CAFE_OUT").path_join("LampFrames")
	DirAccess.make_dir_recursive_absolute(dest)
	for i in 12:await RenderingServer.frame_post_draw
	scene.clock_time=10.
	scene.preview=false
	for i in 180:
		await RenderingServer.frame_post_draw
		var file=dest.path_join("%04d.jpg"%i)
		if root.get_texture().get_image().save_jpg(file,.98)!=OK:
			quit(1)
			return
	quit()
