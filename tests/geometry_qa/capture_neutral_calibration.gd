extends SceneTree
## Optional native calibration plates from the actual world and character painters.
## The generated state freezes one idle phase; movement and contacts need separate evidence.

const SOURCE_MARKER := "res://geometry_qa_disposable.txt"
const SPECIES := ["bunny", "fox", "bear"]
const CELL_ANCHORS := [Vector2(3.5, 7.5), Vector2(5.5, 5.5), Vector2(7.5, 3.5)]
const FACINGS := ["south", "east", "north", "west"]
const DIRECTIONS := [Vector2.DOWN, Vector2.RIGHT, Vector2.UP, Vector2.LEFT]
const CENTER := Vector2(680, 560)
const Fit = preload("res://tests/geometry_qa/capture_fit_calibration.gd")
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
	await _dispose_game(game)
	# The next native process reads these isolated v17 snapshots with a cold Model.
	for held in [false, true]:
		seed(540)
		var pickup := Fit.PickupGame.new()
		var valid := await _store_pickup(pickup, output, revision, held)
		await _dispose_game(pickup)
		if not valid:
			push_error("Could not capture Store and Apply during pickup (held=%s)" % held)
			quit(1)
			return
	# Run the separate short-landscape observation only after the neutral plates are complete.
	if not await _shop_review(output, revision):
		push_error("Could not verify the short-landscape Shop")
		quit(1)
		return
	if not await _rail_review(output, revision):
		push_error("Could not capture the single-category rail")
		quit(1)
		return
	if not await _purchase_review(output, revision):
		push_error("Could not capture the Shop purchase preview")
		quit(1)
		return

	root.size = Vector2i(1360, 880)
	await process_frame
	seed(472)
	var preview := GeneratedMain.new()
	var aligned: bool = await _panned_wall(preview, output, revision)
	await _dispose_game(preview)
	if not aligned:
		push_error("Could not verify the panned wall preview")
		quit(1)
		return
	seed(472)
	var diner := GeneratedMain.new()
	var captured: bool = await _abandonment_review(diner, output, revision)
	await _dispose_game(diner)
	if not captured:
		push_error("Could not capture the unpaid departure")
		quit(1)
		return
	seed(472)
	var queue_cafe := GeneratedMain.new()
	captured = await _passage_review(queue_cafe, output, revision)
	await _dispose_game(queue_cafe)
	if not captured:
		push_error("Could not capture the obstructed arrival")
		quit(1)
		return
	seed(620)
	var builder := GeneratedMain.new()
	captured = await _wall_stroke_review(builder, output, revision)
	await _dispose_game(builder)
	if not captured:
		push_error("Could not verify a wall stroke across a working cleaner")
		quit(1)
		return
	seed(611)
	var payer := GeneratedMain.new()
	captured = await _departure_review(payer, output, revision)
	await _dispose_game(payer)
	if not captured:
		push_error("Could not verify a paid guest walking around a newly placed Plant")
		quit(1)
		return
	seed(611)
	var checkout := GeneratedMain.new()
	captured = await _register_turn_review(checkout, output, revision)
	await _dispose_game(checkout)
	if not captured:
		push_error("Could not verify payment after a paused register turn")
		quit(1)
		return
	quit()


func _dispose_game(game) -> void:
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


# Native Shop checks use viewport input, not UI handlers or account data.
const SHOP_SIZE := Vector2i(844, 390)
var _shop_steps: Array[Dictionary] = []
var _shop_frames: Array[Dictionary] = []


func _shop_input(game, name: String, target) -> bool:
	var point := Vector2.ZERO
	if target is Control:
		var rect: Rect2 = target.get_global_rect()
		if (not target.is_visible_in_tree() or rect.size.x < 44 or rect.size.y < 44
				or not Rect2(Vector2.ZERO, Vector2(SHOP_SIZE)).encloses(rect)):
			push_error("Unreachable Shop target: %s" % name)
			return false
		point = rect.get_center()
	elif target is Vector2:
		point = target
	else:
		return false
	await _tap(game, point)
	_shop_steps.append({"input": name, "point": _pair(point), "category": game.catalog_category,
		"mode": game.catalog_mode, "coins": game.model.coins, "selection": game.selected_id,
		"preview": game.selected_kind, "owned": game.selected_stored_id,
		"stored": game.model.stored_ids("plant").duplicate()})
	return true


func _tap(game, point: Vector2) -> void:
	var motion := InputEventMouseMotion.new()
	motion.position = point
	motion.global_position = point
	root.push_input(motion, true)
	for pressed in [true, false]:
		var button := InputEventMouseButton.new()
		button.position = point
		button.global_position = point
		button.button_index = MOUSE_BUTTON_LEFT
		button.pressed = pressed
		root.push_input(button, true)
		await process_frame
	game._update_ui()
	game.illustration.update_projection()
	await create_timer(0.3).timeout
	for frame in 5:
		await process_frame


func _shop_key(game, code: Key, expected: Control, backwards := false) -> bool:
	for pressed in [true, false]:
		var key := InputEventKey.new()
		key.keycode = code
		key.pressed = pressed
		key.shift_pressed = backwards
		root.push_input(key, true)
		await process_frame
	game._update_ui()
	for frame in 5:
		await process_frame
	_shop_steps.append({"key": OS.get_keycode_string(code), "shift": backwards, "focus": str(expected.get_path())})
	return expected.is_visible_in_tree() and expected.has_focus()


