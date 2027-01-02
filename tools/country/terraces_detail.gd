extends SceneTree
func _initialize():call_deferred("run")
func run():
	var game=load('res://terrain/world.tscn').instantiate()
	root.add_child(game)
	game.set_process(false)
	var out=OS.get_environment('CAFE_OUT')
	for row in JSON.parse_string(FileAccess.get_file_as_string("res://terrain/terraces/site.json")):
		var id=int(row[0])
		if id not in [11219,11495,2301]:continue
		var q=Vector3(row[1],row[2],row[3])
		var z=Vector3(row[4],0,row[5])
		var frame=Transform3D(Basis(Vector3.UP.cross(z),Vector3.UP,z),q)
		var shots={
			11219:[[Vector3(13,19,-1),Vector3(10,-4,-4)],[Vector3(25,-1,-3),Vector3(10,-4,-4)],[Vector3(16,-2,6),Vector3(10,-4,-4)]],
			11495:[[Vector3(4,14,4),Vector3(1,-3,3)],[Vector3(6,-1,9),Vector3(6,-4,3)],[Vector3(-2,0,11),Vector3(5,-4.5,4)]],
			2301:[[Vector3(2,2.8,8),Vector3(0,-1.8,0)],[Vector3(1,1,6),Vector3(0,-2,0)],[Vector3(7,9,17),Vector3(0,-2,0)]]
		}
		for k in 3:
			var shot=shots[id][k]
			game.cam.look_at_from_position(frame*shot[0],frame*shot[1])
			game.cam.fov=65.
			game.cam.near=.1
			game.update_lod(true)
			for t in 240:
				await RenderingServer.frame_post_draw
				var places=game.get_node('places')
				if t>15 and t%8==0 and places.active.size()==places.wanted.size():break
			var key=str(id)+'-'+str(k)
			print(key)
			root.get_texture().get_image().save_jpg(out.path_join(key+'.jpg'),.94)
	game.queue_free()
	await process_frame
	quit()
