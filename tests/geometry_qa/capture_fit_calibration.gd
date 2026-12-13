extends SceneTree
## Native same-scale fit review in a disposable generated starter cafe.
## The panels record frozen workface and seat poses. They do not animate contact.
const MARKER := "res://geometry_qa_disposable.txt"
const FIXTURE := "res://tests/geometry_qa/capture_fit_calibration.gd"
const Openings = preload("res://scripts/gameplay/cafe_wall_openings.gd")
const Kitchen = preload("res://scripts/rendering/kitchen_worktop_geometry.gd")
const Furniture = preload("res://scripts/rendering/illustrated_furniture.gd")
const SPECIES := ["bunny", "fox", "bear"]
const CENTER := Vector2(680, 560)
const ZOOM := 2.2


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


class ObservedCharacter extends "res://scripts/rendering/directional_character_art.gd":
	var paints: Array[Dictionary] = []

	func draw(artist: Node2D, at: Vector2, species: int, facing_back: bool,
			walking = false, phase = 0.0, staff = false, side_profile = false, settings: Dictionary = {}):
		var shape: Dictionary = super.draw(artist, at, species, facing_back, walking, phase, staff, side_profile, settings)
		if not staff:
			paints.append({
				"species_index": species, "back": facing_back, "mirror": settings.get("mirror", 1.0),
				"seat_mix": settings.get("seat_mix", 0.0), "walking": walking,
				"action": settings.get("action", ""), "phase": phase,
			})
		return shape


func _initialize() -> void:
	run.call_deferred()


func run() -> void:
	var revision := OS.get_environment("GEOMETRY_QA_SOURCE_REVISION")
	var output := OS.get_environment("GEOMETRY_CALIBRATION_OUTPUT")
	if (revision.length() != 40 or not revision.is_valid_hex_number(false)
			or FileAccess.get_file_as_string(MARKER).strip_edges() != revision
			or DisplayServer.get_name() == "headless" or not "saveguard" in OS.get_user_data_dir()
			or output.is_empty() or not DirAccess.dir_exists_absolute(output)
			or not DirAccess.get_files_at(output).is_empty()):
		push_error("Fit calibration requires a staged revision, native display, saveguard and fresh output directory")
		quit(2)
		return

	seed(472)
	root.size = Vector2i(1360, 880)
	var game := GeneratedMain.new()
	root.add_child(game)
	game.set_process(false)
	game.illustration.set_process(false)
	game.cafe_intro.finish()
	game.paused = false
	game.editing = false
	game.wall_detail = false
	game.model.operating_open = true
	game.model._spawn_customer()
	if game.model.customers.is_empty():
		push_error("Production starter could not create the review actor template")
		quit(1)
		return
	var template: Dictionary = game.model.customers[0].duplicate(true)
	game.model.outside_queue.clear()
	game.staff_states.clear()
	var observer := ObservedCharacter.new()
	game.illustration.directional_character = observer

	var table: Dictionary = game.model.get_item(int(template.table_id))
	var chair: Dictionary = game.model.get_item(int(template.chair_id))
	var stove := _first_item(game, "stove")
	var beverage := _first_item(game, "beverage")
	var sink := _first_item(game, "sink")
	var doorway := _first_door(game)
	if table.is_empty() or chair.is_empty() or stove.is_empty() or beverage.is_empty() or sink.is_empty() or doorway.is_empty():
		push_error("The generated starter fit review is missing its dining set, doorway or kitchen station")
		quit(1)
		return

	var table_anchor := _item_anchor(table)
	var chair_anchor := _item_anchor(chair)
	var dish_anchor := _item_anchor(beverage)
	var threshold: Vector2 = (doorway.a + doorway.b) * 0.5
	var cases := [
		{"name": "dining-seat", "cell": chair_anchor, "focus": (chair_anchor + table_anchor) * 0.5,
			"heading": (table_anchor - chair_anchor).normalized(), "seated": true, "items": [table, chair], "door": {}},
		{"name": "door-threshold", "cell": threshold, "focus": threshold,
			"heading": Vector2.RIGHT, "seated": false, "items": [], "door": doorway},
		{"name": "station-workface", "cell": dish_anchor + Vector2.DOWN, "focus": dish_anchor + Vector2(0, 0.5),
			"heading": Vector2.UP, "seated": false, "items": [stove, beverage, sink], "door": {}},
	]
	var frames: Array[Dictionary] = []
	var prior_frame := 0
	var same_scale := 0.0
	for case_index in cases.size():
		var case: Dictionary = cases[case_index]
		for species_index in SPECIES.size():
			var guest := _guest(template, species_index + case_index * 3, case.cell, case.heading, case.seated)
			game.model.customers.clear()
			game.model.customers.append(guest)
			game.illustration.character_facings.clear()
			observer.paints.clear()
			_center_camera(game.illustration, case.focus)
			var complete := await _completed_frame(game.illustration, prior_frame)
			if complete <= prior_frame:
				push_error("No new completed native frame for %s/%s" % [case.name, SPECIES[species_index]])
				quit(1)
				return
			prior_frame = complete
			var actor := observer.paints.filter(func(paint): return paint.species_index == species_index)
			if actor.is_empty() or not is_equal_approx(float(actor[-1].seat_mix), 1.0 if case.seated else 0.0):
				push_error("Missing intended species or seat state in %s/%s" % [case.name, SPECIES[species_index]])
				quit(1)
				return
			var unit_scale: float = game.illustration.ui_scale * game.illustration.zoom
			if same_scale == 0.0:
				same_scale = unit_scale
			if unit_scale <= 0.0 or not is_equal_approx(unit_scale, same_scale):
				push_error("The production camera changed calibration scale")
				quit(1)
				return
			var name := "%s-%s.png" % [case.name, SPECIES[species_index]]
			var path := output.path_join(name)
			var image := root.get_texture().get_image()
			if not is_instance_valid(image) or image.is_empty() or image.get_size() != root.size or image.save_png(path) != OK:
				push_error("Could not save completed fit plate %s" % name)
				quit(1)
				return
			frames.append(_frame(game.illustration, case, SPECIES[species_index], actor[-1], int(guest.id), complete, name, path))
	if game.save_requests != 0:
		push_error("The fit review attempted a player save")
		quit(1)
		return
	var report := {
		"schema_version": 1, "source_revision": revision, "fixture_sha256": FileAccess.get_sha256(FIXTURE),
		"engine": Engine.get_version_info().string, "display": DisplayServer.get_name(),
		"adapter": RenderingServer.get_video_adapter_name(), "viewport": [root.size.x, root.size.y],
		"wall_detail": false, "unit_scale": same_scale, "requested_zoom": ZOOM,
		"scope": "Frozen production seat, starter threshold and workface pose review",
		"player_save_used": false, "save_requests": game.save_requests, "seed": 472, "frames": frames,
	}
	var receipt := FileAccess.open(output.path_join("fit.json"), FileAccess.WRITE)
	if receipt == null:
		push_error("Could not write fit calibration receipt")
		quit(1)
		return
	receipt.store_string(JSON.stringify(report, "  "))
	receipt.close()
	print("GEOMETRY_QA_FIT_CALIBRATION ", JSON.stringify({"cases": frames.size(), "revision": revision, "scale": same_scale}))
	await _dispose_game(game)
	for view in ["wash-release", "wash-normal", "wash-fresh"]:
		if not await _wash_release(output, revision, view):
			push_error("Could not capture native dish release: %s" % view)
			quit(1)
			return
	for held in [false, true]:
		var pickup := PickupGame.new()
		var valid := await _pickup_move(pickup, output, revision, held)
		await _dispose_game(pickup)
		if not valid:
			push_error("Could not capture paused beverage machine move (held=%s)" % held)
			quit(1)
			return
	for held in [false, true]:
		var stored := PickupGame.new()
		var ok := await _reopen_pickup(stored, output, revision, held)
		await _dispose_game(stored)
		if not ok:
			push_error("Could not continue a stored machine order from the prior native process (held=%s)" % held)
			quit(1)
			return
	if not await _fox_compare(output, revision):
		push_error("Could not verify four-way fox walking and standby samples")
		quit(1)
		return
	quit()