func _shop_frame(game, folder: String, name: String, items := []) -> bool:
	if not await _redraw(game):
		return false
	var window := DisplayServer.window_get_size(root.get_window_id())
	var viewport := root.get_visible_rect().size
	if window != SHOP_SIZE or root.size != SHOP_SIZE or viewport != Vector2(SHOP_SIZE) or game.compact_ui.viewport_too_small:
		return false
	var cards := {}
	var shelf: Rect2 = game.catalog_scroll.get_global_rect()
	for kind in items:
		var card: Control = game.catalog_cards[kind]
		var bounds := card.get_global_rect()
		if not card.is_visible_in_tree() or not shelf.encloses(bounds) or not root.get_visible_rect().encloses(bounds):
			return false
		cards[kind] = [_pair(bounds.position), _pair(bounds.size)]
	var path := folder.path_join(name + ".png")
	var image := root.get_texture().get_image()
	if not is_instance_valid(image) or image.get_size() != SHOP_SIZE or image.save_png(path) != OK:
		return false
	_shop_frames.append({"file": path.get_file(), "sha256": FileAccess.get_sha256(path),
		"draw": Engine.get_frames_drawn(), "after_input": _shop_steps.size(), "cards": cards,
		"window": [window.x, window.y], "viewport": _pair(viewport), "coins": game.model.coins,
		"tray_height": game.compact_ui.shop_ui.background.size.y,
		"safe_height": game.illustration.camera_safe_rect().size.y})
	return true


func _shop_floor(game, name: String) -> bool:
	var art = game.illustration
	art.update_projection()
	game.interaction._pan_by(art.camera_safe_rect().get_center() - art.iso(3.5, 6.5))
	var point: Vector2 = art.iso(3.5, 6.5)
	if game._floor_cell(point) != Vector2i(3, 6) or not game.interaction._point_in_view(point) or game.interaction._over_ui(point):
		return false
	return await _shop_input(game, name, point)


func _shop_flow(game, folder: String) -> bool:
	var ui = game.compact_ui
	var shop = ui.shop_ui
	var id: int = game.model._next_item_id
	var coins: int = game.model.coins
	if not game.save_writes_suppressed or not game.fresh_start or not await _shop_input(game, "decorate", game.edit_button):
		return false
	if not game.editing or not shop.category_picker.is_visible_in_tree() or game.catalog_category != "Tables":
		return false
	shop.category_picker.grab_focus()
	var buttons: Dictionary = shop.category_panel_buttons
	if (not await _shop_key(game, KEY_ENTER, buttons.Tables) or not await _shop_key(game, KEY_TAB, buttons.Build, true)
			or not await _shop_key(game, KEY_TAB, buttons.Tables) or not await _shop_frame(game, folder, "picker")
			or not await _shop_key(game, KEY_ESCAPE, shop.category_picker) or shop.category_panel.visible):
		return false
	if (not await _shop_input(game, "categories", shop.category_picker) or not await _shop_input(game, "decor", buttons.Decor)
			or game.catalog_category != "Decor" or not await _shop_frame(game, folder, "decor", ["plant", "lamp"])):
		return false
	if (not await _shop_input(game, "next", shop.product_next) or not await _shop_frame(game, folder, "page", ["bookshelf"])
			or not await _shop_input(game, "back", shop.product_back) or not await _shop_input(game, "plant", game.catalog_cards.plant)
			or game.selected_kind != "plant" or game.model.coins != coins):
		return false
	if (not await _shop_floor(game, "buy") or game.model.coins != coins - 45 or game.model.get_item(id).get("kind") != "plant"
			or not await _shop_frame(game, folder, "bought")):
		return false
	if game.selected_kind != "" and not await _shop_input(game, "end-placement", ui.cancel_button):
		return false
	# The old placement point is the faint shadow, not the pot. Keep it as a miss.
	if (not await _shop_floor(game, "select-shadow") or game.selected_id != -1
			or game.selected_kind != "" or game.model.coins != coins - 45
			or not await _shop_frame(game, folder, "placed")):
		return false
	# Halfway up the authored pot (h=1..17), in the same camera as the miss.
	var pot: Vector2 = game.illustration.iso(3.5, 6.5, 9)
	if (not game.interaction._point_in_view(pot) or game.interaction._over_ui(pot)
			or not await _shop_input(game, "select", pot) or game.selected_id != id
			or game.model.get_item(id).get("paid_cost") != 45
			or not await _shop_frame(game, folder, "selected")
			or not await _shop_input(game, "store", ui.store_button)
			or game.model.stored_ids("plant") != [id] or game.model.coins != coins - 45):
		return false
	if (not await _shop_input(game, "storage", shop.storage_mode) or game.catalog_mode != "Storage"
			or not await _shop_frame(game, folder, "owned", ["plant"])
			or not await _shop_input(game, "retrieve", game.catalog_cards.plant) or game.selected_stored_id != id
			or game.model.coins != coins - 45):
		return false
	if (not await _shop_floor(game, "replace") or game.model.coins != coins - 45 or not game.model.stored_ids("plant").is_empty()
			or game.model.get_item(id).get("kind") != "plant" or not await _shop_frame(game, folder, "empty")):
		return false
	if not await _shop_input(game, "apply", game.edit_button) or game.editing or game.model.coins != coins - 45:
		return false
	return game.model.get_item(id).get("kind") == "plant" and await _shop_frame(game, folder, "applied")


func _shop_review(output: String, revision: String) -> bool:
	var folder := output.path_join("short-shop")
	if not "--fresh-review" in OS.get_cmdline_user_args() or not "--visual-qa" in OS.get_cmdline_user_args() or DirAccess.make_dir_absolute(folder) != OK:
		return false
	seed(552)
	root.size = SHOP_SIZE
	await process_frame
	var game = preload("res://scripts/main.gd").new()
	root.add_child(game)
	game.set_process(false)
	game.illustration.set_process(false)
	game._update_ui()
	game.illustration.update_projection()
	for frame in 12:
		await process_frame
	var valid := await _shop_flow(game, folder)
	await _dispose_game(game)
	if not valid:
		push_error("Last Shop inputs: %s" % JSON.stringify(_shop_steps.slice(-3)))
		return false
	var receipt := FileAccess.open(folder.path_join("shop.json"), FileAccess.WRITE)
	if receipt == null:
		return false
	receipt.store_string(JSON.stringify({"revision": revision, "engine": Engine.get_version_info().string,
		"fixture_sha256": FileAccess.get_sha256("res://tests/geometry_qa/capture_neutral_calibration.gd"),
		"shop_sha256": FileAccess.get_sha256("res://scripts/ui/cafe_shop_ui.gd"), "display": DisplayServer.get_name(),
		"adapter": RenderingServer.get_video_adapter_name(), "seed": 552, "inputs": _shop_steps, "frames": _shop_frames}, "  "))
	receipt.close()
	return true


