extends SceneTree

# Game captures from the actual world, including other streams at this revision.
func _initialize():
	test.call_deferred()

func test():
	var folder=OS.get_environment("CAFE_OUT")
	var world=load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.set_process(false)
	var camera=world.cam
	var zone=world.get_node("meadows")
	var shots={"wheat":Vector2(15442,10979),"tea":Vector2(11496,8744),"apple":Vector2(15259,10105),"water":Vector2(11214,7350),"green":Vector2(15489,11216),"wheat_eye":Vector2(15442,10979),"tea_eye":Vector2(11496,8744),"fence":Vector2(13741,6701)}
	for key in shots:
		var pt=shots[key]
		var base=Vector3(pt.x,world.height_at(pt.x,pt.y),pt.y)
		var eye=base+Vector3(12.,9.,20.)
		eye.y=maxf(eye.y,world.height_at(eye.x,eye.z)+5.)
		if key=="fence":eye=base+Vector3(1.,3.,4.)
		if key=="water":eye=base+Vector3(1.75,9.,4.)
		if key.ends_with("_eye"):
			eye=base+Vector3(-3.,0.,6.)
			eye.y=world.height_at(eye.x,eye.z)+2.1
			base.y+=1.56
		camera.fov=58.
		camera.near=.1
		camera.look_at_from_position(eye,base)
		world.update_lod(true)
		if not zone.active.size():push_error(key)
		for j in 8:await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_jpg(folder+"/world-"+key+".jpg",.94)
		print(key," pages ",zone.active.size()," center ",base)
	world.queue_free()
	await process_frame
	await process_frame
	quit()
