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
	if not await _ring_comparison(output, revision):
		push_error("Could not capture the stock cleanup ring and replay controls")
		quit(1)
		return
	var service_game := StoveGame.new()
	var stove_ok := await _stove_service(service_game, output, revision)
	await _dispose_game(service_game)
	if not stove_ok:
		push_error("Could not capture the natural single-stove handoff")
		quit(1)
		return
	seed(611)
	var arrival := GeneratedMain.new()
	var arrival_ok := await _seat_approach(arrival, output, revision)
	await _dispose_game(arrival)
	if not arrival_ok:
		push_error("Could not keep the approaching diner on the original chair leg")
		quit(1)
		return
	seed(611)
	var checkout := GeneratedMain.new()
	var captured: bool = await _register_turn_review(checkout, output, revision)
	await _dispose_game(checkout)
	if not captured:
		push_error("Could not verify payment after a paused register turn")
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


# Diagnostic only: submit the stock painter through the normal retained WorldShape
# path. Bypass scene composition, not the geometry, painter order or alpha.
class RingProbe extends "res://scripts/rendering/illustrated_cafe.gd":
	func _ready() -> void:
		set_process(false)
		texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR

	func _draw() -> void:
		pass

	func sample(cleanup, unit: int, tick: int, size: Vector2i) -> bool:
		tile = Vector2(39, 19.5) * unit
		ui_scale = float(unit)
		zoom = 1.0
		origin = Vector2(size) * 0.5 - Vector2(-2 * tile.x, 11 * tile.y)
		var center := iso(4.5, 6.5)
		if center != Vector2(size) * 0.5:return false
		canvas_stream.begin(self, true)
		for row in 2:
			art_transform(Vector2(0, row * size.y))
			cleanup._ring(self, center, ui_scale * zoom, tick / 60.0)
		_finish_native_objects()
		canvas_stream.finish()
		return _visible_shapes.size() == (72 if tick >= 17 and tick <= 58 else 0)


func _ring_view(size: Vector2i) -> SubViewport:
	var view := SubViewport.new()
	view.size = Vector2i(size.x, 2 * size.y)
	view.transparent_bg = true
	view.disable_3d = true
	view.msaa_2d = root.msaa_2d
	view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(view)
	# Top: transparent. Bottom: the same polygons against contrasting opaque values.
	for index in 2:
		var base := ColorRect.new()
		base.size = Vector2(size.x * 0.5, size.y)
		base.position = Vector2(index * base.size.x, size.y)
		base.color = Color("664937") if index == 0 else Color("e3d1ac")
		view.add_child(base)
	return view


