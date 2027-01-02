extends SceneTree
func _initialize():run.call_deferred()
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
	var cases=[
		["73",Vector3(8506.3,83.55,6797.9),Vector3(7.83,0,-5.25),5.85],
		["78",Vector3(8493.58,46.21,7405.69),Vector3(3.33,0,-10.79),6.85],
		["14",Vector3(25299.06,14.83,10350.03),Vector3(0,0,1),7.3]]
	for row in cases:
		var at=row[1]
		var axis=row[2].normalized()
		var flank=axis.cross(Vector3.UP)
		var span=row[3]
		var walk=w.walk
		walk.enter(at+Vector3.UP*1.7)
		w.cam.near=.047
		w.cam.fov=62.
		for i in 80:await process_frame
		var signals=w.get_node("places").signals
		for i in 4:
			var eye=at+flank*(7.5 if i<2 else -7.5)+axis*1.75+Vector3.UP*2.3
			w.cam.look_at_from_position(eye,at+Vector3.UP*1.65)
			w.sky.hour=20.
			signals.override_time=5. if i%2==0 else 23.
			w.update_lod(true)
			w.atmosphere(1.)
			for j in 24:await process_frame
			await RenderingServer.frame_post_draw
			root.get_texture().get_image().save_jpg(p+row[0]+"_night"+str(i)+".jpg",.97)
		walk.leave()
	w.queue_free()
	await process_frame
	quit()
