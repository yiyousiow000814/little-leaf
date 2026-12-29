extends SceneTree
func _initialize():call_deferred("run")
func run():
	var game=load("res://terrain/world.tscn").instantiate()
	root.add_child(game)
	game.set_process(false)
	var out=OS.get_environment("CAFE_OUT")
	for row in JSON.parse_string(FileAccess.get_file_as_string("res://terrain/terraces/site.json")):
		var c=Vector3(row[1],row[2]-2.,row[3])
		var u=Vector3(row[4],0,row[5])
		game.cam.look_at_from_position(c+u*19.+Vector3.UP*5.+u.cross(Vector3.UP)*7.,c)
		game.cam.near=.18
		game.cam.fov=55.
		game.update_lod(true)
		for k in 230:
			await RenderingServer.frame_post_draw
			var places=game.get_node("places")
			if k>14 and k%6==0 and places.active.size()==places.wanted.size():break
		print(row[0])
		root.get_texture().get_image().save_jpg(out.path_join(str(int(row[0]))+".jpg"),.93)
	game.queue_free()
	await process_frame
	quit()