func _store_frame(game, path: String) -> Dictionary:
	if not await _redraw(game):
		return {}
	var image := root.get_texture().get_image()
	if not is_instance_valid(image) or image.get_size() != root.size or image.save_png(path) != OK:
		return {}
	return {"file": path.get_file(), "draw": Engine.get_frames_drawn(), "sha256": FileAccess.get_sha256(path)}


func _store_pickup(game, output: String, revision: String, held: bool) -> bool:
	root.add_child(game)
	game.set_process(false)
	game.illustration.set_process(false)
	var slot := Fit.pickup_slot(revision, held)
	var folder := output.path_join("store-held" if held else "store-ready")
	var model = game.model
	if (slot.is_empty() or root.size != Vector2i(1360, 880) or FileAccess.file_exists(slot)
			or DirAccess.make_dir_absolute(folder) != OK
			or game.save_recovery_blocked or not game.save_writes_suppressed or model.loaded_save_version != 17
			or game.paused or game.editing or game.cafe_intro.active or model.customers.size() != 1):
		return false
	for step in (6 if held else 0):
		game._process(Fit.PICKUP_DT)
	var worker: Dictionary = game.staff_states[1]
	var order: Dictionary = game.service_guests[1]
	var elapsed: float = worker.job_elapsed
	var payload := "drink" if held else "none"
	var frames := []
	for step in ["pause", "decorate", "overlap", "machine", "store", "apply"]:
		await process_frame
		var control = {"pause": game.pause_button, "decorate": game.edit_button,
			"store": game.compact_ui.store_button, "apply": game.edit_button}.get(step)
		var point: Vector2
		if step == "overlap":
			# The sink's near corner covers the drink station's floor anchor.
			point = game.illustration.iso(9.5, 1.5)
		elif step == "machine":
			point = game.illustration.iso(9.5, 1.5, 18.0)
		else:
			if not control.is_visible_in_tree() or control.disabled:
				return false
			point = control.get_global_rect().get_center()
		await _tap(game, point)
		game._process(Fit.PICKUP_DT)
		game.illustration._process(Fit.PICKUP_DT)
		if (not game.paused or game.editing != (step not in ["pause", "apply"]) or model.coins != 990
				or model.served != 0 or worker.job_elapsed != elapsed or worker.job_token != 1
				or order.drink_owner != ("staff" if held else "station") or worker.art_payload != payload):
			return false
		if step == "pause" and (worker.art_action != "collecting_drink" or worker.art_contact != held or worker.art_target_id != 2):
			return false
		if step == "overlap" and (game.selected_id != 3 or model.get_item(3).kind != "sink"
				or model.get_item(2).kind != "beverage" or not model.stored_ids("beverage").is_empty()):
			return false
		if step == "machine" and game.selected_id != 2:
			return false
		if step in ["store", "apply"] and (not model.get_item(2).is_empty()
				or model.stored_ids("beverage") != [2] or model.get_item(3).kind != "sink"):
			return false
		var frame := await _store_frame(game, folder.path_join(step + ".png"))
		if frame.is_empty():
			return false
		frame.merge({"input": step, "point": _pair(point), "selected": game.selected_id, "editing": game.editing,
			"paused": game.paused, "coins": model.coins, "owner": order.drink_owner, "action": worker.art_action,
			"payload": worker.art_payload, "target": worker.art_target_id, "station": worker.station_id, "contact": worker.art_contact})
		frames.append(frame)
	if (worker.station_id != 15 or worker.art_action != "idle" or worker.art_target_id != -1 or worker.art_contact
			or model.get_item(15).paid_cost != 160 or model.decoration_session_active or game.save_requests != 1):
		return false
	# Writes to the player profile remain suppressed. Use the production codec only on a new fixture path.
	if not model.save(slot):
		return false
	return Fit.write_pickup_receipt(folder, revision, slot, frames, [])


# The one-label category rail is a separate viewport from the 844 px chooser.
# Record what the game displays; the interaction regression owns expectations.
const RAIL_SIZE := Vector2i(960, 390)


func _rail_wheel(rail: ScrollContainer, count: int, direction: MouseButton) -> void:
	var point := rail.get_global_rect().get_center()
	var move := InputEventMouseMotion.new()
	move.position = point
	move.global_position = point
	root.push_input(move, true)
	for step in count:
		for down in [true, false]:
			var wheel := InputEventMouseButton.new()
			wheel.button_index = direction
			wheel.position = point
			wheel.global_position = point
			wheel.pressed = down
			root.push_input(wheel, true)


func _rail_frame(game, folder: String, stage: String, frames: Array) -> bool:
	var move := InputEventMouseMotion.new()
	move.position = Vector2(RAIL_SIZE.x - 2, 100)
	move.global_position = move.position
	root.push_input(move, true)
	await create_timer(1.1 if stage.begins_with("wheel") else 0.3).timeout
	var frame := await _store_frame(game, folder.path_join(stage + ".png"))
	var window := DisplayServer.window_get_size(root.get_window_id())
	var shop = game.compact_ui.shop_ui
	var rail: Rect2 = shop.category_scroll.get_global_rect()
	if (frame.is_empty() or window != RAIL_SIZE or root.size != RAIL_SIZE
			or root.get_visible_rect().size != Vector2(RAIL_SIZE) or not game.editing
			or shop.category_page_items != 1 or not shop.category_scroll.is_visible_in_tree()):
		return false
	var chips := {}
	var prices := {}
	for key in game.category_buttons:
		var button: Button = game.category_buttons[key]
		var clip := rail.intersection(button.get_global_rect())
		if button.is_visible_in_tree() and clip.has_area():
			chips[key] = {"position": _pair(clip.position), "size": _pair(clip.size), "pressed": button.button_pressed}
	for key in game.catalog_cards:
		var card: Button = game.catalog_cards[key]
		if card.is_visible_in_tree() and game.catalog_scroll.get_global_rect().intersects(card.get_global_rect()):
			prices[key] = game.catalog_prices[key].text
	frame.merge({"window": [window.x, window.y], "viewport": _pair(root.get_visible_rect().size),
		"category": game.catalog_category, "chips": chips, "offset": shop.category_scroll.scroll_horizontal,
		"rail": [_pair(rail.position), _pair(rail.size)], "back_disabled": shop.category_back.disabled,
		"prices": prices, "preview": game.selected_kind, "coins": game.model.coins})
	frames.append(frame)
	return true


