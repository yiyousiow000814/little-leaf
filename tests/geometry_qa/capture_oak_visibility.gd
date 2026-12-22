extends SceneTree
## Native test-only screenshot capture. Run only in a staged project and a new
## saveguard profile. Every pass uses the same production world painter.
const Fixture = preload("res://tests/fixtures/role_fixture.gd")
const Street = preload("res://scripts/world/street_pedestrians.gd")
const StreetArt = preload("res://scripts/world/exterior_environment.gd")
const ACTOR = "geo_qa_actor"

var game
var art
var output: String
var crop: Rect2i
var frames: Array[Dictionary] = []
var failures: Array[String] = []

func _initialize() -> void:
	run.call_deferred()

func capture(prefix: String, name: String, actor_visible: bool, oak_visible: bool) -> void:
	art.set_meta("geo_qa_hide_actor", not actor_visible)
	art.set_meta("geo_qa_hide_oak", not oak_visible)
	# Allow retained child draws to settle before collecting completed pixels.
	for frame_index in range(3):
		art.queue_redraw()
		await RenderingServer.frame_post_draw
	var image := root.get_texture().get_image()
	if not is_instance_valid(image) or image.is_empty():
		failures.append("Missing completed framebuffer: " + prefix + "/" + name)
		return
	var region := crop.intersection(Rect2i(Vector2i.ZERO, image.get_size()))
	if not region.has_area():
		failures.append("Oak crop lies outside the viewport")
		return
	var filename := prefix + "-" + name + ".png"
	if image.get_region(region).save_png(output.path_join(filename)) != OK:
		failures.append("Could not write completed screenshot: " + filename)
		return
	frames.append({
		"sample": prefix,
		"pass": name,
		"file": filename,
		"crop_origin": [region.position.x, region.position.y],
		"crop_size": [region.size.x, region.size.y],
		"viewport": [image.get_width(), image.get_height()],
		"completed_draw_frame": Engine.get_frames_drawn(),
	})

func run() -> void:
	output = OS.get_environment("GEO_QA_CAPTURE_OUTPUT")
	if output.is_empty() or not OS.get_user_data_dir().contains("saveguard") or DisplayServer.get_name() == "headless":
		printerr("Oak capture needs isolated saveguard user data, native rendering and a fresh output directory.")
		quit(2)
		return
	var source := FileAccess.get_file_as_string("res://oak_source.json")
	if source.is_empty() or DirAccess.get_files_at(output).size() > 0 or not DirAccess.dir_exists_absolute(output):
		printerr("Oak capture needs a staged source receipt and a fresh output directory.")
		quit(2)
		return

	var source_receipt = JSON.parse_string(source)
	if not source_receipt is Dictionary or source_receipt.get("capture_mode", "") not in ["isolation", "vanilla"]:
		printerr("Invalid staged source receipt.")
		quit(2)
		return
	var isolated: bool = source_receipt.capture_mode == "isolation"

	root.size = Vector2i(1360, 880)
	game = Fixture.new()
	root.add_child(game)
	game.set_process(false)
	game.paused = true
	game.model.operating_open = false
	game.model.customers.clear()
	game.editing = false
	if game.cafe_intro != null:
		game.cafe_intro.finish()
	art = game.illustration
	art.set_process(false)
	art.update_projection()
	var trees: Array = StreetArt.TREES.filter(func(tree): return tree.id == "street_oak")
	if trees.size() != 1:
		printerr("Expected one street oak")
		quit(2)
		return
	var oak: Vector2 = trees[0].ground
	game.interaction._pan_by(art.camera_safe_rect().get_center() + Vector2(0,65) - art.iso(oak.x, oak.y))
	var oak_anchor: Vector2 = art.iso(oak.x, oak.y)
	crop = Rect2i(Vector2i(oak_anchor) - Vector2i(95, 150), Vector2i(190, 190))

	var street = Street.new()
	street.walkers.clear()
	street.visible_ambient.clear()
	var actor := {"key": ACTOR, "appearance": 102, "position": oak, "heading": Vector2.UP, "speed": game.model.WALK_SPEED}
	street.walkers.append(actor)
	street.visible_ambient[ACTOR] = true
	art.street_pedestrians = street

	var cases: Array[Dictionary] = []
	for offset in [-0.6, -0.36, -0.18, 0.0, 0.18, 0.36, 0.6]:
		actor.position = oak + Vector2(offset, offset)
		var prefix := "oak-%02d" % cases.size()
		var anchor: Vector2 = art.iso(actor.position.x, actor.position.y)
		cases.append({
			"sample": prefix,
			"actor_world": [actor.position.x, actor.position.y],
			"actor_screen": [anchor.x, anchor.y],
			"tree_screen": [oak_anchor.x, oak_anchor.y],
		})
		await capture(prefix, "both", true, true)
		if isolated:
			await capture(prefix, "actor", true, false)
			await capture(prefix, "oak", false, true)
			await capture(prefix, "background", false, false)
		await capture(prefix, "both-repeat", true, true)

	art.remove_meta("geo_qa_hide_actor")
	art.remove_meta("geo_qa_hide_oak")
	var receipt := {
		"source": source_receipt,
		"engine": Engine.get_version_info().string,
		"adapter": RenderingServer.get_video_adapter_name(),
		"tree_world": [oak.x, oak.y],
		"cases": cases,
		"frames": frames,
		"failures": failures,
	}
	var file := FileAccess.open(output.path_join("oak_capture.json"), FileAccess.WRITE)
	if file == null:
		failures.append("Could not write oak capture receipt")
	else:
		file.store_string(JSON.stringify(receipt, "  "))
		file.close()
	print("GEOMETRY_OAK_CAPTURE ", JSON.stringify({"checks": cases.size(), "failures": failures}))
	for player in game.audio_players.values():
		player.stop()
		player.stream = null
	game.settings_controls.sfx_player.stop()
	game.settings_controls.sfx_player.stream = null
	for tween in get_processed_tweens():
		tween.kill()
	game.free()
	quit(0 if failures.is_empty() else 1)