func _dispose_game(game: GeneratedMain) -> void:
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


func _first_item(game: GeneratedMain, kind: String) -> Dictionary:
	for item in game.model.items:
		if str(item.kind) == kind:
			return item
	return {}


func _first_door(game: GeneratedMain) -> Dictionary:
	for entry in game.model.wall_attachments:
		if str(entry.kind) == "door":
			var aperture := Openings.aperture(entry, game.model.built_walls)
			if not aperture.is_empty():
				return aperture
	return {}


func _item_anchor(item: Dictionary) -> Vector2:
	return Vector2(float(item.x) + 0.5, float(item.z) + 0.5)


func _guest(template: Dictionary, index: int, cell: Vector2, heading: Vector2, seated: bool) -> Dictionary:
	var guest := template.duplicate(true)
	guest.merge({
		"id": 600 + index, "x": cell.x, "z": cell.y, "heading": heading,
		"phase": "checkout_wait", "mobility": {}, "route": [], "route_index": 0,
		"elapsed": 0.0, "seated": seated, "admitted": true, "waiting": false,
		"dismounting": false, "checkout_register_id": -1,
	}, true)
	return guest


func _center_camera(art, focus: Vector2) -> void:
	art.zoom = ZOOM
	art.pan_offset = Vector2.ZERO
	art.update_projection(false)
	art.pan_offset += CENTER - art.iso(focus.x, focus.y)
	art.update_projection()


func _completed_frame(art, prior_frame: int) -> int:
	await process_frame
	var since := maxi(prior_frame, Engine.get_frames_drawn())
	for attempt in range(4):
		art.queue_redraw()
		await RenderingServer.frame_post_draw
		if attempt > 0 and Engine.get_frames_drawn() > since:
			return Engine.get_frames_drawn()
		await process_frame
	return 0


