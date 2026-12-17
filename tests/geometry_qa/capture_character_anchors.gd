extends SceneTree
## Opt-in native observation of one generated cafe before and during cooking.
## Records painter geometry. Frame completion alone gives no pixel ownership.

const MARKER := "GEOMETRY_QA_CHARACTER_ANCHORS"
const FIXTURE_ID := "generated-cafe-cooking"
const SAMPLE_COUNT := 13
const SAMPLE_STEP := 0.025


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


class AnchorObserver extends "res://scripts/rendering/directional_character_art.gd":
	const ACTOR_ANCHORS := [
		"near_shoulder", "far_shoulder", "near_hand", "far_hand",
		"near_hip", "far_hip", "near_foot", "far_foot", "near_shoe", "far_shoe",
	]
	const GRIP_ANCHORS := ["shoulder", "elbow", "hand", "wrist", "grip_target"]
	var observations: Array[Dictionary] = []
	var errors: Array[String] = []
	var sample_action := ""
	var request := 0
	var submitted_request := -1
	var submitted_process := -1

	func draw(artist: Node2D, at: Vector2, species: int, facing_back: bool,
			walking = false, phase = 0.0, staff = false, side_profile = false,
			settings: Dictionary = {}):
		var action := str(settings.get("action", "idle"))
		var on_phase := action == sample_action
		if sample_action == "neutral":
			on_phase = action in ["idle", "standby"] and not walking and (
				settings.get("payload", "none") == "none" and settings.get("tool", "none") == "none"
			)
		if not staff or not on_phase or str(settings.get("role", "")) != "chef":
			return super.draw(artist, at, species, facing_back, walking, phase, staff, side_profile, settings)

		var current_process := Engine.get_process_frames()
		if submitted_request != request or submitted_process != current_process:
			observations.clear()
			submitted_request = request
			submitted_process = current_process
		# Preserve incoming contact data separately from painter geometry.
		var inputs := settings.duplicate()
		var actual: Dictionary = super.draw(artist, at, species, facing_back, walking,
			phase, staff, side_profile, settings)

		var props := {
			"species_index": species,
			"role": "chef",
			"action": action,
			"facing_back": facing_back,
			"side_profile": side_profile,
			"mirror": float(inputs.get("mirror", 1.0)),
			"reach_overlay": bool(inputs.get("reach_overlay", false)),
			"hide_reach": bool(inputs.get("hide_reach", false)),
			"walking": walking,
			"motion_phase": phase,
			"position": _pair(at),
			"body_offset": _pair(actual["body"]),
			"anchors": _extract(actual, ACTOR_ANCHORS, "actor")
		}
		if bool(inputs.get("grounded_feet", false)):
			var support := {}
			for side in ["left", "right"]:
				var ground: Variant = inputs.get(side + "_ground")
				if ground is Vector2 and ground.is_finite():
					support[side] = {
						"ground": _pair(ground),
						"planted": bool(inputs.get(side + "_stance", false)),
						"plant": int(inputs.get(side + "_plant", -1)),
					}
			props["support"] = support
			props["shoe_slots"] = {"near": str(actual["near_slot"]), "far": str(actual["far_slot"])}
		if action == "cooking":
			var grip: Dictionary = actual.get("cooking_pose", {})
			props["grip"] = _extract(grip, GRIP_ANCHORS, "cooking grip")
			props["grip_side"] = "near" if bool(grip.get("use_near", false)) else "far"
			props["grip_target_input"] = _pair(inputs["reach"])
			props["grip_origin"] = _pair(at + actual["body"])
			props["cooking_seconds"] = float(inputs.get("cooking_elapsed", 0.0))
			props["cooking_strength"] = float(inputs.get("cooking_strength", 1.0))
		observations.append(props)
		return actual

	func _extract(values: Dictionary, names: Array, group: String) -> Dictionary:
		var result := {}
		for key in names:
			var value: Variant = values.get(key)
			if not value is Vector2:
				errors.append("%s is missing %s" % [group, key])
				continue
			var point: Vector2 = value
			if not point.is_finite():
				errors.append("%s has a nonfinite %s" % [group, key])
				continue
			result[key] = _pair(point)
		return result

	func _pair(point: Vector2) -> Array[float]:
		return [point.x, point.y]