func _ring_comparison(output: String, revision: String) -> bool:
	var folder := output.path_join("cleanup-ring")
	if DirAccess.make_dir_absolute(folder) != OK:return false
	if root.size != Vector2i(1360, 880) or RenderingServer.get_current_rendering_method() != "gl_compatibility":return false
	var cleanup = preload("res://scripts/gameplay/cafe_manual_cleanup.gd").new(self)
	var frames := []
	for unit in [1, 4]:
		var size := Vector2i(60, 44) * int(unit)
		var clear := Rect2i(Vector2i.ZERO, size)
		var ground := Rect2i(Vector2i(0, size.y), size)
		var original := _ring_view(size)
		var emitter := RingProbe.new()
		original.add_child(emitter)
		var replay := _ring_view(size)
		var ink := CanvasItemMaterial.new()
		ink.blend_mode = CanvasItemMaterial.BLEND_MODE_PREMULT_ALPHA
		var sprites: Array[Sprite2D] = []
		for row in 2:
			var sprite := Sprite2D.new()
			sprite.centered = false
			sprite.position.y = row * size.y
			sprite.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
			sprite.material = ink
			replay.add_child(sprite)
			sprites.append(sprite)
		# Bracket the 42 source samples with a clear frame on each side.
		for tick in range(16, 60):
			if not emitter.sample(cleanup, unit, tick, size):return false
			if await _completed_frame(emitter, 0) <= 0:return false
			var direct := original.get_texture().get_image()
			if direct == null or direct.get_size() != original.size or direct.get_format() != Image.FORMAT_RGBA8:return false
			var ring := direct.get_region(clear)
			var used := ring.get_used_rect()
			if tick in [16, 59] and used.has_area():return false
			# At tick 58, alpha can quantize to zero. Keep the actual bytes.
			if tick >= 17 and tick < 58 and not used.has_area():return false
			if used.has_area() and not clear.grow(-1).encloses(used):return false
			var decoded := Image.new()
			if decoded.load_png_from_buffer(ring.save_png_to_buffer()) != OK or decoded.get_data() != ring.get_data():return false
			var texture := ImageTexture.create_from_image(decoded)
			for sprite in sprites:sprite.texture = texture
			if await _completed_frame(sprites[0], 0) <= 0:return false
			var pasted := replay.get_texture().get_image()
			if pasted == null or pasted.get_size() != direct.get_size() or pasted.get_format() != direct.get_format():return false
			var file := "%dx-%02d.png" % [unit, tick]
			var path := folder.path_join(file)
			var pair := Image.create_empty(size.x * 2, size.y * 2, false, Image.FORMAT_RGBA8)
			pair.blit_rect(direct, Rect2i(Vector2i.ZERO, original.size), Vector2i.ZERO)
			pair.blit_rect(pasted, Rect2i(Vector2i.ZERO, replay.size), Vector2i(size.x, 0))
			if pair.save_png(path) != OK:return false
			frames.append({"file": file, "sha256": FileAccess.get_sha256(path), "tick": tick,
				"unit": unit, "pivot": [size.x * 0.5, size.y * 0.5],
				"clear_equal": ring.get_data() == pasted.get_region(clear).get_data(),
				"ground_equal": direct.get_region(ground).get_data() == pasted.get_region(ground).get_data()})
			if tick == 32:
				sprites[0].position.x = 1.0
				if await _completed_frame(sprites[0], 0) <= 0:return false
				if replay.get_texture().get_image().get_region(clear).get_data() == ring.get_data():return false
				sprites[0].position.x = 0.0
		original.queue_free()
		replay.queue_free()
		await process_frame
	var receipt := FileAccess.open(folder.path_join("observations.json"), FileAccess.WRITE)
	if receipt == null:return false
	receipt.store_string(JSON.stringify({"source_revision": revision, "fixture_sha256": FileAccess.get_sha256(FIXTURE),
		"painter_sha256": FileAccess.get_sha256("res://scripts/gameplay/cafe_manual_cleanup.gd"),
		"engine": Engine.get_version_info().string, "display": DisplayServer.get_name(), "adapter": RenderingServer.get_video_adapter_name(),
		"renderer": RenderingServer.get_current_rendering_method(), "viewport": [root.size.x, root.size.y], "msaa_2d": root.msaa_2d,
		"scope": "Left: stock. Right: premultiplied replay. Top: clear. Bottom: split background. Not gameplay.",
		"hz": 60, "floor": [4.5, 6.5], "one_pixel_shift_detected": true, "frames": frames}, "  "))
	receipt.close()
	return true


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
				# Grab the exposed cabinet, not the adjacent sink over its floor anchor.
				source = actor.iso(9.5, 1.5, 18.0)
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

# Follow one normal order. Both painters see the identical frozen simulation,
# not two separately timed restaurants. The extra gallery has no player data.
const StoveArt = preload("res://scripts/rendering/asset_stove.gd")


class StoveGame extends GeneratedMain:
	var completion: Array = []
	# Retained station slots can reuse the original painter callback across
	# captures. Keep that painter alive for this entire restaurant.
	var original_furniture := Furniture.new()
	var fixed_patches := {}

	func _load_startup():
		super._load_startup()
		fresh_start = true

	func _finish_stove_meal(worker: Dictionary, record: Dictionary, station: Dictionary):
		if completion.is_empty():
			completion = [int(record.guest.id), int(record.token), int(station.id), record.plate_owner, float(worker.job_elapsed)]
		super._finish_stove_meal(worker, record, station)


