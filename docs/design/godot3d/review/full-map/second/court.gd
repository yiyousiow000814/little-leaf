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
	var views=[[Vector3(6748.8,27.7,1207.6),Vector3(6751,25.9,1200)],[Vector3(6766,26.56,1191),Vector3(6779,25.6,1196)],[Vector3(6761,37,1205),Vector3(6768,25,1196)]]
	for i in views.size():
		w.cam.look_at_from_position(views[i][0],views[i][1])
		w.walk.foot=w.cam.position-Vector3.UP*1.7
		w.update_lod(true)
		w.atmosphere(1.)
		for j in (115 if i==0 else 28):await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_jpg(p+str(i)+".jpg",.96)
	w.queue_free()
	await process_frame
	quit()
