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
