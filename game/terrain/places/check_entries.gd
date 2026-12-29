extends SceneTree
# QA for the actual world entrance stream. No new camera or lights.
func _initialize():
	run.call_deferred()

func run():
	var scene = load("res://terrain/world.tscn").instantiate()
	root.add_child(scene)
	scene.set_process(false)
	var stream = scene.get_node("places")
	var dir := OS.get_environment("CAFE_OUT")
	var cases = [["snow","8138"],["maple","5993"],["leaf","2420"],["crane","2416"],["crane","209"],["oldcity","3391"],["sail","2032"],["sheaves","16624"],["star","10404"]]
	for row in cases:
		var fp = FileAccess.open("res://terrain/places/entries/"+row[0]+".bin",FileAccess.READ)
		var index = JSON.parse_string(fp.get_buffer(fp.get_32()).get_string_from_utf8())
		var p = index[0].filter(func(v):return v[0]==row[1])[0]
		var center = Vector3(p[1],p[2],p[3])
		var normal = Vector3(-p[5],0,p[4])
		for i in [0,1,2]:
			var eye = center+normal*[3.54,2.25,.35][i]+Vector3.UP*1.58
			scene.cam.look_at_from_position(eye,center+Vector3.UP*1.32-normal*1.45)
			scene.cam.near=.075
			scene.cam.fov=63.
			scene.update_lod(true)
			for k in 180:
				await RenderingServer.frame_post_draw
				if k>30 and k%12==0 and stream.active.size()==stream.wanted.size():break
			stream.entries.tick(eye,1.)
			for k in 3:await RenderingServer.frame_post_draw
			if row[0]!="star" and not stream.can_pass(center):
				push_error("Expected hinged or sliding gate missing: "+str(row))
				quit(1)
				return
			print("Entry ",row,i," movable=",stream.can_pass(center))
			var name = row[0]+row[1]+str(i)+".jpg"
			root.get_texture().get_image().save_jpg(dir.path_join(name),.954)
	scene.queue_free()
	await process_frame
	await process_frame
	quit()