func _hash_region(data: PackedByteArray) -> PackedByteArray:
	var digest := HashingContext.new()
	digest.start(HashingContext.HASH_SHA256)
	digest.update(data)
	return digest.finish()


func _stove_pair(game: StoveGame, folder: String, key: String, frames: Array) -> bool:
	var art = game.illustration
	var painter = art.furniture_art
	if painter != game._stove_art:return false
	var local_frame := Rect2i(Vector2i(art.iso(8.5, 1.5)) - Vector2i(40, 68), Vector2i(80, 86))
	var old_pixels: PackedByteArray
	var control = game.original_furniture
	control.cache_enabled = painter.cache_enabled
	var record: Dictionary = game.service_guests[1]
	var state := JSON.stringify(game._current_service_snapshot(), "", true, true).sha256_text()
	for style in ["original", "stove-b"]:
		art.furniture_art = control if style == "original" else painter
		var completed := await _completed_frame(art, 0)
		if completed <= 0 or not art.tile.is_equal_approx(Vector2(39, 19.5)):return false
		var path := folder.path_join(key + "-" + style + ".png")
		var image := root.get_texture().get_image()
		if image.get_size() != root.size or image.save_png(path) != OK:return false
		# Unobstructed material below the pan and on the two neighboring
		# stations must stay visible. Both painters share the neighbors.
		var patches := {
			style: Rect2i(Vector2i(art.iso(8.5, 1.5)) + Vector2i(-13, -5), Vector2i(11, 7)),
			"machine": Rect2i(Vector2i(art.iso(9.5, 1.5)) + Vector2i(3, -41), Vector2i(14, 15)),
			"sink": Rect2i(Vector2i(art.iso(10.5, 1.5)) + Vector2i(2, -15), Vector2i(11, 15)),
		}
		for slot in patches:
			var sample := image.get_region(patches[slot]).get_data()
			if not game.fixed_patches.has(slot):game.fixed_patches[slot] = sample
			elif sample != game.fixed_patches[slot]:return false
		var pixels := image.get_region(local_frame).get_data()
		if style == "original":old_pixels = pixels
		elif pixels == old_pixels:return false
		if state != JSON.stringify(game._current_service_snapshot(), "", true, true).sha256_text():return false
		frames.append({"file": path.get_file(), "sha256": FileAccess.get_sha256(path), "draw": completed,
			"order": [record.guest.id, record.token], "owner": record.plate_owner, "state": state,
			"station": record.plate_target_id, "heat": art._stove_heat_state(1), "time": game.animation_time,
			"paused": game.paused, "stove_region_sha256": _hash_region(pixels).hex_encode(),
			"foot": _pair(art.iso(8.5, 1.5)), "tile": _pair(art.tile), "chef": game.staff_states[0].art_action})
	return true