func _frame(art, scenario: Dictionary, species: String, actor: Dictionary, guest_id: int, draw: int,
		file: String, path: String) -> Dictionary:
	var objects: Array[Dictionary] = []
	for item in scenario.items:
		var world := _item_anchor(item)
		var projected: Vector2 = art.iso(world.x, world.y)
		objects.append({"id": item.id, "kind": item.kind, "rotation": item.rot,
			"anchor_tiles": _pair(world), "anchor_pixels": _pair(projected),
			"reference_surface": _working_surface(art, item, projected)})
	var doorway: Dictionary = scenario.door
	var opening := {}
	if not doorway.is_empty():
		var a: Vector2 = doorway.a
		var b: Vector2 = doorway.b
		opening = {
			"width_tiles": doorway.width, "endpoints_tiles": [_pair(a), _pair(b)],
			"lintel_height_authored_px": doorway.top,
			"threshold_pixels": [_pair(art.iso(a.x, a.y)), _pair(art.iso(b.x, b.y))],
			"lintel_pixels": [_pair(art.iso(a.x, a.y, doorway.top)), _pair(art.iso(b.x, b.y, doorway.top))],
		}
	var cell: Vector2 = scenario.cell
	var rendered: Vector2 = art._render_position("guest_%s" % guest_id, cell)
	return {
		"case": scenario.name, "species": species, "file": file, "sha256": FileAccess.get_sha256(path),
		"completed_draw_frame": draw, "zoom": art.zoom, "ui_scale": art.ui_scale,
		"origin": _pair(art.origin), "pan": _pair(art.pan_offset), "heading": _pair(scenario.heading),
		"logical_actor_anchor_tiles": _pair(cell), "logical_actor_anchor_pixels": _pair(art.iso(cell.x, cell.y)),
		"actor_render_anchor_tiles": _pair(rendered), "actor_render_anchor_pixels": _pair(art.iso(rendered.x, rendered.y)),
		"actor_paint": actor, "objects": objects, "door": opening,
	}



func _working_surface(art, item: Dictionary, projected: Vector2) -> Dictionary:
	var name := ""
	var local := Vector2.ZERO
	match str(item.kind):
		"table":
			name = "table-plate-placement"
			local = art._table_surface_point(int(item.id))
		"stove":
			name = "stove-food-surface"
			local = Furniture.stove_food_surface(int(item.rot))
		"beverage":
			name = "beverage-drip-tray"
			local = art._drink_surface_point(int(item.rot))
		"sink":
			name = "sink-plate-stack"
			local = Kitchen.sink_plate_anchor(int(item.rot))
	if name.is_empty():
		return {}
	var canvas := projected + local * float(art.ui_scale * art.zoom)
	return {"label": name, "surface_authored_px": _pair(local), "surface_canvas_px": _pair(canvas)}


func _pair(point: Vector2) -> Array[float]:
	return [point.x, point.y]


class WashObserver extends "res://scripts/rendering/directional_character_art.gd":
	var paints: Array[Dictionary] = []

	func draw(artist: Node2D, at: Vector2, species: int, facing_back: bool,
			walking = false, phase = 0.0, staff = false, side_profile = false, settings: Dictionary = {}):
		var pose: Dictionary = super.draw(artist, at, species, facing_back, walking, phase, staff, side_profile, settings)
		if staff and settings.get("role") == "cleaner":
			paints.append({"action": settings.action, "back": facing_back, "mirror": settings.mirror,
				"native_target": artist.native_draw_target != null, "wash_pose": not pose.washing_pose.is_empty()})
		return pose


# Seed only the queue and approach. Normal service, contact and drawing own the transition.
func _wash_fixture(game: GeneratedMain, turn: int, count: int, view: String) -> Dictionary:
	root.add_child(game)
	game.set_process(false)
	game.illustration.set_process(false)
	game.cafe_intro.finish()
	game.paused = false
	game.wall_detail = false
	var sink := _first_item(game, "sink")
	if sink.is_empty():
		return {}
	if sink.rot != turn:
		if not game.model.move(sink.id, sink.x, sink.z, turn, []):
			return {}
		sink = game.model.get_item(sink.id)
		game._rebuild_furniture()
	game.model.operating_open = true
	game._update_people()
	var cleaners: Array = game.staff_states.filter(func(worker): return worker.role == "cleaner")
	if cleaners.size() != 1:
		return {}
	var cleaner: Dictionary = cleaners[0]
	for worker in game.staff_states:
		game._clear_service_job(worker)
		worker.on_duty = is_same(worker, cleaner)
		worker.duty_pending = false
	var face: Vector2i = game.model.workface_cell(sink)
	if sink.rot != turn or game._service_cell(sink, face) != face:
		return {}
	cleaner.pos = game.model.cell_center(face)
	cleaner.destination = face
	cleaner.path.clear()
	cleaner.index = 0
	cleaner.art_heading = _item_anchor(sink) - cleaner.pos
	for id in range(1, count + 1):
		var elapsed: float = game.dishwashing.WASH_SECONDS - 2.0 if id == 1 else 0.0
		game.dishwashing.dishes[id] = {"id": id, "sink_id": sink.id, "elapsed": elapsed}
	game.dishwashing.next_id = count + 1
	if not game.dishwashing.assign(cleaner, game.staff_states.find(cleaner)) or cleaner.station_id != sink.id:
		return {}
	if view == "wash-release":
		_center_camera(game.illustration, (_item_anchor(sink) + cleaner.pos) * 0.5)
	else:
		# The neutral 1x camera and the desktop fresh-start framing are distinct.
		game.illustration.pan_offset = Vector2.ZERO
		game.illustration.zoom = 1.0
		game.illustration.update_projection()
		if view == "wash-fresh":
			game.illustration.focus_fresh_start()
	return {"sink": sink, "cleaner": cleaner}


