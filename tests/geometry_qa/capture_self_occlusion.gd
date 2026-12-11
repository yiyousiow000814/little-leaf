extends SceneTree
## Completed framebuffer samples of the production directional character painter.
## The probe disables retained commands and hides only named body draw calls.
const ORIGIN := Vector2(260, 355)
const SCALE := 4.0
const CROP := Rect2i(204, 239, 112, 80)
const ART := preload("res://scripts/rendering/directional_character_art.gd")


class IsolatedCharacter extends "res://scripts/rendering/directional_character_art.gd":
	var hide_torso := false
	var hide_paw := ""

	func draw_torso(species: int, cloth: String):
		if not hide_torso:
			super.draw_torso(species, cloth)

	func paw(start: Vector2, tip: Vector2, c, width = 4.7):
		var part := "far" if is_equal_approx(width, 4.4) else "near" if is_equal_approx(width, 4.8) else ""
		if part != "" and part == hide_paw:
			return start + (tip - start).normalized() * 10.5
		return super.paw(start, tip, c, width)


class Painter extends "res://scripts/rendering/illustrated_cafe.gd":
	var qa_front := true
	var qa_actor
	var requested_pass := 0
	var submitted_pass := 0
	
	func _ready() -> void:
		set_process(false)
		use_cached_heads = false
		use_cached_moving_art = false

	func _draw() -> void:
		art_transform(ORIGIN, 0.0, Vector2.ONE * SCALE)
		qa_actor.draw(self, Vector2.ZERO, 2, not qa_front, false, 0.0, false, false, {"action": "idle"})
		art_transform(Vector2.ZERO)
		submitted_pass = requested_pass


var frames: Array[Dictionary] = []
var failures: Array[String] = []


func _initialize() -> void:
	run.call_deferred()


func run() -> void:
	var output := OS.get_environment("GEO_QA_CAPTURE_OUTPUT")
	var data := FileAccess.get_file_as_string("res://self_occlusion_source.json")
	var source = JSON.parse_string(data) if not data.is_empty() else null
	if (DisplayServer.get_name() == "headless" or not OS.get_user_data_dir().contains("saveguard")
			or output.is_empty() or not DirAccess.dir_exists_absolute(output)
			or DirAccess.get_files_at(output).size() != 0 or not source is Dictionary
			or source.get("capture_mode", "") not in ["isolation", "vanilla"]):
		printerr("Geometry QA needs native display, saveguard, a staged project and a fresh output directory.")
		quit(2)
		return

	root.size = Vector2i(520, 420)
	var painter := Painter.new()
	var isolated: bool = source["capture_mode"] == "isolation"
	painter.qa_actor = IsolatedCharacter.new() if isolated else ART.new()
	root.add_child(painter)
	var pass_names := ["both", "background", "paw", "torso", "both-repeat"] if isolated else ["both", "both-repeat"]
	for view in ["front", "back"]:
		painter.qa_front = view == "front"
		for part in ["far", "near"]:
			for pass_name in pass_names:
				if isolated:
					painter.qa_actor.hide_torso = pass_name in ["background", "paw"]
					painter.qa_actor.hide_paw = part if pass_name in ["background", "torso"] else ""
				await capture(painter, "%s-%s" % [view, part], pass_name)
	var receipt := {
		"source": source, "engine": Engine.get_version_info().string,
		"adapter": RenderingServer.get_video_adapter_name(), "viewport": [root.size.x, root.size.y],
		"origin": [ORIGIN.x, ORIGIN.y], "scale": SCALE,
		"crop": [CROP.position.x, CROP.position.y, CROP.size.x, CROP.size.y],
		"frames": frames, "failures": failures,
	}
	var file := FileAccess.open(output.path_join("self_occlusion_pixels.json"), FileAccess.WRITE)
	if file == null:
		failures.append("Could not write self-occlusion receipt")
	else:
		file.store_string(JSON.stringify(receipt, "  "))
		file.close()
	print("GEOMETRY_SELF_OCCLUSION_CAPTURE ", JSON.stringify({"frames": frames.size(), "failures": failures}))
	painter.queue_free()
	await process_frame
	quit(0 if failures.is_empty() else 1)


func capture(painter: Painter, part: String, pass_name: String) -> void:
	# Godot emits frame_post_draw inside draw(), before Engine increments its
	# frames-drawn counter. Start after a process boundary and require a later
	# engine draw plus the requested fixture commands in that completed frame.
	await process_frame
	painter.requested_pass += 1
	var process_at_request := Engine.get_process_frames()
	var draws_at_request := Engine.get_frames_drawn()
	var draw_frame := 0
	var completed := false
	for retry in range(3):
		painter.queue_redraw()
		await RenderingServer.frame_post_draw
		draw_frame = Engine.get_frames_drawn()
		completed = (painter.submitted_pass == painter.requested_pass
			and draw_frame > draws_at_request and Engine.get_process_frames() > process_at_request)
		if completed:
			break
		await process_frame
	if not completed:
		failures.append("No completed painter pass for %s/%s (%s -> %s, generation %s/%s)" % [
			part, pass_name, draws_at_request, draw_frame, painter.requested_pass, painter.submitted_pass,
		])
		return
	var image := root.get_texture().get_image()
	if not is_instance_valid(image) or image.is_empty() or not Rect2i(Vector2i.ZERO, image.get_size()).encloses(CROP):
		failures.append("Missing completed framebuffer or crop for %s/%s" % [part, pass_name])
		return
	var filename := "%s-%s.png" % [part, pass_name]
	var crop := image.get_region(CROP)
	if crop.save_png(OS.get_environment("GEO_QA_CAPTURE_OUTPUT").path_join(filename)) != OK:
		failures.append("Could not save completed crop for %s/%s" % [part, pass_name])
		return
	frames.append({
		"part": part, "pass": pass_name, "file": filename, "draw_frame": draw_frame,
		"requested_pass": painter.requested_pass, "submitted_pass": painter.submitted_pass,
	})