func _rail_flow(game, folder: String, frames: Array) -> bool:
	var shop = game.compact_ui.shop_ui
	var rail: ScrollContainer = shop.category_scroll
	await _tap(game, game.edit_button.get_global_rect().get_center())
	if not await _rail_frame(game, folder, "tables", frames):
		return false
	_rail_wheel(rail, 8, MOUSE_BUTTON_WHEEL_RIGHT)
	if not await _rail_frame(game, folder, "wheel8", frames):
		return false
	# Same attempted Back hit on both arms, even if the button is disabled.
	await _tap(game, shop.category_back.get_global_rect().get_center())
	_rail_wheel(rail, 26, MOUSE_BUTTON_WHEEL_RIGHT)
	if not await _rail_frame(game, folder, "wheel34", frames):
		return false
	for category in ["Kitchen", "Drinks", "Cleaning", "Decor"]:
		await _tap(game, shop.category_more.get_global_rect().get_center())
		if game.catalog_category != category:
			return false
	await _tap(game, game.catalog_cards.plant.get_global_rect().get_center())
	if game.selected_kind != "plant" or not await _rail_frame(game, folder, "decor", frames):
		return false
	for stage in ["reflow", "paging"]:
		root.size = Vector2i(720, 640)
		game._update_ui()
		for tick in 8:
			await process_frame
		if shop.category_page_items <= 1 or shop.category_back.disabled:
			return false
		if stage == "reflow":
			_rail_wheel(rail, 5, MOUSE_BUTTON_WHEEL_LEFT)
			await process_frame
		else:
			# Resize during the actual arrow tween, not after _tap's settling delay.
			for down in [true, false]:
				var click := InputEventMouseButton.new()
				click.position = shop.category_back.get_global_rect().get_center()
				click.global_position = click.position
				click.button_index = MOUSE_BUTTON_LEFT
				click.pressed = down
				root.push_input(click, true)
			if not shop._product_tween_running(rail):
				return false
		root.size = RAIL_SIZE
		game._update_ui()
		game.illustration.update_projection()
		if not await _rail_frame(game, folder, stage, frames):
			return false
	return true


func _rail_review(output: String, revision: String) -> bool:
	var folder := output.path_join("single-category")
	if DirAccess.make_dir_absolute(folder) != OK:
		return false
	seed(532)
	root.size = RAIL_SIZE
	await process_frame
	var game = preload("res://scripts/main.gd").new()
	root.add_child(game)
	game.set_process(false)
	game.illustration.set_process(false)
	game._update_ui()
	game.illustration.update_projection()
	for tick in 12:
		await process_frame
	var frames := []
	var valid: bool = game.fresh_start and game.save_writes_suppressed and await _rail_flow(game, folder, frames)
	await _dispose_game(game)
	if not valid:
		push_error("Single-category captures before failure: %s" % JSON.stringify(frames))
		return false
	var receipt := FileAccess.open(folder.path_join("rail.json"), FileAccess.WRITE)
	if receipt == null:
		return false
	receipt.store_string(JSON.stringify({"revision": revision, "engine": Engine.get_version_info().string,
		"fixture_sha256": FileAccess.get_sha256("res://tests/geometry_qa/capture_neutral_calibration.gd"),
		"shop_sha256": FileAccess.get_sha256("res://scripts/ui/cafe_shop_ui.gd"), "display": DisplayServer.get_name(),
		"adapter": RenderingServer.get_video_adapter_name(), "seed": 532, "frames": frames}, "  "))
	receipt.close()
	return true


# Compare the existing card, preview and price in the full, stacked and short shelf.
func _purchase_flow(game, view: Vector2i, folder: String, frames: Array) -> bool:
	var ui = game.compact_ui
	var shop = ui.shop_ui
	await _tap(game, game.edit_button.get_global_rect().get_center())
	for step in ["browse", "seat", "drinks"]:
		var kind := "beverage" if step == "drinks" else "table_set"
		if step == "drinks":
			await _tap(game, ui.cancel_button.get_global_rect().get_center())
			if shop.category_picker.is_visible_in_tree():
				await _tap(game, shop.category_picker.get_global_rect().get_center())
				await _tap(game, shop.category_panel_buttons.Drinks.get_global_rect().get_center())
			else:
				await _tap(game, game.category_buttons.Drinks.get_global_rect().get_center())
		var card: Button = game.catalog_cards[kind]
		if not card.is_visible_in_tree() or not game.catalog_scroll.get_global_rect().encloses(card.get_global_rect()):
			return false
		if step != "browse":
			await _tap(game, card.get_global_rect().get_center())
		var motion := InputEventMouseMotion.new()
		motion.position = Vector2(view.x - 2, 100)
		motion.global_position = motion.position
		root.push_input(motion, true)
		var frame := await _store_frame(game, folder.path_join("%d-%s.png" % [view.x, step]))
		var title: Label = card.get_child(0).get_child(1)
		var price: Label = game.catalog_prices[kind]
		var window := DisplayServer.window_get_size(root.get_window_id())
		if (frame.is_empty() or window != view or root.size != view or root.get_visible_rect().size != Vector2(view)
				or not game.editing or ui.viewport_too_small or not title.is_visible_in_tree() or not price.is_visible_in_tree()
				or game.selected_kind != ("" if step == "browse" else kind) or game.model.coins != 1200):
			return false
		var rect := card.get_global_rect()
		frame.merge({"viewport": [view.x, view.y], "category": game.catalog_category, "coins": game.model.coins,
			"preview": game.selected_kind, "title": title.text, "price": price.text, "help": card.accessibility_description,
			"card": [_pair(rect.position), _pair(rect.size)], "price_at": _pair(price.global_position), "focus": card.has_focus()})
		frames.append(frame)
	return true