func _wash_case(game: GeneratedMain, turn: int, count: int, folder: String, frames: Array) -> bool:
	var view := folder.get_file()
	var fixture := _wash_fixture(game, turn, count, view)
	if fixture.is_empty():
		return false
	var sink: Dictionary = fixture.sink
	var worker: Dictionary = fixture.cleaner
	var observer := WashObserver.new()
	game.illustration.directional_character = observer
	const DT := 1.0 / 60.0
	var closeup := view == "wash-release"
	var first := 119 if closeup else 118
	var prior_draw := 0
	for tick in range(1, 122 if closeup else 123):
		if not closeup and tick > first:
			await process_frame
		game.animation_time += DT
		game._animate_staff(DT)
		game.illustration.update_motion(DT)
		if tick < first:
			continue
		observer.paints.clear()
		var before := Engine.get_frames_drawn()
		var completed: int
		if closeup or tick == first:
			completed = await _completed_frame(game.illustration, before)
		else:
			# One native draw per successive service step after the camera has settled.
			before = prior_draw
			game.illustration.queue_redraw()
			await RenderingServer.frame_post_draw
			completed = Engine.get_frames_drawn()
		prior_draw = completed
		var remaining: int = game.dishwashing.count_at(sink.id)
		var name := "turn-%d-dishes-%d-step-%d.png" % [turn, count, tick]
		if (completed <= before or observer.paints.is_empty() or game.save_requests != 0
				or game.dishwashing.completed != int(tick >= 120) or remaining != count - int(tick >= 120)
				or worker.art_contact != (remaining > 0) or worker.art_target_id != (sink.id if remaining else -1)
				or (tick == 120 and (worker.job_kind != "" or worker.art_action != ("washing" if remaining else "idle")))
				or (tick == 121 and remaining and worker.job_dish_id != 2)):
			push_error("Missing wash transition at %s" % name)
			return false
		if not closeup and ((view == "wash-normal" and not is_equal_approx(game.illustration.zoom, 1.0))
				or (tick > 120 and worker.art_action != ("washing" if remaining else "walking"))):
			push_error("Wrong service view or follow-through at %s" % name)
			return false
		for paint in observer.paints:
			if not paint.native_target or paint.action != worker.art_action or (tick <= 120 and paint.back != (turn == 0)):
				push_error("Wrong cleaner paint at %s" % name)
				return false
		var path := folder.path_join(name)
		var image := root.get_texture().get_image()
		if not is_instance_valid(image) or image.is_empty() or image.get_size() != root.size or image.save_png(path) != OK:
			return false
		frames.append({"file": name, "sha256": FileAccess.get_sha256(path), "completed_draw_frame": completed,
			"turn": turn, "initial_dishes": count, "step_60hz": tick, "remaining": remaining, "sink_id": sink.id,
			"completed": game.dishwashing.completed, "job": worker.job_kind, "dish": worker.job_dish_id,
			"action": worker.art_action, "contact": worker.art_contact, "target": worker.art_target_id,
			"position": _pair(worker.pos), "paints": observer.paints.duplicate(true)})
		if not closeup:
			var art = game.illustration
			frames.back().camera = {"zoom": art.zoom, "ui_scale": art.ui_scale, "tile": _pair(art.tile),
				"cleaner_pixels": _pair(art.iso(worker.pos.x, worker.pos.y))}
	return true


func _wash_release(output: String, revision: String, view: String) -> bool:
	var folder := output.path_join(view)
	if DirAccess.make_dir_absolute(folder) != OK:
		return false
	var frames := []
	for setup in [[0, 1], [2, 1], [0, 2]]:
		seed(574)
		var game := GeneratedMain.new()
		var valid := await _wash_case(game, setup[0], setup[1], folder, frames)
		await _dispose_game(game)
		if not valid:
			return false
	var tree := output.get_base_dir().path_join("source-tree.txt")
	var receipt := FileAccess.open(folder.path_join("wash.json"), FileAccess.WRITE)
	if receipt == null:
		return false
	receipt.store_string(JSON.stringify({"source_revision": revision, "fixture_sha256": FileAccess.get_sha256(FIXTURE),
		"source_tree": FileAccess.get_file_as_string(tree).strip_edges() if FileAccess.file_exists(tree) else "UNKNOWN",
		"main_sha256": FileAccess.get_sha256("res://scripts/main.gd"), "engine": Engine.get_version_info().string,
		"display": DisplayServer.get_name(), "adapter": RenderingServer.get_video_adapter_name(),
		"seed": 574, "viewport": [root.size.x, root.size.y], "frames": frames}, "  "))
	receipt.close()
	return true


# Same synthetic v17 cafe twice: pause just before pickup or after the waiter takes the cup.
# Only startup changes. Production viewport input, Apply, service, art and payment stay in charge.
const PICKUP_SAVE := "res://tests/fixtures/drink-pickup-v17.json"
const PICKUP_REGION := Rect2i(704, 272, 384, 256)
const PICKUP_DT := 0.1


class PickupGame extends GeneratedMain:
	var source := PICKUP_SAVE

	func _load_startup():
		save_writes_suppressed = true
		fresh_start = false
		save_recovery_blocked = not model.load_save(source)


func _pointer(events: Array, point: Vector2, action: String) -> void:
	var event
	if action in ["move", "drag"]:
		event = InputEventMouseMotion.new()
	else:
		event = InputEventMouseButton.new()
		event.button_index = MOUSE_BUTTON_LEFT
		event.pressed = action == "down"
	event.position = point
	event.global_position = point
	event.button_mask = MOUSE_BUTTON_MASK_LEFT if action in ["down", "drag"] else 0
	events.append([action, _pair(point)])
	root.push_input(event, true)