func _stove_service(game: StoveGame, output: String, revision: String) -> bool:
	seed(540)
	var folder := output.path_join("stove-service")
	if DirAccess.make_dir_absolute(folder) != OK:return false
	root.add_child(game)
	var art = game.illustration
	game.set_process(false)
	art.set_process(false)
	game.tutorial.set_process(false)
	game.cafe_intro.finish()
	game.settings_controls.sfx_enabled = false
	game.paused = false
	art.pan_offset = Vector2.ZERO
	art.update_projection()
	art.zoom = 1.0 / art.ui_scale
	art.update_projection()
	if not art.furniture_art is StoveArt or not game.model.set_operating_open(true):return false
	var stove: Dictionary = game.model.get_item(1)
	if [stove.kind, stove.x, stove.z, stove.rot] != ["stove", 8, 1, 0]:return false

	var frames: Array = []
	var payments: Array = []
	game.model.meal_completed.connect(func(id, amount): payments.append([id, amount]))
	# Advance the real service to the work interval. Never set a worker's clock.
	# Sample every service tick so a six-tick batch cannot skip the exact heat target.
	for tick in 4800:
		game._process(1.0 / 60.0)
		if not art._stove_heat_state(1).is_empty():break
	if art._stove_heat_state(1).is_empty():return false
	var order: Dictionary = game.service_guests[1]
	if order.plate_owner != "kitchen" or order.meal_station_id != 1:return false
	for target in [1.0, 5.8, 44.5]:
		for tick in 2700:
			var heat: Dictionary = art._stove_heat_state(1)
			if heat.is_empty():return false
			if heat.elapsed >= target - .000001:break
			game._process(1.0 / 60.0)
		if absf(art._stove_heat_state(1).elapsed - target) > .000001:return false
		if not await _stove_pair(game, folder, "cook-" + str(target), frames):return false
	for tick in range(1, 38):
		game._process(1.0 / 60.0)
		art._update_cooking_motion(1.0 / 60.0)
		if tick == 27:
			# Pause at 44.950 s. Only the worker's motion envelope may decay.
			var clock: float = game.animation_time
			if absf(art._stove_heat_state(1).elapsed - 44.95) > .000001:return false
			if not await _stove_pair(game, folder, "pause-running", frames):return false
			game.pause_button.pressed.emit()
			if not game.paused:return false
			for beat in range(1, 21):
				game._process(1.0 / 60.0)
				art._update_cooking_motion(1.0 / 60.0)
				if beat in [1, 20]:
					if not await _stove_pair(game, folder, "pause-%02d" % beat, frames):return false
			game.pause_button.pressed.emit()
			if game.paused or game.animation_time != clock or art.cooking_motion_strength != 0.0:return false
			if absf(art._stove_heat_state(1).elapsed - 44.95) > .000001:return false
			if not await _stove_pair(game, folder, "pause-resume", frames):return false
		if tick < 30:
			if art._has_stove_output(1) or art._stove_heat_state(1).is_empty():return false
		else:
			if not art._has_stove_output(1) or not art._stove_heat_state(1).is_empty():return false
			if absf(art.furniture_art._release_age(art, 1) - (tick - 30)/60.0)>.00001:return false
		if tick in [5, 6, 19, 29, 30, 36, 37]:
			if not await _stove_pair(game, folder, "finish-%02d" % tick, frames):return false
	if game.completion.slice(0, 4) != [1, 1, 1, "kitchen"] or absf(game.completion[4] - 45.0) > .000001:return false
	for tick in 350:
		game._process(.1)
		if order.plate_owner == "staff":break
	if order.plate_owner != "staff" or art._has_stove_output(1) or order.plate_staff_index < 0:return false
	if not await _stove_pair(game, folder, "pickup", frames):return false
	for tick in 1200:
		game._process(.1)
		if not payments.is_empty():break
	if payments != [[1, 200]]:return false
	var file := FileAccess.open(folder.path_join("service.json"), FileAccess.WRITE)
	if file == null:return false
	file.store_string(JSON.stringify({"source_revision": revision, "fixture_sha256": FileAccess.get_sha256(FIXTURE),
		"main_sha256": FileAccess.get_sha256("res://scripts/main.gd"), "asset_sha256": FileAccess.get_sha256(StoveArt.PACK),
		"engine": Engine.get_version_info().string, "display": DisplayServer.get_name(),
		"adapter": RenderingServer.get_video_adapter_name(), "viewport": [root.size.x, root.size.y],
		"seed": 540, "completion": game.completion, "payments": payments, "frames": frames}, "  ", true, true))
	file.close()
	return true