func _purchase_review(output: String, revision: String) -> bool:
	var folder := output.path_join("purchase-preview")
	if DirAccess.make_dir_absolute(folder) != OK:
		return false
	var frames := []
	for view in [Vector2i(1360, 880), Vector2i(566, 360), SHOP_SIZE]:
		seed(530)
		root.size = view
		await process_frame
		var game = preload("res://scripts/main.gd").new()
		root.add_child(game)
		game.set_process(false)
		game.illustration.set_process(false)
		game._update_ui()
		game.illustration.update_projection()
		for tick in 12:
			await process_frame
		var valid: bool = game.fresh_start and game.save_writes_suppressed and await _purchase_flow(game, view, folder, frames)
		await _dispose_game(game)
		if not valid:
			push_error("Last purchase previews: %s" % JSON.stringify(frames.slice(-2)))
			return false
	var file := FileAccess.open(folder.path_join("purchase.json"), FileAccess.WRITE)
	if file == null:
		return false
	file.store_string(JSON.stringify({"revision": revision, "engine": Engine.get_version_info().string,
		"display": DisplayServer.get_name(), "adapter": RenderingServer.get_video_adapter_name(), "seed": 530,
		"fixture_sha256": FileAccess.get_sha256("res://tests/geometry_qa/capture_neutral_calibration.gd"),
		"shop_sha256": FileAccess.get_sha256("res://scripts/ui/cafe_shop_ui.gd"), "frames": frames}, "  "))
	file.close()
	return true


# Keep the camera fixed between the live held preview and the installed pair.
func _panned_wall(game, output: String, revision: String) -> bool:
	root.add_child(game)
	game.set_process(false)
	var art = game.illustration
	art.set_process(false)
	game.cafe_intro.finish()
	game.paused = true
	art.zoom = 1.0
	var folder := output.path_join("panned-wall")
	if not game.save_writes_suppressed or game.save_recovery_blocked or DirAccess.make_dir_absolute(folder) != OK:
		return false
	var shop = game.compact_ui.shop_ui
	var build = game.build_tools
	await _tap(game, game.edit_button.get_global_rect().get_center())
	shop.category_scroll.ensure_control_visible(game.category_buttons.Build)
	await process_frame
	await _tap(game, game.category_buttons.Build.get_global_rect().get_center())
	await _tap(game, build.tool_buttons.full.get_global_rect().get_center())
	var card: Button = shop.wall_cards["wall:half:sage_panels"]
	game.compact_ui.build_scroll.ensure_control_visible(card)
	await process_frame
	await _tap(game, card.get_global_rect().get_center())
	game.interaction._pan_by(art.camera_safe_rect().get_center() - art.iso(8.0, 5.5))
	var pan: Vector2 = art.pan_offset
	var start: Vector2 = art.iso(8.0, 5.5)
	var end: Vector2 = art.iso(8.0, 6.5)
	if (not game.editing or build.mode != "half" or build.material != "sage_panels" or pan.length() < 60
			or game.interaction._over_ui(start) or game.interaction._over_ui(end)):
		return false
	var wallet: int = game.model.coins
	var price: int = 2 * game.model.wall_price("half")
	var frames := []
	for pressed in [true, false]:
		var button := InputEventMouseButton.new()
		button.position = start if pressed else end
		button.global_position = button.position
		button.button_index = MOUSE_BUTTON_LEFT
		button.button_mask = MOUSE_BUTTON_MASK_LEFT if pressed else 0
		button.pressed = pressed
		root.push_input(button, true)
		if pressed:
			await process_frame
			var motion := InputEventMouseMotion.new()
			motion.position = end
			motion.global_position = end
			motion.button_mask = MOUSE_BUTTON_MASK_LEFT
			root.push_input(motion, true)
			var quote: Dictionary = build.paint_stroke.receipt
			if not quote.get("ok", false) or quote.count != 2 or quote.net != price:
				return false
		var frame := await _store_frame(game, folder.path_join("held.png" if pressed else "released.png"))
		if (frame.is_empty() or not is_equal_approx(art.zoom, 1.0) or not pan.is_equal_approx(art.pan_offset)
				or build.paint_stroke.active != pressed or game.model.coins != wallet - (0 if pressed else price)
				or game.model.get_wall("z:8:5").is_empty() != pressed or game.model.get_wall("z:8:6").is_empty() != pressed):
			return false
		frame["coins"] = game.model.coins
		frames.append(frame)
	var receipt := FileAccess.open(folder.path_join("capture.json"), FileAccess.WRITE)
	if receipt == null:
		return false
	receipt.store_string(JSON.stringify({"revision": revision, "display": DisplayServer.get_name(),
		"zoom": art.zoom, "pan": _pair(pan), "from": _pair(start), "to": _pair(end), "frames": frames}, "  "))
	receipt.close()
	return true