func _click(events: Array, control: Button) -> void:
	var point := control.get_global_rect().get_center()
	for action in ["move", "down", "up"]:
		_pointer(events, point, action)


func _pickup_frame(path: String, full: bool, actor, prior: int) -> Dictionary:
	var done: int
	if prior < 0:
		done = await _completed_frame(actor, 0)
	else:
		actor.queue_redraw()
		await RenderingServer.frame_post_draw
		done = Engine.get_frames_drawn()
	var image := root.get_texture().get_image()
	if done <= maxi(prior, 0) or not is_instance_valid(image) or image.is_empty() or image.get_size() != root.size:
		return {}
	if not full:
		image = image.get_region(PICKUP_REGION)
	if image.save_png(path) != OK:
		return {}
	return {"file": path.get_file(), "full": full, "draw": done, "sha256": FileAccess.get_sha256(path)}


func _pickup_move(game: PickupGame, output: String, revision: String, held: bool) -> bool:
	var folder := output.path_join("pickup-held" if held else "pickup-ready")
	if DirAccess.make_dir_absolute(folder) != OK:
		return false
	seed(540)
	root.add_child(game)
	game.set_process(false)
	game.illustration.set_process(false)
	var model = game.model
	if (game.save_recovery_blocked or not game.save_writes_suppressed or model.loaded_save_version != 17
			or game.paused or game.editing or game.cafe_intro.active or model.customers.size() != 1):
		return false
	var worker: Dictionary = game.staff_states[1]
	var order: Dictionary = game.service_guests[1]
	var payments := []
	model.meal_completed.connect(func(id, amount): payments.append([id, amount]))
	for step in (6 if held else 0):
		game._process(PICKUP_DT)
	var owner := "staff" if held else "station"
	var payload := "drink" if held else "none"
	if (worker.art_action != "collecting_drink" or worker.art_target != Vector2(9.5, 1.5)
			or worker.art_contact != held or worker.art_payload != payload or order.drink_owner != owner):
		return false
	var elapsed: float = worker.job_elapsed
	var actor = game.illustration
	var events := []
	var frames := []
	var prior := -1
	var custody := [owner]
	var source := Vector2.ZERO
	var target := Vector2.ZERO
	# Record every 100 ms step in the transition, without moving or zooming the camera.
	# After the clip continue the same order to one real table delivery and checkout.
	for tick in 500:
		if tick < 54:
			await process_frame
		match tick:
			0: _click(events, game.pause_button)
			8: _click(events, game.edit_button)
			14:
				source = actor.iso(9.5, 1.5)
				target = actor.iso(6.5, 1.5)
				_pointer(events, source, "move")
				_pointer(events, source, "down")
			15: _pointer(events, source.lerp(target, 0.5), "drag")
			16: _pointer(events, target, "drag")
			17: _pointer(events, target, "up")
			23: _click(events, game.edit_button)
			39: _click(events, game.pause_button)
		game._process(PICKUP_DT)
		var station: Dictionary = model.get_item(2)
		if (game.paused != (tick < 39) or game.editing != (tick >= 8 and tick < 23)
				or station.is_empty() or station.x != (9 if tick < 17 else 6) or station.z != 1):
			return false
		if tick < 39 and (worker.station_id != 2 or worker.job_elapsed != elapsed or worker.art_payload != payload
				or order.drink_owner != owner or model.coins != 990 or model.served != 0):
			return false
		if tick == 39 and (worker.art_target_id != 2 or worker.art_target != Vector2(6.5, 1.5)):
			return false
		var delivery: bool = order.drink_owner == "table" and custody.back() != "table"
		if order.drink_owner != custody.back():
			custody.append(order.drink_owner)
		if tick < 54 or delivery or model.served:
			if tick >= 54:
				await process_frame
			actor._process(PICKUP_DT)
			var full: bool = tick in [0, 19, 31, 40] or tick >= 54
			var frame := await _pickup_frame(folder.path_join("%03d.png" % tick), full, actor, prior)
			if frame.is_empty():
				return false
			prior = frame.draw
			frame.merge({"tick": tick, "events": events.size(), "machine": [station.x, station.z],
				"paused": game.paused, "editing": game.editing, "owner": order.drink_owner,
				"action": worker.art_action, "target_id": worker.art_target_id, "target": _pair(worker.art_target),
				"payload": worker.art_payload, "contact": worker.art_contact, "pos": _pair(worker.pos),
				"zoom": actor.zoom, "pan": _pair(actor.pan_offset), "coins": model.coins, "served": model.served})
			frames.append(frame)
		if model.served:
			break
	var expected := ["staff", "table", "cleared"] if held else ["station", "staff", "table", "cleared"]
	if custody != expected or payments != [[1, 200]] or model.total_earned != 200 or model.served != 1:
		return false
	var receipt := FileAccess.open(folder.path_join("pickup.json"), FileAccess.WRITE)
	if receipt == null:
		return false
	receipt.store_string(JSON.stringify({"revision": revision, "main_sha256": FileAccess.get_sha256("res://scripts/main.gd"),
		"fixture_sha256": FileAccess.get_sha256(FIXTURE), "input_sha256": FileAccess.get_sha256(PICKUP_SAVE),
		"engine": Engine.get_version_info().string, "display": DisplayServer.get_name(),
		"adapter": RenderingServer.get_video_adapter_name(), "viewport": [root.size.x, root.size.y],
		"region": [PICKUP_REGION.position.x, PICKUP_REGION.position.y, PICKUP_REGION.size.x, PICKUP_REGION.size.y],
		"step_seconds": PICKUP_DT, "player_save_used": false, "worker": 1, "machine": 2, "payments": payments,
		"custody": custody, "inputs": events, "frames": frames}, "  "))
	receipt.close()
	return true


