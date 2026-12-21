extends SceneTree
## #522. Compare the road join with adjacent asphalt in the same completed frame.
const Fixture = preload("res://tests/fixtures/role_fixture.gd")
const Exterior = preload("res://scripts/world/exterior_environment.gd")

func _initialize():
	run.call_deferred()

func run():
	var output := OS.get_environment("GEO_QA_CAPTURE_OUTPUT")
	var revision := OS.get_environment("GEOMETRY_QA_SOURCE_REVISION")
	if (DisplayServer.get_name() == "headless" or not OS.get_user_data_dir().contains("saveguard")
			or revision.length() != 40 or not revision.is_valid_hex_number(false)
			or FileAccess.get_file_as_string("res://geometry_qa_disposable.txt").strip_edges() != revision
			or output.is_empty() or not DirAccess.dir_exists_absolute(output) or DirAccess.get_files_at(output).size()):
		quit(2)
		return
	root.size = Vector2i(1360, 880)
	# The starter terrain is prepacked. The diagnostic source mutation
	# must also exercise the live ground painter, never the old pack.
	if OS.get_environment("GEO_QA_TURNOUT_LIVE") == "1":
		ProjectSettings.set_setting("little_leaf/render/terrain_sha256", "")
	var game = Fixture.new()
	root.add_child(game)
	game.set_process(false)
	game.paused = true
	game.model.operating_open = false
	game.model.customers.clear()
	game.editing = false
	if game.cafe_intro != null:
		game.cafe_intro.finish()
	var art = game.illustration
	art.set_process(false)
	art.update_projection()
	var center: Vector2 = art.camera_safe_rect().get_center()
	game.interaction._pan_by(center - art.iso(Exterior.ROAD_LEFT, 8.1))
	var rows := []
	for steps in [0, 3]:
		for step in steps:
			game.interaction._zoom_step_at(center, -1.0)
		for frame in 3:
			art.queue_redraw()
			await RenderingServer.frame_post_draw
		var image := root.get_texture().get_image()
		var crop := Rect2i(Vector2i(art.iso(Exterior.ROAD_LEFT, 8.1)) - Vector2i(380, 225), Vector2i(760, 450))
		if not Rect2i(Vector2i.ZERO, image.get_size()).encloses(crop):
			quit(3)
			return
		var filename := "turnout-%d.png" % steps
		if image.get_region(crop).save_png(output.path_join(filename)) != OK:
			quit(4)
			return
		var endpoints := []
		for z in [Exterior.STOP_PAD.position.y, Exterior.STOP_PAD.end.y]:
			var point: Vector2 = art.iso(Exterior.ROAD_LEFT, z) - Vector2(crop.position)
			endpoints.append([point.x, point.y])
		rows.append({"steps": steps, "zoom": art.zoom, "unit": art.ui_scale, "join": endpoints,
			"file": filename, "crop": [crop.position.x, crop.position.y], "frame": Engine.get_frames_drawn()})
	for player in game.audio_players.values():
		player.stop()
		player.stream = null
	game.settings_controls.sfx_player.stop()
	game.settings_controls.sfx_player.stream = null
	for tween in get_processed_tweens():
		tween.kill()
	game.queue_free()
	await process_frame
	await process_frame
	print("GEOMETRY_TURNOUT ", JSON.stringify({"source_revision": revision, "samples": rows,
		"display": DisplayServer.get_name(), "adapter": RenderingServer.get_video_adapter_name(),
		"viewport": [root.size.x, root.size.y], "engine": Engine.get_version_info().string}))
	quit(0)
