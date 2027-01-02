extends SceneTree
func _initialize():call_deferred("run")
func run():
	var world=load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.set_process(false)
	world.manual=true
	world.cam.near=.047
	world.cam.fov=67.
	var poses:=[
		[Vector3(10168,100,10204),Vector3(10194,85,10203)],
		[Vector3(10176,92,10196),Vector3(10186,89,10190)],
		[Vector3(10176,90,10212),Vector3(10185,87,10219)],
		[Vector3(10190,88.5,10215.5),Vector3(10192,88,10210)],
		[Vector3(10188,90,10193),Vector3(10177.7,87.5,10195)],
		[Vector3(10188,88.5,10214),Vector3(10175.7,86,10213)],
		[Vector3(10212,96,10183),Vector3(10207,91,10190)],
		[Vector3(10217,94,10214),Vector3(10213,89,10220)],
	]
	var j:=0
	for pair in poses:
		world.cam.look_at_from_position(pair[0],pair[1])
		world.update_lod(true)
		for i in range(80 if j==0 else 20):
			world.atmosphere(4.)
			world.update_lod()
			await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_jpg(OS.get_environment("CAFE_OUT")+"/"+str(j)+".jpg",.94)
		j+=1
	world.free()
	quit()