# A disposable checkpoint shared only by the paired native calibration processes.
static func pickup_slot(revision: String, held: bool) -> String:
	var data := OS.get_environment("XDG_DATA_HOME")
	if not data.is_absolute_path() or not "saveguard" in data or not OS.get_user_data_dir().begins_with(data + "/"):
		return ""
	return data.path_join("stored-%s-%s.json" % [revision, "held" if held else "ready"])


static func write_pickup_receipt(folder: String, revision: String, slot: String, frames: Array, payments: Array) -> bool:
	var receipt := FileAccess.open(folder.path_join("storage.json"), FileAccess.WRITE)
	if not receipt:
		return false
	receipt.store_string(JSON.stringify({"revision": revision, "main_sha256": FileAccess.get_sha256("res://scripts/main.gd"),
		"fixture_sha256": FileAccess.get_sha256(FIXTURE),
		"neutral_sha256": FileAccess.get_sha256("res://tests/geometry_qa/capture_neutral_calibration.gd"),
		"input_sha256": FileAccess.get_sha256(PICKUP_SAVE), "checkpoint_sha256": FileAccess.get_sha256(slot),
		"process": OS.get_process_id(), "display": DisplayServer.get_name(), "engine": Engine.get_version_info().string,
		"adapter": RenderingServer.get_video_adapter_name(), "step_seconds": PICKUP_DT, "player_save_used": false,
		"payments": payments, "frames": frames}, "  "))
	receipt.close()
	return true


func _reopen_pickup(game: PickupGame, output: String, revision: String, held: bool) -> bool:
	var folder := output.path_join("reopened-held" if held else "reopened-ready")
	game.source = pickup_slot(revision, held)
	var original := FileAccess.get_sha256(game.source)
	seed(540)
	root.add_child(game)
	game.set_process(false)
	game.illustration.set_process(false)
	var model = game.model
	if (original.is_empty() or root.size != Vector2i(1360, 880) or game.save_recovery_blocked or not game.save_writes_suppressed
			or model.loaded_save_version != 17 or game.paused or game.editing or game.cafe_intro.active
			or model.stored_ids("beverage") != [2] or model.get_item(15).paid_cost != 160 or model.coins != 990
			or model.served or model.customers.size() != 1 or DirAccess.make_dir_absolute(folder) != OK):
		return false
	var worker: Dictionary = game.staff_states[1]
	var order: Dictionary = game.service_guests[1]
	if (worker.station_id != 15 or worker.job_token != 1 or worker.art_target_id != 15
			or order.drink_station_id != 15 or order.drink_target_id != (-1 if held else 15)
			or order.drink_staff_index != (1 if held else -1) or not is_equal_approx(worker.job_elapsed, 0.6 if held else 0.0)):
		return false
	var payments := []
	model.meal_completed.connect(func(id, amount): payments.append([id, amount]))
	var custody := []
	var frames := []
	var prior := -1
	var paid := -1
	for tick in 500:
		if tick > 0:
			game._process(PICKUP_DT)
		var change: bool = custody.is_empty() or custody.back() != order.drink_owner
		if change:
			if (order.drink_owner == "staff" and order.drink_staff_index != 1
					or order.drink_owner == "table" and order.drink_target_id != 6):
				return false
			custody.append(order.drink_owner)
		if model.served and paid < 0:
			paid = tick
		if not change and tick != paid and (paid < 0 or tick != paid + 3):
			continue
		await process_frame
		game.illustration._process(PICKUP_DT)
		var frame := await _pickup_frame(folder.path_join("%03d.png" % tick), true, game.illustration, prior)
		if frame.is_empty():
			return false
		prior = frame.draw
		frame.merge({"tick": tick, "owner": order.drink_owner, "carrier": order.drink_staff_index,
			"recipient": order.drink_target_id, "action": worker.art_action, "target": worker.art_target_id,
			"payload": worker.art_payload, "served": model.served, "coins": model.coins, "wages": model.total_wages_paid})
		frames.append(frame)
		# Dish pickup is independent of the register. Keep its real timing, even after payment.
		if paid >= 0 and tick >= paid + 3 and order.drink_owner == "cleared":
			break
	var expected := ["staff", "table", "cleared"] if held else ["station", "staff", "table", "cleared"]
	return (FileAccess.get_sha256(game.source) == original and custody == expected
		and payments == [[1, 200]] and model.served == 1 and model.total_earned == 200
		and model.coins + model.total_wages_paid == 1240 and model.stored_ids("beverage") == [2]
		and write_pickup_receipt(folder, revision, game.source, frames, payments))