func _initialize() -> void:
	run.call_deferred()


func run() -> void:
	var revision := OS.get_environment("GEOMETRY_QA_SOURCE_REVISION")
	var staging_marker := FileAccess.get_file_as_string("res://geometry_qa_disposable.txt").strip_edges()
	if revision.length() != 40 or not revision.is_valid_hex_number(false) or revision != staging_marker:
		printerr("Geometry QA requires a revision-stamped disposable project")
		quit(2)
		return
	if DisplayServer.get_name() == "headless" or not "saveguard" in OS.get_user_data_dir():
		printerr("Geometry QA requires a native display and isolated saveguard user data")
		quit(2)
		return

	root.size = Vector2i(1360, 880)
	var args := OS.get_cmdline_user_args()
	if "--cottage-side" in args or "--cottage-rear" in args:
		var directory := OS.get_environment("GEOMETRY_MOTION_OUTPUT")
		var rear := "--cottage-rear" in args
		if directory.is_empty() or directory.get_file() == "reflected" or "--fresh-review" not in args \
				or ("--cottage-side" in args) == rear or not await _dismounts(directory, revision, rear):
			printerr("Missing or unmatched native Cottage dismount witness")
			quit(1)
			return
		print("GEOMETRY_QA_COTTAGE ", JSON.stringify({"source_revision": revision, "rear": rear}))
		quit(0)
		return
	var game := GeneratedMain.new()
	root.add_child(game)
	game.set_process(false)
	game.illustration.set_process(false)
	var observer := AnchorObserver.new()
	game.illustration.directional_character = observer
	game.cafe_intro.active = false
	game.paused = false
	game.editing = false
	game.model.operating_open = true
	game._sync_staff_duty()

	var samples: Array[Dictionary] = []
	observer.sample_action = "neutral"
	var neutral := {}
	var neutral_state := _seek_neutral(game)
	if neutral_state.ready:
		neutral = await _capture(game, observer)
	if neutral.get("actors", []).is_empty():
		observer.errors.append("no relaxed chef was submitted to the real painter: %s" % JSON.stringify(neutral_state))
	samples.append({"phase": "neutral", "actors": neutral.get("actors", []),
		"completed_draw_frame": neutral.get("frame", 0), "paint_process_frame": neutral.get("process", 0)})

	game.model._spawn_customer()
	var chef := _advance_to_cooking(game)
	if chef.is_empty():
		observer.errors.append("generated cafe failed to start cooking")
	else:
		observer.sample_action = "cooking"
		var scale_px: float = game.illustration.ui_scale * game.illustration.zoom
		var strip := Image.create(SAMPLE_COUNT * 96, 108, false, Image.FORMAT_RGBA8)
		for index in range(SAMPLE_COUNT):
			_step(game, SAMPLE_STEP if index else 0.1)
			var capture := await _capture(game, observer)
			var path := OS.get_environment("GEOMETRY_MOTION_OUTPUT")
			if not path.is_empty():
				var image := root.get_texture().get_image()
				if scale_px <= 0 or not is_equal_approx(scale_px, game.illustration.ui_scale * game.illustration.zoom):
					observer.errors.append("Changed scene scale at frame %d" % index)
				# Fixed 1360x880 starter camera. Keep full originals for context.
				image.convert(Image.FORMAT_RGBA8)
				strip.blit_rect(image, Rect2i(820, 348, 96, 108), Vector2i(index * 96, 0))
				if index == SAMPLE_COUNT - 1 and strip.save_png(path.path_join("strip.png")) != OK:
					observer.errors.append("Missing motion strip")
				if image.get_size() != root.size or image.save_png(path.path_join("motion-%02d.png" % index)) != OK:
					observer.errors.append("Missing fixed-scale frame %d" % index)
			var active: Array = capture.get("actors", [])
			var body_paints := active.filter(func(actor): return not actor["reach_overlay"])
			if body_paints.size() != 1:
				observer.errors.append("expected one active cooking body paint at sample %s" % index)
			samples.append({
				"phase": "cooking", "actors": active, "sample": index,
				"scale_px": scale_px, "station_id": int(chef.station_id), "logical_position_tiles": [chef.pos.x, chef.pos.y],
				"job_elapsed_seconds": float(chef.job_elapsed), "completed_draw_frame": capture.get("frame", 0),
				"paint_process_frame": capture.get("process", 0),
			})

	if game.save_requests != 0:
		observer.errors.append("fixture made a save request")
	var report := {
		"schema_version": 2,
		"fixture": FIXTURE_ID,
		"source_revision": revision,
		"engine_version": Engine.get_version_info().get("string"),
		"display_server": DisplayServer.get_name(),
		"video_adapter": RenderingServer.get_video_adapter_name(),
		"viewport_pixels": [root.size.x, root.size.y],
		"sample_step_seconds": SAMPLE_STEP,
		"observation": "production_directional_character_draw_return",
		"actor_anchors_space": "artist-local projected pixels before draw transform",
		"grip_anchors_space": "body-local projected pixels before draw transform",
		"support_anchors_space": "actor-relative unmirrored projected pixels",
		"calibration": "UNKNOWN",
		"pixel_ownership_observed": false,
		"player_save_used": false,
		"save_requests": game.save_requests,
		"samples": samples,
		"errors": observer.errors
	}
	game.free()
	print(MARKER, " ", JSON.stringify(report))
	quit(0 if observer.errors.is_empty() else 1)


