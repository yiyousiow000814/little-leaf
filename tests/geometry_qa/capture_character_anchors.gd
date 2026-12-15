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
	# Capture once on the ordinary pass, never on the reflected-elbow control.
	var output := OS.get_environment("GEOMETRY_MOTION_OUTPUT")
	if observer.errors.is_empty() and not output.is_empty() and output.get_file() != "reflected":
		if not await _transfer_review(output, revision):
			observer.errors.append("covered-plate comparison was incomplete")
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


# Follow the first covered dish onto the aisle. Only this disposable observer
# can draw B. A calls the normal prop painter, including its live arm and lid.
class TransferView extends "res://scripts/rendering/illustrated_cafe.gd":
	var candidate := false
	var covers: Array[Dictionary] = []
	var props: Array[Dictionary] = []

	func _action_prop(p: Vector2, hand_offset: Vector2, action: String, phase: float, payload: String,
			tool: String, work = Vector2.ZERO, gesture = Vector2.ZERO, floor_at = Vector2(22, 2)):
		if action == "carrying_plate" and payload == "covered_plate" and tool == "none":
			# The actual hand anchor is eased across the body. Under test only,
			# ease the four-unit mirror offset through the same turn.
			var front := DirectionalCharacter.carry_anchor(false)
			var back := DirectionalCharacter.carry_anchor(true)
			var weight := clampf(inverse_lerp(front.y, back.y, hand_offset.y), 0.0, 1.0)
			var fraction := clampf(hand_offset.x / lerpf(front.x, back.x, weight), -1.0, 1.0)
			if is_equal_approx(fraction, 1.0):
				fraction = 1.0
			props.append({"tick": Engine.get_process_frames(), "test_only": candidate,
				"anchor": [hand_offset.x, hand_offset.y], "offset_x": 4 * fraction if candidate else 4.0})
			if candidate:
				_covered_plate(p + hand_offset + Vector2(4 * fraction, -2))
				return
		super._action_prop(p, hand_offset, action, phase, payload, tool, work, gesture, floor_at)

	func _covered_plate(at: Vector2):
		if native_draw_target != null:
			var xf: Transform2D = native_draw_target.get_global_transform_with_canvas() * native_command_transform
			var center: Vector2 = xf * at
			covers.append({"tick": Engine.get_process_frames(), "layer": native_draw_target.draw_order,
				"center": [center.x, center.y], "local": [at.x, at.y]})
		super._covered_plate(at)


class TransferHands extends AnchorObserver:
	func draw(artist: Node2D, at: Vector2, species: int, facing_back: bool,
			walking = false, phase = 0.0, staff = false, side_profile = false, settings: Dictionary = {}):
		var pose: Dictionary = super.draw(artist, at, species, facing_back, walking, phase, staff, side_profile, settings)
		if not staff or settings.get("role", "") != "waiter" or artist.native_draw_target == null:
			return pose
		var current := Engine.get_process_frames()
		if submitted_request != request or submitted_process != current:
			observations.clear()
			submitted_request = request
			submitted_process = current
		var xf: Transform2D = artist.native_draw_target.get_global_transform_with_canvas()
		observations.append({"action": settings.action, "payload": settings.payload, "back": facing_back,
			"mirror": settings.mirror, "reach_overlay": settings.reach_overlay, "hidden": settings.hide_reach,
			"layer": artist.native_draw_target.draw_order, "origin": _pair(xf.origin),
			"near": _pair(xf * pose.near_hand), "far": _pair(xf * pose.far_hand), "hand": _pair(xf * pose.carry)})
		return pose


func _transfer_frame(game, hands: TransferHands, path: String, name: String, candidate: bool) -> Dictionary:
	var artist: TransferView = game.illustration
	artist.candidate = candidate
	artist.covers.clear()
	artist.props.clear()
	var draw := await _capture(game, hands)
	if draw.is_empty():
		return {}
	var lids := artist.covers.filter(func(item): return item.tick == draw.process)
	var offsets := artist.props.filter(func(item): return item.tick == draw.process)
	var visible: Array = draw.actors.filter(func(a): return not a.hidden)
	if lids.size() != 1 or visible.size() != 1 or visible[0].layer != lids[0].layer:
		return {}
	if (visible[0].payload != "covered_plate" or visible[0].action not in ["carrying_plate", "collecting_plate"]
			or offsets.size() != int(visible[0].action == "carrying_plate")):
		return {}
	var file := path.path_join(name + ".png")
	var image := root.get_texture().get_image()
	if image.get_size() != Vector2i(1360, 880) or image.save_png(file) != OK:
		return {}
	draw.merge({"test_only": candidate, "cover": lids[0], "prop": offsets,
		"file": file.get_file(), "sha256": FileAccess.get_sha256(file)})
	return draw