# Original four-way staff route. Only the empty-handed test observer can
# consume this derived page. No actor metadata is added to the game or save.
class FoxPreview:
	const Frames = preload("res://scripts/rendering/asset_frames.gd")
	const PAGE = "res://tests/fixtures/fox-waiter-straight.png"
	const DIGEST = "c524b19b4fca9ad510f566a89d037173a0a96f15031005eaf5447f6e160186f1"
	const MODEL = {"art_species": "test-fox", "role": "waiter", "art_shirt": "uniform"}
	const FACES = ["FR", "FL", "BR", "BL"]
	const STEP = .72 / 24.0
	var bank = Frames.new()
	var original
	var tick := 0
	var distance := 0.0
	var enabled := false
	var called := -1
	var receiver
	var key := ""

	static func selected(t: int) -> bool:
		# Two independent, continuous straight sections; do not include or synthesize the turn.
		return (424 <= t and t <= 489) or (496 <= t and t <= 519) or t == 570

	func load_sheet() -> bool:
		if FileAccess.get_sha256(PAGE) != DIGEST:
			return false
		var cells := {}
		var directions := []
		# Each facing has 24 walking frames and a separate authored idle.
		for face in FACES:
			var walk := []
			var clips := {"walking/art_shirt=uniform/role=waiter": {"clock": "stride", "steps": walk}}
			for i in 25:
				var name := "%s/%02d" % [face, i]
				var n := cells.size()
				var pos := Vector2(n % 10, floori(n / 10.0)) * 224
				cells[name] = {"region": Rect2(pos, Vector2(224, 224)), "pivot": Vector2(112, 168), "pixels_per_unit": 2.0}
				var frame := {"duration": STEP, "layers": [{"slot": "body", "cell": name}]}
				if i == 24:
					clips["idle"] = {"clock": "progress", "steps": [frame]}
					clips["standby/art_shirt=uniform/role=waiter"] = clips["idle"]
				else:
					walk.append(frame)
			directions.append(clips)
		var page := {"png": FileAccess.get_file_as_bytes(PAGE), "cells": cells}
		var actor := {"id": MODEL.art_species, "version": 1, "footprint": Vector2i.ONE, "directions": directions}
		if not bank.load_pack({"format": 1, "pages": [page], "assets": [actor]}):
			return false
		for turn in 4:
			for i in 25:
				var parts = bank.actor_layers(MODEL, true, turn >= 2, turn % 2 == 1,
						"walking" if i < 24 else "standby", i < 24, false, "none", 0., (i + .5) * STEP, 0.)
				if parts.size() != 1 or parts[0].cell != bank.cells["%s/%02d" % [FACES[turn], i]]:
					return false
		return bank.actor_layers(MODEL, true, false, false, "walking", true, false, "drink", 0., 0., 0.).is_empty()

	func draw(artist, at, species, back, moving, phase, staff, profile, settings):
		if (not selected(tick) or not staff or settings.role != "waiter" or species != 1 or profile
				or at != Vector2.ZERO or settings.payload != "none" or settings.tool != "none"
				or settings.get("reach_overlay", false) or settings.get("hide_reach", false)
				or settings.has("outfit") or settings.has("headwear") or artist.capture_render_contacts):
			return original.draw(artist, at, species, back, moving, phase, staff, profile, settings)
		var person = artist.game.staff_states[1]
		var mirror: bool = settings.mirror < 0
		var face = FACES[(2 if back else 0) + int(mirror)]
		var expected = ("FR" if tick < 496 else "FL") if moving else "BR"
		if (face != expected or moving != (tick < 570) or settings.action != ("walking" if moving else "standby")
				or not person.on_duty or person.job_kind != "" or person.art_contact or artist.game.wall_detail
				or person.has("art_species") or person.has("art_shirt")):
			return original.draw(artist, at, species, back, moving, phase, staff, profile, settings)
		called = tick
		receiver = artist.native_draw_target
		if not enabled:
			return original.draw(artist, at, species, back, moving, phase, staff, profile, settings)
		var parts = bank.actor_layers(MODEL, true, back, mirror, settings.action, moving, false, "none", 0., distance + STEP / 2., 0.)
		key = "%s/%02d" % [face, posmod(roundi(distance / STEP), 24) if moving else 24]
		if parts.size() != 1 or parts[0].cell != bank.cells[key]:
			called = -1
			return original.draw(artist, at, species, back, moving, phase, staff, profile, settings)
		var cell = parts[0].cell
		var rect: Rect2 = cell.bounds
		# The walk cycle is rooted at the actual foot, not the upper-body lead.
		if moving:
			var pos = artist._render_position("staff_1", person.pos)
			rect.position += (artist.iso(person.pos.x, person.pos.y) - artist.iso(pos.x, pos.y)) / (artist.ui_scale * artist.zoom)
		# The four faces are individually authored. Cancel the parent's reflection once.
		var prior = artist._art_transform
		if mirror:
			artist._set_art_matrix(prior.scaled_local(Vector2(-1, 1)))
		artist.art_draw_texture_rect_region(cell.texture, rect, cell.region)
		if mirror:
			artist._set_art_matrix(prior)
		# Empty hands only. No hand-contact or grip qualification.
		return {"near_hand": Vector2.ZERO, "carry": Vector2.ZERO}

	func visible(target: Vector2) -> bool:
		if (called != tick or not is_instance_valid(receiver) or not receiver.is_visible_in_tree()
				or receiver.painted_revision != receiver.paint_revision):
			return false
		if not enabled:
			return true
		if receiver.shape_cursor != 1:
			return false
		var shape = receiver.shapes[0]
		var cell = bank.cells[key]
		var xf = shape.get_global_transform_with_canvas()
		return (shape.is_visible_in_tree() and shape.draw_method == &"draw_texture_rect_region"
				and shape.painted_revision == shape.paint_revision and shape.draw_arguments[0] == cell.texture
				and shape.draw_arguments[2] == cell.region and xf.determinant() > 0
				and (xf * (shape.draw_arguments[1].position - cell.bounds.position)).distance_to(target) < .002)


