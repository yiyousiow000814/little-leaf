extends SceneTree
## Optional native calibration plates from the actual world and character painters.
## The generated state freezes one idle phase; movement and contacts need separate evidence.

const SOURCE_MARKER := "res://geometry_qa_disposable.txt"
const SPECIES := ["bunny", "fox", "bear"]
const CELL_ANCHORS := [Vector2(3.5, 7.5), Vector2(5.5, 5.5), Vector2(7.5, 3.5)]
const FACINGS := ["south", "east", "north", "west"]
const DIRECTIONS := [Vector2.DOWN, Vector2.RIGHT, Vector2.UP, Vector2.LEFT]
const CENTER := Vector2(680, 560)
const Openings := preload("res://scripts/gameplay/cafe_wall_openings.gd")


class GeneratedMain extends "res://scripts/main.gd":
	var save_requests := 0

	func _load_startup():
		save_writes_suppressed = true
		fresh_start = false
		MinimalStart.apply(model)
		model.tutorial_state = {"format": 1, "status": "completed", "step": 7, "baseline_served": 0}

	func _save():
		save_requests += 1
		return false


class NeutralObserver extends "res://scripts/rendering/directional_character_art.gd":
	const ANCHOR_NAMES := [
		"near_shoulder", "far_shoulder", "near_hand", "far_hand",
		"near_hip", "far_hip", "near_foot", "far_foot", "near_shoe", "far_shoe",
	]
	var actors := {}
	var hide_character_paint := false

	func draw(artist: Node2D, at: Vector2, species: int, facing_back: bool,
			walking = false, phase = 0.0, staff = false, side_profile = false,
			settings: Dictionary = {}):
		if hide_character_paint and not staff:
			return {"near_hand": Vector2.ZERO, "carry": Vector2.ZERO}
		var actual: Dictionary = super.draw(artist, at, species, facing_back, walking,
				phase, staff, side_profile, settings)
		if staff:
			return actual
		var points := {}
		for key in ANCHOR_NAMES:
			var point: Variant = actual.get(key)
			if point is Vector2 and point.is_finite():
				points[key] = [point.x, point.y]
		var mirror := float(settings.get("mirror", 1.0))
		actors[_pose_key(species, facing_back, mirror)] = {
			"near_far_anchors": points,
			"facing_back": facing_back, "mirror": mirror,
			"walking": walking, "action": str(settings.get("action", "")),
			"seat_mix": float(settings.get("seat_mix", 0)),
		}
		return actual

	func _pose_key(species: int, facing_back: bool, mirror: float) -> String:
		return "%s/%s/%s" % [species, facing_back, mirror]

	func geometry_for(species: int, heading: Vector2) -> Dictionary:
		var mirror := -1.0 if heading.x - heading.y < -.01 else 1.0
		return actors.get(_pose_key(species, heading.x + heading.y < 0.0, mirror), {})


func _initialize() -> void:
	run.call_deferred()