func _abandonment_review(game, output: String, revision: String) -> bool:
	root.add_child(game)
	game.set_process(false)
	var art = game.illustration
	art.set_process(false)
	game.cafe_intro.finish()
	art.zoom = 1.0
	art.update_projection()
	var folder := output.path_join("abandonment")
	var model = game.model
	if (DirAccess.make_dir_absolute(folder) != OK or not game.save_writes_suppressed
			or game.save_recovery_blocked or game.paused or game.editing or not model.operating_open):
		return false
	var diner := {}
	var frames := []
	var stages := ["waiting", "decision", "rising", "stride", "approach", "threshold", "street", "normal"]
	var closed := false
	var decision := -1
	for tick in 3200:
		var dt := 1.0 / 16 if decision < 0 else 1.0 / 30
		game._process(dt)
		if model.customers.is_empty():
			continue
		if diner.is_empty():
			diner = model.customers[0]
		if diner.seated and not closed:
			# Stop new admissions and turn the existing stove towards the adjacent
			# drinks station. The live kitchen and patience clock resolve the order.
			if not model.set_operating_open(false) or not model.move(1, 8, 1, 3, game.interaction._staff_positions()):
				return false
			game._rebuild_furniture()
			closed = true
		var record: Dictionary = game.service_guests.get(int(diner.id), {})
		var waited := float(record.get("meal_wait_seconds", 0))
		if diner.meal_abandoned and decision < 0:
			if waited < game.MEAL_DEPARTURE_SECONDS:
				return false
			decision = tick
		if decision < 0 and waited < game.MEAL_DEPARTURE_SECONDS - 1.0:
			continue
		art._process(dt)
		# Follow landmarks on the starter route, not exact arrival or turn frames.
		var ready := [not diner.meal_abandoned, diner.meal_abandoned,
			diner.dismounting and diner.dismount_progress >= 0.5,
			not diner.dismounting and diner.z > 5.1, diner.x < 1.3, diner.x < 0.0,
			diner.exterior_exit, diner.exterior_exit and diner.z > 5.9]
		if not ready[frames.size()]:
			continue
		var stage: String = stages[frames.size()]
		var frame := await _store_frame(game, folder.path_join(stage + ".png"))
		if frame.is_empty() or diner.paid or not is_equal_approx(art.zoom, 1.0):
			return false
		var sample = art.motion.sample("guest_%s" % diner.id)
		frame.merge({"stage": stage, "tick": tick, "meal_wait_s": waited, "state": diner.phase,
			"position": [diner.x, diner.z], "anchor_px": _pair(art.iso(diner.x, diner.z)),
			"seated": diner.seated, "dismounting": diner.dismounting, "abandoned": diner.meal_abandoned,
			"exterior": diner.exterior_exit, "speed": sample.speed, "gait_phase": sample.phase})
		frames.append(frame)
		if frames.size() == stages.size():
			break
	if frames.size() != stages.size() or game.save_requests != 0 or model.served != 0:
		return false
	var file := FileAccess.open(folder.path_join("capture.json"), FileAccess.WRITE)
	if file == null:
		return false
	file.store_string(JSON.stringify({"revision": revision, "display": DisplayServer.get_name(),
		"zoom": art.zoom, "seed": 472, "guest": diner.id, "decision_tick": decision,
		"wait_hz": 16, "walk_hz": 30, "frames": frames}, "  "))
	file.close()
	return true


func _passage_review(game, output: String, revision: String) -> bool:
	root.add_child(game)
	game.set_process(false)
	var art = game.illustration
	art.set_process(false)
	game.cafe_intro.finish()
	art.zoom = 1.0
	art.update_projection()
	var folder := output.path_join("passage")
	var model = game.model
	if (DirAccess.make_dir_absolute(folder) != OK or not game.save_writes_suppressed
			or game.save_recovery_blocked or game.paused or game.editing or not model.operating_open):
		return false
	# The fresh cafe has one public opening and one complete dining set.
	# Let the live queue settle there, then store the obstruction.
	var plant := int(model._next_item_id)
	model.begin_decoration_session()
	if not model.place("plant", 0, 5, 0, game.interaction._staff_positions()):
		return false
	model.finish_decoration_session()
	game._rebuild_furniture()
	var frames := []
	var visitor: Dictionary
	var stages := ["approach", "blocked", "cleared"]
	var dt := 1.0 / 16
	for tick in 1280:
		game._process(dt)
		if visitor.is_empty() and not model.outside_queue.is_empty():
			visitor = model.outside_queue.front()
		if visitor.is_empty() or visitor.x < -2.5:
			continue
		art._process(dt)
		var owner = model.blocked_queue_head()
		if frames.is_empty() and visitor.waiting:
			return false
		if frames.size() == 1 and owner == null:
			continue
		var index := frames.size()
		if index == 1 and (not is_same(owner, visitor) or not model.customers.is_empty()):
			return false
		if index == 2 and (model.customers.size() != 1 or int(model.customers.front().id) != int(visitor.id)):
			return false
		if index != 1 and owner != null:
			return false
		var actor: Dictionary = model.customers.front() if index == 2 else visitor
		var stage: String = stages[index]
		var frame := await _store_frame(game, folder.path_join(stage + ".png"))
		if frame.is_empty() or not is_equal_approx(art.zoom, 1.0):
			return false
		frame.merge({"stage": stage, "tick": tick, "visitor": actor.id, "state": actor.phase,
			"blocked": -1 if owner == null else owner.id, "queue": model.outside_queue.size(),
			"entrances": model.boundary_entries().size(), "position": [actor.x, actor.z],
			"anchor_px": _pair(art.iso(actor.x, actor.z))})
		frames.append(frame)
		if frames.size() == stages.size():
			break
		if index == 1:
			model.begin_decoration_session()
			if not model.store_item(plant):
				return false
			model.finish_decoration_session()
			game._rebuild_furniture()
	if frames.size() != stages.size() or game.save_requests != 0 or model.served != 0:
		return false
	var file := FileAccess.open(folder.path_join("capture.json"), FileAccess.WRITE)
	if file == null:
		return false
	file.store_string(JSON.stringify({"revision": revision, "display": DisplayServer.get_name(),
		"zoom": art.zoom, "seed": 472, "simulation_hz": 16, "frames": frames}, "  "))
	file.close()
	return true