func _fox_draw_tick(view) -> void:
	view.queue_redraw()
	await RenderingServer.frame_post_draw
	await process_frame


func _fox_screen(file: String, point: Vector2) -> Dictionary:
	var image := root.get_texture().get_image()
	if image == null or image.get_size() != Vector2i(1360, 880):
		return {}
	var area := Rect2i(Vector2i(point.round()) - Vector2i(88, 120), Vector2i(176, 160))
	if not Rect2i(Vector2i.ZERO, image.get_size()).encloses(area):
		return {}
	var detail := file.get_basename() + "-detail.png"
	if image.save_png(file) != OK or image.get_region(area).save_png(detail) != OK:
		return {}
	return {"file": file.get_file(), "sha256": FileAccess.get_sha256(file), "draw": Engine.get_frames_drawn(),
			"detail": detail.get_file(), "detail_sha256": FileAccess.get_sha256(detail), "crop": [area.position.x, area.position.y, 176, 160]}


func _fox_pass(game: PickupGame, observer: FoxPreview, folder: String) -> Array:
	seed(540)
	root.size = Vector2i(1360, 880)
	root.add_child(game)
	var view = game.illustration
	game.set_process(false)
	view.set_process(false)
	game.tutorial.set_process(false)
	for frame in 8:
		await process_frame
	game._update_ui()
	view.update_projection()
	if (game.save_recovery_blocked or not game.save_writes_suppressed or game.model.loaded_save_version != 17
			or game.fresh_start or game.cafe_intro.active or game.staff_states[1].role != "waiter"
			or game.staff_states.filter(func(s): return s.role == "waiter").size() != 1):
		return []
	observer.original = view.directional_character
	view.directional_character = observer
	view.update_motion(0.)
	var name := "preview" if observer.enabled else "original"
	var rows := []
	var previous: Vector2 = game.staff_states[1].pos
	for tick in range(1, 571):
		game._process(1. / 60.)
		view._process(1. / 60.)
		var actor = game.staff_states[1]
		var step: Vector2 = actor.pos - previous
		observer.tick = tick
		observer.distance += previous.distance_to(actor.pos)
		previous = actor.pos
		if not FoxPreview.selected(tick):
			if tick % 48 == 0 or tick == 491:
				await process_frame
			continue
		var velocity := Vector2(.03, 0) if tick < 496 else (Vector2(0, .03) if tick < 570 else Vector2.ZERO)
		if not step.is_equal_approx(velocity) or game.paused or game.editing or game.model.coins != 990:
			return []
		await _fox_draw_tick(view)
		var anchor = actor.pos if tick < 570 else view._render_position("staff_1", actor.pos)
		var point: Vector2 = view.get_global_transform_with_canvas() * view.iso(anchor.x, anchor.y)
		if not observer.visible(point):
			push_error("Unbound fox frame: %s at %d" % [name, tick])
			return []
		var image := _fox_screen(folder.path_join("%s-%d.png" % [name, tick]), point)
		if image.is_empty():
			return []
		rows.append({"tick": tick, "world": _pair(actor.pos), "foot": _pair(point), "action": actor.art_action,
				"origin": _pair(view.origin), "zoom": view.zoom, "ui_scale": view.ui_scale, "balance": game.model.coins,
				"cell": observer.key, "order": observer.receiver.draw_order, "capture": image})
	view.directional_character = observer.original
	return rows


func _fox_compare(output: String, revision: String) -> bool:
	var source := FileAccess.get_sha256(PICKUP_SAVE)
	var folder := output.path_join("fox-four-way")
	if (source != "649b481dcab196779937afecae425c8e21715f9c7cd9e2806f73d473e9582fba"
			or DirAccess.make_dir_absolute(folder) != OK):
		return false
	var cases := []
	for enabled in [false, true]:
		var observer := FoxPreview.new()
		observer.enabled = enabled
		if enabled and not observer.load_sheet():
			return false
		var sample := PickupGame.new()
		var rows := await _fox_pass(sample, observer, folder)
		await _dispose_game(sample)
		if rows.size() != 91 or FileAccess.get_sha256(PICKUP_SAVE) != source:
			return false
		cases.append(rows)
	for i in cases[0].size():
		var before = cases[0][i]
		var after = cases[1][i]
		for field in ["tick", "world", "foot", "action", "origin", "zoom", "ui_scale", "balance", "order"]:
			if before[field] != after[field]:
				return false
		if before.capture.detail_sha256 == after.capture.detail_sha256:
			return false
	var receipt := FileAccess.open(folder.path_join("readback.json"), FileAccess.WRITE)
	if receipt == null:
		return false
	receipt.store_string(JSON.stringify({"revision": revision, "source": source, "page": FoxPreview.DIGEST,
			"staff_index": 1, "display": DisplayServer.get_name(), "viewport": [1360, 880],
			"original": cases[0].filter(func(row): return row.tick in [444, 508, 570]),
		"preview": cases[1].filter(func(row): return row.tick in [444, 508, 570]),
		"motion": {"ticks_per_second": 60, "inclusive": [[424, 489], [496, 519]],
			"original": cases[0].slice(0, -1), "preview": cases[1].slice(0, -1)}}, "  "))
	receipt.close()
	return true