func _advance_to_cooking(game) -> Dictionary:
	for tick in range(1200):
		_step(game)
		for staff in game.staff_states:
			if staff.job_kind == "cook" and int(staff.job_step) == 1 and staff.job_elapsed > .5:
				for settle in range(10):
					game.illustration.update_motion(0.1)
				return staff
	return {}


func _seek_neutral(game) -> Dictionary:
	var state := {"ready": false}
	# Starter staff can take longer than two seconds to reach the idle workcell.
	# Let the production controller and contact motion settle before rendering.
	for tick in range(120):
		_step(game)
		for index in range(game.staff_states.size()):
			var staff: Dictionary = game.staff_states[index]
			if str(staff.role) != "chef":
				continue
			var pose: Dictionary = game.illustration.motion.sample("staff_%s" % index)
			var action := str(staff.get("art_action", ""))
			var has_props := (
				str(staff.get("art_payload", "none")) != "none"
				or str(staff.get("art_tool", "none")) != "none"
			)
			var ready := action in ["idle", "standby"] and not has_props and float(pose.get("blend", 1.0)) <= .02
			state = {
				"ready": ready, "tick": tick, "action": action, "has_props": has_props,
				"blend": pose.get("blend"), "position": [staff.pos.x, staff.pos.y],
			}
			if ready:
				return state
	return state


func _step(game, delta := 0.1) -> void:
	game.model._arrival_elapsed = 0.0
	game._tick_live_service(delta)
	game._update_people()
	game._animate_staff(delta)
	game.illustration.update_motion(delta)
	game.illustration._update_cooking_motion(delta)


