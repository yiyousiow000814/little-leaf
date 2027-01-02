extends SceneTree
func _initialize():run.call_deferred()
const AT=Vector3(13654.78,84.692,7727.98)
func run():
	var p=OS.get_cmdline_user_args()[0]
	if FileAccess.file_exists(p+".zip"):
		if not ProjectSettings.load_resource_pack(p+".zip",true):quit(2);return
	var w=load("res://terrain/world.tscn").instantiate()
	w.manual=true
	root.add_child(w)
	w.set_process(false)
	w.sky.rate=0.
	w.sky.hour=15.
	root.get_node("Quality").use_preset("high",false)
	w.cam.fov=62.
	w.cam.near=.047
	var views=[Vector3(2,6,1),Vector3(5,3,-6),Vector3(1,1.65,-5)]
	for i in views.size():
		w.cam.look_at_from_position(AT+views[i],AT)
		w.walk.foot=w.cam.position-Vector3.UP*1.7
		w.update_lod(true)
		w.atmosphere(1.)
		for j in (145 if i==0 else 32):await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_jpg(p+str(i)+".jpg",.97)
		if i!=2:continue
		for node in w.get_node("places").find_children("*","Node3D",true,false):
			if node.has_meta("fleet_model") and node.global_position.distance_to(AT)<80:
				print("model ",node.get_meta("fleet_model")," ",node.global_transform)
		var test=w.walk
		test.enter(AT+Vector3.UP)
		var at=AT
		at.y=test.ground(at-Vector3.UP*.45)
		print("floor ",at)
		for axis in [Vector3.RIGHT,Vector3.BACK]:
			test.foot=at-axis*.6
			test.foot.y=test.ground(test.foot)
			var n=0
			for k in 30:
				if not test.advance(axis*.04):break
				n+=1
			print("steps ",axis," ",n," ",test.foot)
		test.leave()
	w.queue_free()
	await process_frame
	quit()
