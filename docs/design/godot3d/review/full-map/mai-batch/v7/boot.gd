extends SceneTree
var w
var dst
var t=0.
var step=0
func _initialize():
	dst=OS.get_cmdline_user_args()[0]
	run.call_deferred()
func mark(label):
	var stats=[Time.get_ticks_usec(),RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED),RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TEXTURE_MEM_USED),RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_BUFFER_MEM_USED)]
	print("BOOT ",label," ",stats)
func frame():
	t+=root.get_process_delta_time()
	w.update_lod()
	w.atmosphere(t)
func run():
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps=0
	print("DEVICE ",RenderingServer.get_video_adapter_name()," ",root.size)
	mark("engine")
	w=load("res://terrain/world.tscn").instantiate()
	root.add_child(w)
	w.manual=true
	w.set_process(false)
	w.sky.hour=16.
	w.sky.rate=0.
	w.cam.near=.05
	w.cam.fov=60.
	w.cam.look_at_from_position(Vector3(7405.52,73.2,8587.52),Vector3(7405.91,72.9,8596.29))
	w.update_lod(true)
	process_frame.connect(frame)
	await RenderingServer.frame_post_draw
	mark("first_draw")
	var p=w.get_node("places")
	var stable=0
	for j in 1500:
		await process_frame
		var ready=true
		for cell in p.wanted:
			if not p.active.has(cell):ready=false;break
		stable=stable+1 if ready else 0
		if stable>=18:break
	if stable<18:push_error("not ready");quit(2);return
	await RenderingServer.frame_post_draw
	mark("settled")
	var start=Time.get_ticks_usec()
	var last=start
	var raw=PackedInt32Array()
	while last-start<5000000:
		await RenderingServer.frame_post_draw
		var now=Time.get_ticks_usec()
		raw.append(now-last)
		last=now
	mark("plus5")
	var log=FileAccess.open(dst+"/post.us",FileAccess.WRITE)
	log.store_buffer(raw.to_byte_array())
	log.close()
	process_frame.disconnect(frame)
	w.queue_free()
	for j in 4:await process_frame
	quit()