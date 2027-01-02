extends SceneTree
## Run one process per --quality=... for texture parity, with CAFE_OUT set.
## Use --resolution 1920x1080 --disable-vsync. --switch-film records separately.
const SHOTS := {
	"coast": [Vector3(6442.1, 1.82, 11426.3), Vector3(1, .06, -.22), 14.0],
	"sakura": [Vector3(21379.2, 1.76, 12793.2), Vector3(-.12, .08, -1), 14.0],
	"maple": [Vector3(24769, 64, 6530), Vector3(.26, -.46, 1), 14.0],
	"star": [Vector3(25405, 2.12, 10359), Vector3(.44, .18, -1), 21.5],
	"forest": [Vector3(3168, 3.5, 3800), Vector3(.16, .02, -1), 14.0],
}
const PRESETS := ["low", "medium", "high", "best"]
const FRAMES := 240
const SIZE := Vector2i(1920, 1080)
var world
var quality
var folder := OS.get_environment("CAFE_OUT")
var preset := "old"
var failures := 0

func _initialize():
	call_deferred("run")

func ready_at(name: String) -> bool:
	var shot: Array = SHOTS[name]
	var pos: Vector3 = shot[0]
	world.sky.hour = shot[2]
	world.cam.position = pos + Vector3.UP * world.height_at(pos.x, pos.z, true)
	world.cam.basis = Basis.looking_at(shot[1], Vector3.UP)
	world.update_lod(true)
	world.cam.position.y = pos.y + world.height_at(pos.x, pos.z, true)
	var places = world.get_node("places")
	var complete := false
	for i in 720:
		world.atmosphere(4.)
		world.update_lod()
		await process_frame
		if i % 15 == 14:
			places.focus(world.cam.position)
			if i >= 89 and places.active.size() >= places.wanted.size() and world.cover.tufts.settled():
				complete = true
				break
	for i in 18:
		await RenderingServer.frame_post_draw
	print("Ready ", name, " ", world.cam.position, " ", places.active.size(), "/", places.wanted.size(), " loaded=", complete)
	return complete

func sample(name: String):
	var loaded: bool = await ready_at(name)
	var deltas := PackedInt64Array()
	var focused := true
	var started := Time.get_ticks_usec()
	var previous := started
	for frame in FRAMES:
		world.atmosphere(4. + (previous - started) / 1000000.)
		world.update_lod()
		await RenderingServer.frame_post_draw
		var now := Time.get_ticks_usec()
		deltas.append(now - previous)
		previous = now
		focused = focused and DisplayServer.window_is_focused()
	var sorted := deltas.duplicate()
	sorted.sort()
	var late := [0, 0, 0, 0]
	for delta in sorted:
		for i in 4:
			if delta > [16667, 33333, 50000, 100000][i]:
				late[i] += 1
	var result := {
		"location": name, "preset": preset, "loaded": loaded, "focused": focused,
		"gpu": RenderingServer.get_video_adapter_name(),
		"engine": Engine.get_version_info().string,
		"renderer": RenderingServer.get_current_rendering_method(),
		"window": str(root.size), "scale": root.scaling_3d_scale,
		"msaa": root.msaa_3d, "taa": root.use_taa,
		"vsync": DisplayServer.window_get_vsync_mode(), "cap": Engine.max_fps,
		"eye": str(world.cam.position), "hour": world.sky.hour,
		"frames": FRAMES, "fps": FRAMES * 1000000. / (previous - started),
		"p95_ms": sorted[ceili(FRAMES * .95) - 1] * .001,
		"p99_ms": sorted[ceili(FRAMES * .99) - 1] * .001,
		"max_ms": sorted[-1] * .001, "over_16_33_50_100_ms": late,
		"primitives": RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME),
		"draws": RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME),
		"vram_bytes": RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED),
	}
	print(JSON.stringify(result))
	result.frame_us = deltas
	var stem := folder.path_join(name)
	var file := FileAccess.open(stem + ".json", FileAccess.WRITE)
	file.store_line(JSON.stringify(result))
	file.close()
	# Freeze the wind clock for the reference image; no readback in timed frames.
	world.atmosphere(4.)
	for i in 8:
		await RenderingServer.frame_post_draw
	var image: Image = root.get_texture().get_image()
	if image.get_size() != SIZE or image.save_png(stem + ".png") != OK or not loaded:
		failures += 1

func menu_shots():
	var menu = root.get_node("QualityMenu")
	var prefs = menu.preferences()
	for lang in ["zh_CN", "en"]:
		TranslationServer.set_locale(lang)
		menu.open(prefs)
		for j in 5:await RenderingServer.frame_post_draw
		var page = menu.page
		if not paused or not menu.is_open() or page.size.x>root.size.x:failures+=1
		if root.get_texture().get_image().save_png(folder.path_join(lang+".png")) != OK:failures+=1
		page.close_button.pressed.emit()
		await process_frame
		if paused or menu.is_open():failures+=1

func film():
	if not await ready_at("sakura"):
		failures += 1
		return
	await menu_shots()
	var eye: Vector3 = world.cam.position
	for i in 360:
		if i % 90 == 0:
			var id: String = PRESETS[i / 90]
			quality.use_preset(id, false)
			print("Frame ", i, " ", quality.preset())
		var point=eye+Vector3.FORWARD*(i/30.)
		point.y=world.height_at(point.x,point.z,true)+1.76
		world.cam.position=point
		world.atmosphere(4. + i / 30.)
		world.update_lod()
		await RenderingServer.frame_post_draw
		var image := root.get_texture().get_image()
		if image.save_jpg(folder.path_join("%04d.jpg" % i), .98) != OK:
			failures += 1
			break

func run():
	quality = root.get_node_or_null("Quality")
	if quality:
		preset = quality.preset()
	var recording := OS.get_cmdline_user_args().has("--switch-film")
	if recording and not quality:
		quit(1)
		return
	if folder.is_empty() or DisplayServer.get_name() == "headless" or root.size != SIZE:
		push_error("Set CAFE_OUT, use GPU and --resolution 1920x1080. Got " + str(root.size))
		quit(1)
		return
	folder = folder.path_join("switch" if recording else preset)
	DirAccess.make_dir_recursive_absolute(folder)
	Engine.max_fps = 0
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	seed(765)
	world = load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.set_process(false)
	world.manual = true
	world.cam.near = .047
	world.cam.fov = 67.
	world.sky.rate = 0.
	if recording:
		await film()
	else:
		for key in SHOTS:
			await sample(key)
	world.queue_free()
	for i in 5:
		await process_frame
	quit(0 if failures == 0 else 1)