func run() -> void:
	var revision := OS.get_environment("GEOMETRY_QA_SOURCE_REVISION")
	var staged_revision := FileAccess.get_file_as_string(SOURCE_MARKER).strip_edges()
	var output := OS.get_environment("GEOMETRY_CALIBRATION_OUTPUT")
	if revision.length() != 40 or not revision.is_valid_hex_number(false) or staged_revision != revision:
		push_error("Neutral calibration requires a revision-stamped disposable project")
		quit(2)
		return
	if DisplayServer.get_name() == "headless" or not "saveguard" in OS.get_user_data_dir() or output.is_empty():
		push_error("Neutral calibration requires a native display, isolated saveguard and output directory")
		quit(2)
		return
	if not DirAccess.dir_exists_absolute(output) or not DirAccess.get_files_at(output).is_empty():
		push_error("Neutral calibration output must be an existing empty directory")
		quit(2)
		return

	seed(472)
	root.size = Vector2i(1360, 880)
	var game := GeneratedMain.new()
	root.add_child(game)
	game.set_process(false)
	game.illustration.set_process(false)
	game.cafe_intro.active = false
	game.paused = false
	game.editing = false
	game.wall_detail = false
	game.model.operating_open = true
	game.model._spawn_customer()
	if game.model.customers.is_empty():
		push_error("Generated cafe could not create the neutral guest template")
		quit(1)
		return
	var template: Dictionary = game.model.customers[0].duplicate(true)
	game.model.outside_queue.clear()
	game.staff_states.clear()
	# Preserve the cafe background but isolate the generated lineup from outside
	# actors that share a species and facing in the same real painter.
	game.illustration.street_pedestrians.walkers.clear()
	game.illustration.street_pedestrians.departures.clear()
	game.illustration.street_pedestrians.visible_ambient.clear()
	game.illustration.bus_stop_pedestrians.actors.clear()
	var observer := NeutralObserver.new()
	game.illustration.directional_character = observer
	# Calibration toggles the real directional painter without changing the
	# actor roster or its world-side effect draws. Use the direct draw path.
	game.illustration.use_native_object_nodes = false

	var frames: Array[Dictionary] = []
	var controls: Array[Dictionary] = []
	for level in ["play", "review"]:
		observer.actors.clear()
		var requested_zoom := 1.0 if level == "play" else 2.2
		game.illustration.zoom = requested_zoom
		game.illustration.pan_offset = Vector2.ZERO
		game.illustration.update_projection(false)
		game.illustration.pan_offset += CENTER - game.illustration.iso(CELL_ANCHORS[1].x, CELL_ANCHORS[1].y)
		game.illustration.update_projection(false)
		if level == "review":
			game.model.customers.clear()
			for repeat in range(2):
				if not await _redraw(game):
					quit(1)
					return
				var control := _save_measurement(game, output, "review-empty-%s.png" % repeat)
				if control.is_empty():
					quit(1)
					return
				controls.append(control)
		for facing in range(FACINGS.size()):
			var modes := [-1] if level == "play" else [-1, 0, 1, 2]
			for single_species in modes:
				var actors: Array[Dictionary] = []
				game.model.customers.clear()
				game.illustration.character_facings.clear()
				var selected: Array = range(SPECIES.size()) if single_species == -1 else [single_species]
				for index in selected:
					var cell: Vector2 = CELL_ANCHORS[index] if single_species == -1 else CELL_ANCHORS[1]
					game.model.customers.append(_guest(template, index, cell, DIRECTIONS[facing]))
				var label := "lineup" if single_species == -1 else str(SPECIES[single_species])
				var filename := "%s-%s-%s.png" % [level, FACINGS[facing], label]
				if not await _redraw(game):
					quit(1)
					return
				for index in selected:
					var cell: Vector2 = CELL_ANCHORS[index] if single_species == -1 else CELL_ANCHORS[1]
					var anchor: Vector2 = game.illustration.iso(cell.x, cell.y)
					var geometry := observer.geometry_for(index, DIRECTIONS[facing])
					if geometry.is_empty():
						push_error("No live neutral species %s in %s" % [SPECIES[index], filename])
						quit(1)
						return
					actors.append({
						"species": SPECIES[index], "anchor_tiles": _pair(cell), "anchor_pixels": _pair(anchor),
						"geometry": geometry,
					})
				var image := root.get_texture().get_image()
				var path := output.path_join(filename)
				if not is_instance_valid(image) or image.is_empty() or image.save_png(path) != OK:
					push_error("Could not capture completed native frame %s" % filename)
					quit(1)
					return
				var measured: Dictionary = {}
				var measured_repeat: Dictionary = {}
				var hidden_controls: Array[Dictionary] = []
				if single_species != -1 and level == "review":
					measured = _save_measurement(game, output, filename.get_basename() + "-measurement.png")
					if not await _redraw(game):
						quit(1)
						return
					measured_repeat = _save_measurement(game, output, filename.get_basename() + "-repeat.png")
					if measured.is_empty() or measured_repeat.is_empty():
						quit(1)
						return
					observer.hide_character_paint = true
					for hidden_index in range(2):
						if not await _redraw(game):
							quit(1)
							return
						var hidden_file := "%s-body-hidden-%s.png" % [filename.get_basename(), hidden_index]
						var hidden := _save_measurement(game, output, hidden_file)
						if hidden.is_empty():
							quit(1)
							return
						hidden_controls.append(hidden)
					observer.hide_character_paint = false
				frames.append({
					"file": filename, "sha256": FileAccess.get_sha256(path), "zoom_review_level": level,
					"facing": FACINGS[facing], "heading": _pair(DIRECTIONS[facing]), "actors": actors,
					"screen_origin": _pair(game.illustration.origin), "pan": _pair(game.illustration.pan_offset),
					"zoom": game.illustration.zoom, "ui_scale": game.illustration.ui_scale,
					"completed_draw_frame": measured.get("completed_draw_frame", Engine.get_frames_drawn()),
					"measurement": measured, "measurement_repeat": measured_repeat, "body_hidden_controls": hidden_controls,
				})
	if game.save_requests != 0:
		push_error("Neutral calibration requested a player save")
		quit(1)
		return
	var report := {
		"schema_version": 2, "source_revision": revision,
		"fixture_sha256": FileAccess.get_sha256("res://tests/geometry_qa/capture_neutral_calibration.gd"),
		"engine": Engine.get_version_info().get("string"), "display": DisplayServer.get_name(),
		"adapter": RenderingServer.get_video_adapter_name(), "viewport": [root.size.x, root.size.y],
		"wall_detail": false, "generated_idle": true, "seed": 472, "player_save_used": false,
		"save_requests": game.save_requests, "frames": frames, "review_controls": controls,
		"measurement_scope": "native directional painter delta with the actor left in scene",
	}
	var manifest := FileAccess.open(output.path_join("neutral.json"), FileAccess.WRITE)
	if manifest == null:
		push_error("Could not write native neutral calibration receipt")
		quit(1)
		return
	manifest.store_string(JSON.stringify(report, "  "))
	manifest.close()
	print("GEOMETRY_QA_NEUTRAL_CALIBRATION ", JSON.stringify(report))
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
	quit()