func _capture(game, observer: AnchorObserver) -> Dictionary:
	# frame_post_draw can resume inside the renderer before the engine advances
	# draws. Associate each sample with a later draw and its actual submission.
	await process_frame
	observer.request += 1
	observer.observations.clear()
	var process_at_request := Engine.get_process_frames()
	var draws_at_request := Engine.get_frames_drawn()
	for retry in range(4):
		for owner in game.illustration.native_object_nodes.values():
			owner.queue_redraw()
		game.illustration.queue_redraw()
		await RenderingServer.frame_post_draw
		var completed := Engine.get_frames_drawn()
		var eligible := observer.submitted_request == observer.request and observer.submitted_process > process_at_request
		if completed > draws_at_request and eligible and observer.observations.any(func(actor): return not actor["reach_overlay"]):
			return {"actors": observer.observations.duplicate(), "frame": completed,
				"process": observer.submitted_process}
		await process_frame
	observer.errors.append("no completed painter frame for request %s after process %s, draw %s" % [
		observer.request, process_at_request, draws_at_request,
	])
	return {}


# Read the production return only; never pose a shoe or synthesize its pixels.
class DismountObserver extends AnchorObserver:
	var body := {}

	func draw(artist: Node2D, at: Vector2, species: int, facing_back: bool,
			walking = false, phase = 0.0, staff = false, side_profile = false,
			settings: Dictionary = {}):
		var actual: Dictionary = super.draw(artist, at, species, facing_back, walking,
			phase, staff, side_profile, settings)
		var node = artist.get("native_draw_target")
		if staff or not node or settings.get("reach_overlay", false):
			return actual
		var shape: Array = node.appearance[0]
		if shape.size() == 13 and shape[0] == "character" and shape[2] == 2:
			body = {"owner": node.get_instance_id(), "revision": node.paint_revision,
				"process": Engine.get_process_frames(), "back": facing_back, "species": species,
				"mirror": settings.mirror, "seat_mix": settings.seat_mix,
				"dismounting": settings.get("dismounting", false),
				"anchors": _extract(actual, ["near_foot", "near_shoe", "far_foot", "far_shoe"], "leg")}
		return actual


func _cottage_wait(game, turn: int, rear: bool) -> Dictionary:
	seed(540)
	root.add_child(game)
	game.set_process(false)
	var art = game.illustration
	art.set_process(false)
	game.settings_controls.sfx_enabled = false
	game.cafe_intro.finish()
	game.ui.hide()
	for _step_id in 4:
		await process_frame
	var model = game.model
	if not game.save_writes_suppressed or game.save_recovery_blocked or game.cafe_intro.active:
		return {}
	game.paused = false
	seed(540)
	var table := Vector2i(6, 5 + turn) # T1 leaves the register front (5,4) open.
	if not model.place("table_set_cottage", table.x, table.y, turn, []):
		return {}
	model.rebuild_dining_sets()
	var chair := table + (Vector2i.DOWN if turn == 0 else Vector2i.LEFT)
	if rear:
		var side := Vector2i.RIGHT if turn == 0 else Vector2i.DOWN
		for cell in [chair + side, chair - side]:
			if not model.place("plant", cell.x, cell.y, 0, []):
				printerr("Cottage side ", cell, ": ", model.last_error)
				return {}
		var exits = model.chair_egress_cells(16, 15)
		if exits != [chair * 2 - table]:
			printerr("Cottage exit ", exits)
			return {}
	game._rebuild_room()
	game._rebuild_furniture()
	model.set_operating_open(true)
	game._update_people()
	game._sync_staff_duty()
	model.first_guest_pending = false
	model._spawn_walkers(2)
	var diner: Dictionary = {}
	for visitor in model.customers:
		if visitor.table_id == 15 and visitor.chair_id == 16:
			diner = visitor
	if diner.is_empty() or model.dining_variant_for(15) != "cottage_single":
		return {}
	var at := Vector2(chair) + Vector2(.5, .5)
	game._sync_service_guests()
	var served := false
	# Pre-roll live service from arrival. Disable extra arrivals only. Record the
	# normal controller and painter without forcing a route, phase or leg pose.
	for step in 2500:
		var fine: bool = ((diner.phase == "arriving" and Vector2(diner.x, diner.z).distance_to(at) < 1.1)
			or (diner.phase == "ordering" and diner.elapsed < .38)
			or (diner.phase == "drinking" and diner.duration - diner.elapsed < .55)
			or (diner.phase == "eating" and (diner.elapsed < 4 or diner.duration - diner.elapsed < .58)))
		var dt := 1.0 / 60.0 if fine else .1
		if rear:
			dt = 1.0 / 30.0 if diner.phase == "eating" and diner.duration - diner.elapsed < 1.0 else .1
		game._sync_staff_duty()
		_step(game, dt)
		game.animation_time += dt
		art._update_street_pedestrians(dt)
		model._arrival_elapsed = 0.0
		if diner.phase == "eating" and game.service_guests[diner.id].plate_owner == "table":
			served = true
		if diner.phase == "checkout_wait":
			if not served or not diner.seated or diner.dismounting or not is_equal_approx(art.seat_blends[diner.id], 1.0):
				return {}
			return {"guest": diner, "k": step, "token": game.service_guests[diner.id].token}
	return {}