# A real floor job freezes across the first edge. Reconciliation belongs to Apply.
func _wall_stroke_review(game, output: String, revision: String) -> bool:
	root.add_child(game)
	game.set_process(false)
	var model = game.model
	var art = game.illustration
	art.set_process(false)
	game.cafe_intro.finish()
	art.zoom = 1.0
	art.update_projection()
	var folder := output.path_join("wall-stroke")
	if (not game.save_writes_suppressed or game.save_recovery_blocked or game.editing
			or DirAccess.make_dir_absolute(folder) != OK):
		return false
	game._place_fresh_staff_at_posts()
	model.first_guest_pending = false
	model.operating_open = false
	var job: int = game.floor_tasks.spawn(Vector2i(4, 6), "crumbs")
	var worker: Dictionary = game.staff_states.filter(func(c): return c.role == "cleaner")[0]
	for tick in 30:
		game._tick_live_service(0.1)
		game._animate_staff(0.1)
		if worker.pos.x < 10.0:
			break
	var crossing: Vector2 = worker.pos
	if job <= 0 or crossing.distance_to(Vector2(10.0, 5.5)) > 0.1:
		return false
	game.paused = true
	game._update_ui()
	var ui = game.compact_ui
	var build = game.build_tools
	var shop = ui.shop_ui
	var wallet: int = model.coins
	var price: int = 2 * model.wall_price("full")
	var frames := []
	for decision in ["cancel", "apply"]:
		await _tap(game, game.edit_button.get_global_rect().get_center())
		shop.category_scroll.ensure_control_visible(game.category_buttons.Build)
		await process_frame
		await _tap(game, game.category_buttons.Build.get_global_rect().get_center())
		await _tap(game, build.tool_buttons.full.get_global_rect().get_center())
		var card: Button = shop.wall_cards["wall:full:sage_panels"]
		ui.build_scroll.ensure_control_visible(card)
		await process_frame
		await _tap(game, card.get_global_rect().get_center())
		if not game.editing or build.mode != "full" or build.material != "sage_panels":
			return false
		game.interaction._pan_by(art.camera_safe_rect().get_center() - art.iso(10.0, 5.5))
		var start: Vector2 = art.iso(10.0, 5.5)
		var end: Vector2 = art.iso(10.0, 6.5)
		if game.interaction._over_ui(start) or game.interaction._over_ui(end):
			return false
		for step in ["before", "drag", "release", decision]:
			if step == "drag":
				_wall_motion(start, false)
				_wall_button(start, true)
				await process_frame
				_wall_motion(end, true)
				var quote: Dictionary = build.paint_stroke.receipt
				if not build.paint_stroke.active or not quote.get("ok", false) or quote.count != 2 or quote.net != price:
					return false
			elif step == "release":
				_wall_button(end, false)
			elif step == decision:
				var target: Button = ui.hud.edit_cancel if decision == "cancel" else game.edit_button
				await _tap(game, target.get_global_rect().get_center())
			var bought: bool = step in ["release", "apply"]
			var cleaners: Array = game.staff_states.filter(func(c): return c.role == "cleaner")
			var expected := Vector2(9.5, 5.5) if step == "apply" else crossing
			if (cleaners.size() != 1 or cleaners[0].job_kind != "floor" or cleaners[0].job_mess_id != job
					or not expected.is_equal_approx(cleaners[0].pos) or game.editing != (step != decision)
					or model.coins != wallet - (price if bought else 0) or game.save_requests != (1 if step == "apply" else 0)
					or model.get_wall("z:10:5").is_empty() == bought or model.get_wall("z:10:6").is_empty() == bought):
				return false
			if decision == "apply" and step != "apply":
				continue
			var frame := await _store_frame(game, folder.path_join(step + ".png"))
			if frame.is_empty() or not is_equal_approx(art.zoom, 1.0):
				return false
			frame.merge({"stage": step, "from": _pair(start), "to": _pair(end), "coins": model.coins,
				"job": job, "position": _pair(cleaners[0].pos), "walls": 2 if bought else 0, "editing": game.editing})
			frames.append(frame)
	var file := FileAccess.open(folder.path_join("capture.json"), FileAccess.WRITE)
	if file == null:
		return false
	file.store_string(JSON.stringify({"revision": revision, "display": DisplayServer.get_name(),
		"zoom": art.zoom, "seed": 620, "price": price, "frames": frames}, "  "))
	file.close()
	return true


func _wall_motion(point: Vector2, held: bool) -> void:
	var motion := InputEventMouseMotion.new()
	motion.position = point
	motion.global_position = point
	motion.button_mask = MOUSE_BUTTON_MASK_LEFT if held else 0
	root.push_input(motion, true)


func _wall_button(point: Vector2, pressed: bool) -> void:
	var button := InputEventMouseButton.new()
	button.position = point
	button.global_position = point
	button.button_index = MOUSE_BUTTON_LEFT
	button.pressed = pressed
	button.button_mask = MOUSE_BUTTON_MASK_LEFT if pressed else 0
	root.push_input(button, true)


func _departure_review(game, output: String, revision: String) -> bool:
	root.add_child(game)
	game.set_process(false)
	var art = game.illustration
	art.set_process(false)
	game.cafe_intro.finish()
	art.zoom = 1.0
	art.update_projection()
	var folder := output.path_join("paid-detour")
	var model = game.model
	if (DirAccess.make_dir_absolute(folder) != OK or not game.save_writes_suppressed
			or game.save_recovery_blocked or game.paused or game.editing or not model.operating_open):
		return false
	var guest := {}
	var earned: int = model.total_earned
	# Let the starter cafe serve one guest and collect payment normally.
	for tick in 3400:
		game._process(0.1)
		if model.customers.is_empty():
			continue
		guest = model.customers[0]
		if model.operating_open and guest.seated and not model.set_operating_open(false):
			return false
		if guest.paid and guest.phase == "leaving" and guest.elapsed >= 0.75:
			break
	if (guest.is_empty() or not guest.paid or guest.phase != "leaving" or guest.route_index + 2 >= guest.route.size()
			or model.served != 1 or model.total_earned != earned + model.MEAL_PAYMENT):
		return false
	var cell := Vector2i(guest.route[guest.route_index + 2].floor())
	var start := Vector2(guest.x, guest.z)
	var center: Vector2 = model.cell_center(cell)
	var guest_id: int = guest.id
	var plant_id: int = model._next_item_id
	# The normal wage tick can occur while this guest walks past the Plant.
	var balance: int = model.coins + model.total_wages_paid
	var requests: int = game.save_requests
	await _tap(game, game.edit_button.get_global_rect().get_center())
	await _tap(game, game.category_buttons.Decor.get_global_rect().get_center())
	await _tap(game, game.catalog_cards.plant.get_global_rect().get_center())
	game.interaction._pan_by(art.camera_safe_rect().get_center() - art.iso(center.x, center.y))
	var point: Vector2 = art.iso(center.x, center.y)
	if game.selected_kind != "plant" or game._floor_cell(point) != cell or game.interaction._over_ui(point):
		return false
	await _tap(game, point)
	await _tap(game, game.edit_button.get_global_rect().get_center())
	var plant: Dictionary = model.get_item(plant_id)
	if (game.editing or plant.get("kind") != "plant" or Vector2i(plant.x, plant.z) != cell
			or game.save_requests != requests + 1 or model.customers.size() != 1):
		return false
	guest = model.customers[0]
	if Vector2(guest.x, guest.z) != start:
		return false
	var boundary := Rect2(cell, Vector2.ONE).grow(0.23)
	var frames := []
	for tick in 300:
		if tick > 0:
			game._process(1.0 / 30)
		art._process(1.0 / 30)
		var at := Vector2(guest.x, guest.z)
		if (guest.id != guest_id or not guest.paid or guest.phase != "leaving" or model.served != 1
				or model.coins + model.total_wages_paid != balance - plant.paid_cost
				or model.total_earned != earned + model.MEAL_PAYMENT or not is_equal_approx(art.zoom, 1.0)
				or boundary.has_point(at)):
			return false
		if not [tick == 0, absf(at.x - center.x) < 0.05, at.x < center.x - 1.0][frames.size()]:
			continue
		var stage: String = ["applied", "alongside", "clear"][frames.size()]
		var frame := await _store_frame(game, folder.path_join(stage + ".png"))
		if frame.is_empty():
			return false
		frame.merge({"stage": stage, "tick": tick, "guest": guest_id, "position": _pair(at),
			"guest_px": _pair(art.iso(at.x, at.y)), "plant_px": _pair(art.iso(center.x, center.y)),
			"coins": model.coins, "wages": model.total_wages_paid})
		frames.append(frame)
		if frames.size() == 3:
			break
	var file := FileAccess.open(folder.path_join("capture.json"), FileAccess.WRITE)
	if file == null or frames.size() != 3:
		return false
	file.store_string(JSON.stringify({"revision": revision, "display": DisplayServer.get_name(),
		"zoom": art.zoom, "seed": 611, "walk_hz": 30, "plant": [cell.x, cell.y], "frames": frames}, "  "))
	file.close()
	return true