func _transfer_turn(game, turn: int, path: String, rows: Array) -> bool:
	seed(540)
	game.child_entered_tree.connect(func(child):
		if child == game.illustration:
			child.set_script(TransferView)
			child.game = game)
	root.add_child(game)
	game.set_process(false)
	var view: TransferView = game.illustration
	view.set_process(false)
	var hands := TransferHands.new()
	view.directional_character = hands
	game.settings_controls.sfx_enabled = false
	game.cafe_intro.finish()
	game.ui.hide()
	for frame in 4:
		await process_frame
	seed(540)
	game.paused = false
	var model = game.model
	if not game.save_writes_suppressed or not model.place("table_set_cottage", 6, 5, 0, []):
		return false
	var stove: Dictionary = model.get_item(1)
	if stove.kind != "stove" or (turn != stove.rot and not model.move(1, 7 if turn == 3 else 8, 1, turn, [])):
		return false
	model.rebuild_dining_sets()
	if model.opening_readiness_error() != "" or model.get_item(1).rot != turn:
		return false
	game._rebuild_room()
	game._rebuild_furniture()
	model.set_operating_open(true)
	game._update_people()
	game._sync_staff_duty()
	model.first_guest_pending = false
	model._spawn_walkers(2)
	game._sync_service_guests()
	var waiter: int = game.staff_states.find_custom(func(s): return s.role == "waiter")
	if waiter < 0 or model.customers.size() != 2:
		return false

	# Advance the normal service clocks without rendering the long lead-in.
	# Do not assign the order, owner, turn, actor position or either hand.
	for tick in 1500:
		model._arrival_elapsed = 0.0
		game._sync_staff_duty()
		game._tick_live_service(0.1)
		game._animate_staff(0.1, true)
		game.animation_time += 0.1
		if game.service_guests.get(1, {}).get("plate_owner") == "station":
			break
	var index := -1
	var held := false
	for tick in 320:
		model._arrival_elapsed = 0.0
		game._process(1.0 / 60.0)
		view._process(1.0 / 60.0)
		var service: Dictionary = game.service_guests.get(1, {})
		var actor: Dictionary = game.staff_states[waiter]
		if service.get("plate_owner") != "staff":
			continue
		if (service.plate_staff_index != waiter or actor.job_guest_id != 1 or actor.job_token != service.token
				or actor.art_payload != "covered_plate" or service.meal_pass_id != -1 or service.pass_reserved):
			return false
		if actor.art_action == "collecting_plate" and actor.art_phase >= .99:
			held = true
		elif actor.art_action == "carrying_plate" and held:
			index += 1
			if index not in [0, 1, 8, 18]:
				continue
		else:
			continue
		var camera := [view.iso(0, 0), view.iso(1, 0), view.iso(0, 1)]
		var title := "turn-%d-step-%02d" % [turn, index + 1]
		var a := await _transfer_frame(game, hands, path, title + "-A", false)
		var b := await _transfer_frame(game, hands, path, title + "-B", true)
		if (a.is_empty() or b.is_empty() or a.actors != b.actors or a.cover.layer != b.cover.layer
				or b.frame <= a.frame or camera != [view.iso(0, 0), view.iso(1, 0), view.iso(0, 1)]):
			return false
		rows.append({"turn": turn, "tick": tick, "step": index + 1, "staff": waiter,
			"guest": actor.job_guest_id, "token": service.token, "action": actor.art_action,
			"position": [actor.pos.x, actor.pos.y], "camera": camera.map(func(p): return [p.x, p.y]),
			"zoom": view.zoom, "scale": view.zoom * view.ui_scale, "A": a, "B": b})
		if index == 18:
			return hands.errors.is_empty()
	return false


func _transfer_review(output: String, revision: String) -> bool:
	var path := output.path_join("carry")
	var args := OS.get_cmdline_user_args()
	if not args.has("--fresh-review") or not args.has("--visual-qa") or DirAccess.make_dir_absolute(path) != OK:
		return false
	var rows := []
	for turn in 4:
		var game := preload("res://scripts/main.gd").new()
		var ok := await _transfer_turn(game, turn, path, rows)
		game.free()
		if not ok:
			push_error("Missing paired covered-plate evidence at turn %d" % turn)
			return false
	var receipt := FileAccess.open(path.path_join("carry.json"), FileAccess.WRITE)
	if receipt == null or rows.size() != 20:
		return false
	receipt.store_line(JSON.stringify({"revision": revision, "display": DisplayServer.get_name(),
		"source": FileAccess.get_sha256("res://scripts/rendering/illustrated_cafe.gd"),
		"rig": FileAccess.get_sha256("res://scripts/rendering/directional_character_art.gd"),
		"dt": 1.0 / 60.0, "A": "original _action_prop", "B": "test-only rim interpolation",
		"player_save_used": false, "frames": rows}, "", true, true))
	receipt.close()
	return true
