extends SceneTree
func _initialize():call_deferred("run")
func run():
	var world=load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.set_process(false)
	world.manual=true
	world.cam.near=.047
	world.cam.fov=67.
	var cases=JSON.parse_string(FileAccess.get_file_as_string(OS.get_cmdline_user_args()[0]))

	for c in cases:
		var a=c.gates[0][0]
		var p:=Vector3(a[0],a[1],a[2])
		var x:=Vector3(a[3],0.,a[4])
		var z:=x.cross(Vector3.UP)
		world.cam.look_at_from_position(p+z*4.4+x*2.35+Vector3.UP*1.45,p+z*1.12+Vector3.UP*.12)
		world.update_lod(true)
		for i in range(140):
			world.atmosphere(4.)
			world.update_lod()
			await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_jpg(OS.get_environment("CAFE_OUT")+"/"+c.id+".jpg",.94)
	world.free()
	quit()