func _register_turn_review(game, output: String, revision: String) -> bool:
	root.add_child(game)
	game.set_process(false)
	var art = game.illustration
	art.set_process(false)
	game.cafe_intro.finish()
	art.zoom = 1.0
	art.update_projection()
	var folder := output.path_join("payment-turn")
	var model = game.model
	if (DirAccess.make_dir_absolute(folder) != OK or not game.save_writes_suppressed
			or game.save_recovery_blocked or game.paused or game.editing or not model.operating_open):
		return false
	# Stop on one naturally bound, mid-payment pair; never restore or inject a pose.
	for tick in 3400:
		game._process(0.1)
		if model.customers.is_empty():
			continue
		var current = model.customers[0]
		if model.operating_open and current.seated and not model.set_operating_open(false):
			return false
		if current.phase in ["checkout_walk", "checkout_wait", "paying"]:
			art._process(0.1)
		if current.phase == "paying":
			break
	if model.customers.size() != 1 or model.customers[0].phase != "paying":
		return false
	var guest_id: int = model.customers[0].id
	var token: int = model.customers[0].checkout_token
	var index: int = game.staff_states.find_custom(func(s): return s.role == "cashier" and s.job_guest_id == guest_id)
	if index < 0:
		return false
	for tick in 60:
		if game.staff_states[index].job_elapsed >= 0.78:
			break
		game._process(1.0 / 60)
		art._process(1.0 / 60)
	var elapsed: float = game.staff_states[index].job_elapsed
	var register = model.checkout_register()
	var frames := []
	await _tap(game, game.pause_button.get_global_rect().get_center())
	game.interaction._pan_by(art.camera_safe_rect().get_center() - art.iso(register.x + 0.5, register.z + 0.5))
	var origin: Vector2 = art.iso(register.x + 0.5, register.z + 0.5)
	for stage in ["before", "turned", "resumed"]:
		if stage == "turned":
			await _tap(game, game.edit_button.get_global_rect().get_center())
			await _tap(game, art.iso(register.x + 0.5, register.z + 0.5, 18.0))
			if not game.editing or game.selected_id != register.id:
				return false
			for turn in 2:
				await _tap(game, game.compact_ui.rotate_button.get_global_rect().get_center())
			await _tap(game, game.edit_button.get_global_rect().get_center())
		elif stage == "resumed":
			await _tap(game, game.pause_button.get_global_rect().get_center())
			game._process(1.0 / 60)
			art._process(1.0 / 60)
		var item = model.checkout_register()
		var payer = model.customers[0]
		var clerk = game.staff_states[index]
		var front: Vector2i = model.workface_cell(item)
		var center := Vector2i(item.x, item.z)
		var at := Vector2(payer.x, payer.z)
		if (game.editing or game.paused != (stage != "resumed") or item.id != register.id
				or item.rot != (1 if stage == "before" else 3) or not is_equal_approx(art.zoom, 1.0)
				or not origin.is_equal_approx(art.iso(item.x + 0.5, item.z + 0.5))
				or payer.id != guest_id or payer.paid or payer.phase != "paying" or payer.checkout_token != token
				or clerk.job_token != token or clerk.station_id != item.id or clerk.job_guest_id != guest_id
				or not is_equal_approx(clerk.job_elapsed, elapsed + (1.0 / 60 if stage == "resumed" else 0.0))
				or not at.is_equal_approx(model.cell_center(front)) or payer.heading != Vector2(center - front)
				or not clerk.pos.is_equal_approx(model.cell_center(2 * center - front))):
			return false
		var shot := await _store_frame(game, folder.path_join(stage + ".png"))
		if shot.is_empty():
			return false
		shot.merge({"stage": stage, "guest": guest_id, "staff": index, "token": token,
			"elapsed": clerk.job_elapsed, "turn": item.rot, "payer": _pair(at), "clerk": _pair(clerk.pos)})
		frames.append(shot)
	var file := FileAccess.open(folder.path_join("capture.json"), FileAccess.WRITE)
	if file == null:
		return false
	file.store_string(JSON.stringify({"revision": revision, "display": DisplayServer.get_name(),
		"zoom": art.zoom, "seed": 611, "register_px": _pair(origin), "frames": frames}, "  "))
	file.close()
	return true