func _dismounts(directory: String, revision: String, rear: bool) -> bool:
	var cases := [[0, "rear0", 2156], [1, "rear1", 2174]] if rear else [[0, "side", 2450]]
	for spec in cases:
		var start := Time.get_ticks_msec()
		var game = load("res://scripts/main.gd").new()
		var state := await _cottage_wait(game, spec[0], rear)
		var ok := false
		if state.get("token", -1) == 2 and state.guest.id == 2 and state.k == spec[2]:
			ok = await _exit_frames(game, state, spec[0], rear,
				directory.path_join("dismount-" + spec[1]), revision)
		print("Cottage ", spec[1], " elapsed ms ", Time.get_ticks_msec() - start)
		game.queue_free()
		await process_frame
		await process_frame
		if not ok:
			printerr("Cottage ", spec[1], ": guest, route, capture or draw failed at step ", state.get("k", -1))
			return false
	return true


func _exit_frames(game, state: Dictionary, turn: int, rear: bool, out: String, revision: String) -> bool:
	var art = game.illustration
	if not art.use_native_object_nodes or not art.is_visible_in_tree():
		return false
	var capture := DismountObserver.new()
	art.directional_character = capture
	art.zoom = 1.0 / art.ui_scale
	art.update_projection(false)
	var diner: Dictionary = state.guest
	var exit := Vector2i(5, 6) if not rear else (Vector2i(6, 7) if turn == 0 else Vector2i(4, 6))
	var rate := 30 if rear else 60
	var dt := 1.0 / rate
	var release := 7 if rear else 14
	var steps := 3 * release
	var box := Rect2i(Vector2i(art.iso(6.5, 5.5 + turn)) - Vector2i(160, 140), Vector2i(320, 260))
	if DirAccess.make_dir_recursive_absolute(out) != OK or not Rect2i(Vector2i.ZERO, root.size).encloses(box):
		return false
	var frames := []
	var initial_plants := 0
	for i in range(steps + 1):
		if i:
			game._process(dt)
			art._process(dt)
			game.model._arrival_elapsed = 0.0
			if diner.egress_cell != exit or diner.phase != "checkout_walk":
				return false
		if not game.save_writes_suppressed or game.service_guests[diner.id].token != state.token:
			return false
		var layer := await _dismount_draw(art, capture)
		if layer.is_empty() or not capture.errors.is_empty() or not is_equal_approx(layer.seat_mix, art.seat_blends[diner.id]):
			return false
		if (i < release) != (layer.seat_mix > .01) or not is_equal_approx(art.ui_scale * art.zoom, 1.0):
			return false
		var image := root.get_texture().get_image()
		if not is_instance_valid(image) or image.get_size() != Vector2i(1360, 880) or root.size != image.get_size():
			return false
		var name := "%02d.png" % i
		if i in [0, release - 1, release, steps] and image.save_png(out.path_join("full-" + name)) != OK:
			return false
		if image.get_region(box).save_png(out.path_join(name)) != OK:
			return false
		var motion: Dictionary = art.motion.sample("guest_%s" % diner.id)
		var plants: int = motion.left_plant + motion.right_plant
		if i == 0:
			initial_plants = plants
		if i == steps and (plants < initial_plants + 2 or diner.seated):
			return false
		frames.append({"file": name, "step": state.k + i, "draw": Engine.get_frames_drawn(),
			"phase": diner.phase, "cell": [diner.x, diner.z], "progress": diner.dismount_progress,
			"planted": [motion.left_plant, motion.right_plant],
			"left_target": [motion.left_foot.x, motion.left_foot.y], "right_target": [motion.right_foot.x, motion.right_foot.y],
			"body": layer})
	var log := FileAccess.open(out.path_join("sequence.json"), FileAccess.WRITE)
	if not log:
		return false
	log.store_line(JSON.stringify({"revision": revision, "display": DisplayServer.get_name(),
		"observer_sha256": FileAccess.get_sha256(get_script().resource_path),
		"engine": Engine.get_version_info().get("string"), "adapter": RenderingServer.get_video_adapter_name(),
		"controller_sha256": FileAccess.get_sha256("res://scripts/main.gd"),
		"cafe_sha256": FileAccess.get_sha256("res://scripts/rendering/illustrated_cafe.gd"),
		"actor_sha256": FileAccess.get_sha256("res://scripts/rendering/directional_character_art.gd"),
		"motion_sha256": FileAccess.get_sha256("res://scripts/rendering/illustrated_motion.gd"),
		"background": art.background_cache.get_script().resource_path,
		"native_node": "res://scripts/rendering/cafe_native_draw_node.gd", "ui_hidden": not game.ui.visible,
		"per_second": {"guest": game.model.WALK_SPEED, "staff": game.model.STAFF_WALK_SPEED},
		"timer_hz": rate, "rear_control": rear, "turn": turn, "guest": diner.id, "token": state.token,
		"chair": diner.chair_id, "table": diner.table_id, "exit": [exit.x, exit.y],
		"fresh_generated": true, "spawned": 2, "pre_roll": "live service, other arrivals disabled",
		"fixed_view": [1360, 880], "zoom": art.zoom, "ui_scale": art.ui_scale, "crop": [box.position.x, box.position.y, box.size.x, box.size.y],
		"units": "Anchors: local projected design units, not visible pixels. Crops: 1:1 viewport pixels.",
		"frames": frames}, "", true, true))
	log.close()
	return true


func _dismount_draw(art, capture: DismountObserver) -> Dictionary:
	await process_frame
	var start := Engine.get_frames_drawn()
	var previous: int = art.canvas_stream.frame_id
	for retry in 4:
		art.queue_redraw()
		await RenderingServer.frame_post_draw
		if Engine.get_frames_drawn() > start and not capture.body.is_empty() and art.canvas_stream.frame_id > previous:
			var node = instance_from_id(capture.body.owner)
			if node and node in art._visible_objects and node.is_visible_in_tree() and (
				node.generation == art.canvas_stream.frame_id and node.paint_revision == node.painted_revision
				and node.paint_revision == capture.body.revision and node.shape_cursor > 0
			):
				var xf: Transform2D = node.get_global_transform_with_canvas()
				if not xf.get_scale().abs().is_equal_approx(Vector2.ONE):
					return {}
				if node.get_script().resource_path != "res://scripts/rendering/cafe_native_draw_node.gd":
					return {}
				var layer := capture.body.duplicate()
				layer.erase("owner")
				layer["pivot"] = [xf.origin.x, xf.origin.y]
				layer["generation"] = node.generation
				layer["order"] = node.draw_order
				return layer
		await process_frame
	return {}