func _guest(template: Dictionary, index: int, cell: Vector2, heading: Vector2) -> Dictionary:
	var guest := template.duplicate(true)
	guest.merge({
		"id": 300 + index, "x": cell.x, "z": cell.y, "heading": heading,
		"phase": "checkout_wait", "mobility": {}, "route": [], "route_index": 0,
		"elapsed": 0.0, "seated": false, "admitted": true, "waiting": false,
		"dismounting": false, "checkout_register_id": -1,
	}, true)
	return guest


func _redraw(game) -> bool:
	await process_frame
	var request_process := Engine.get_process_frames()
	var request_draw := Engine.get_frames_drawn()
	for retry in range(4):
		for owner in game.illustration.native_object_nodes.values():
			owner.queue_redraw()
		game.illustration.queue_redraw()
		await RenderingServer.frame_post_draw
		if Engine.get_frames_drawn() > request_draw and Engine.get_process_frames() > request_process:
			return true
		await process_frame
	push_error("No later completed native calibration frame")
	return false


func _save_measurement(game, output: String, filename: String) -> Dictionary:
	var art = game.illustration
	var anchor: Vector2 = art.iso(CELL_ANCHORS[1].x, CELL_ANCHORS[1].y)
	var floor_step: Vector2 = art.tile
	var scale := float(art.ui_scale) * float(art.zoom)
	# One cell on either side and a door-height upright observation span.
	# Edge-touching pixels are unresolved rather than clipped into a pass.
	var first := Vector2i((anchor - Vector2(floor_step.x * 2.0, (Openings.DOOR_TOP + 19.5) * scale)).floor())
	var last := Vector2i((anchor + Vector2(floor_step.x * 2.0, floor_step.y * 2.0)).ceil())
	var crop := Rect2i(first, last - first)
	var image := root.get_texture().get_image()
	if not is_instance_valid(image) or not Rect2i(Vector2i.ZERO, image.get_size()).encloses(crop):
		push_error("Neutral measurement crop is outside the completed viewport")
		return {}
	var path := output.path_join(filename)
	if image.get_region(crop).save_png(path) != OK:
		push_error("Could not save neutral measurement crop %s" % filename)
		return {}
	return {
		"file": filename, "sha256": FileAccess.get_sha256(path),
		"origin_px": [first.x, first.y], "size_px": [crop.size.x, crop.size.y],
		"anchor_pixels": _pair(anchor), "art_to_screen": scale,
		"completed_draw_frame": Engine.get_frames_drawn(),
	}


func _pair(point: Vector2) -> Array[float]:
	return [point.x, point.y]