func _seat_approach(game: GeneratedMain, output: String, revision: String) -> bool:
	var folder := output.path_join("seat-approach")
	if DirAccess.make_dir_absolute(folder) != OK:
		return false
	root.add_child(game)
	game.set_process(false)
	var art = game.illustration
	art.set_process(false)
	game.cafe_intro.finish()
	art.zoom = 1.0
	art.update_projection()
	var model = game.model
	if game.save_recovery_blocked or not game.save_writes_suppressed or game.editing or game.paused:
		return false
	var guest := {}
	for tick in 300:
		game._process(.1)
		if model.customers.size() != 1:
			continue
		var diner: Dictionary = model.customers[0]
		if diner.phase == "arriving" and not diner.route.is_empty() and diner.route_index == diner.route.size() - 1:
			art._process(.1)
			if Vector2(diner.x, diner.z).distance_to(diner.route[-1]) < .25:
				guest = diner.duplicate(true)
				break
	if guest.is_empty():
		return false
	var cell := Vector2i(7, 6)
	var plant_id: int = model._next_item_id
	var balance: int = model.coins
	var saves := game.save_requests
	var events := []
	var frames := []
	for stage in ["before", "applied", "seated"]:
		if stage == "applied":
			_click(events, game.edit_button)
			if not game.editing:
				return false
			await game.compact_ui.tray_tween.finished
			_click(events, game.category_buttons.Decor)
			await process_frame
			await process_frame
			_click(events, game.catalog_cards.plant)
			var point: Vector2 = art.iso(cell.x + .5, cell.y + .5)
			if game.selected_kind != "plant" or game._floor_cell(point) != cell or game.interaction._over_ui(point):
				return false
			for action in ["move", "down", "up"]:
				_pointer(events, point, action)
			_click(events, game.edit_button)
			if game.editing:
				return false
			await game.compact_ui.tray_tween.finished
			var plant: Dictionary = model.get_item(plant_id)
			if (plant.get("kind") != "plant" or Vector2i(plant.x, plant.z) != cell
					or model.coins != balance - plant.paid_cost or game.save_requests != saves + 1):
				return false
		elif stage == "seated":
			# Let the first seated pose settle without skipping the remaining approach.
			for tick in 5:
				game._process(.1)
				art._process(.1)
		if model.customers.size() != 1 or not is_equal_approx(art.zoom, 1.0):
			return false
		var current: Dictionary = model.customers[0]
		var pos := Vector2(current.x, current.z)
		var anchor: Vector2 = art._render_position("guest_%s" % current.id, pos)
		var seated: float = art.seat_blends.get(int(current.id), 0.0)
		if current.id != guest.id or current.table_id != guest.table_id or current.chair_id != guest.chair_id:
			return false
		if stage == "seated":
			if not current.seated or current.phase != "ordering" or pos != guest.route[-1] or seated < .99:
				return false
		elif (current.phase != "arriving" or pos != Vector2(guest.x, guest.z) or current.route != guest.route
				or current.route_index != guest.route_index or current.elapsed != guest.elapsed):
			return false
		var frame := await _pickup_frame(folder.path_join(stage + ".png"), true, art, -1)
		if frame.is_empty() or (not frames.is_empty() and frame.draw <= frames[-1].draw):
			return false
		frame.merge({"stage": stage, "id": current.id, "chair": current.chair_id,
			"position": _pair(pos), "seat": seated, "guest_px": _pair(art.iso(anchor.x, anchor.y)), "coins": model.coins})
		frames.append(frame)
	var file := FileAccess.open(folder.path_join("capture.json"), FileAccess.WRITE)
	if file == null or frames[0].guest_px != frames[1].guest_px:
		return false
	file.store_string(JSON.stringify({"source_revision": revision, "fixture_sha256": FileAccess.get_sha256(FIXTURE),
		"display": DisplayServer.get_name(), "zoom": art.zoom, "seed": 611, "player_save_used": false,
		"events": events, "frames": frames}, "  ", true, true))
	file.close()
	return true


# Preserve the neutral recorder's pointer and native-owner redraw semantics for this isolated run.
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


func _store_frame(game, path: String) -> Dictionary:
	if not await _redraw(game):
		return {}
	var image := root.get_texture().get_image()
	if not is_instance_valid(image) or image.get_size() != root.size or image.save_png(path) != OK:
		return {}
	return {"file": path.get_file(), "draw": Engine.get_frames_drawn(), "sha256": FileAccess.get_sha256(path)}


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
