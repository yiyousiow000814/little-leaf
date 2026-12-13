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
