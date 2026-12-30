extends Node
## godot --headless --path game res://quality/test_quality.tscn
var bad := 0

func check(ok: bool, words: String) -> void:
	if not ok: bad += 1
	print("ok   " if ok else "FAIL ", words)

func _ready() -> void:
	var q = load("res://quality/quality.gd").new()
	q.writer = func(): pass
	add_child(q)
	for id in q.table.presets.order:
		q.use_preset(id)
		check(q.preset() == id, "preset " + id)
		for key in q.table.settings:
			var row: Dictionary = q.table.settings[key]
			for field in row:
				if not field in ["name", "reload"]:
					check(row[field].size() == row.options.size(), key + "." + field) if id == "low" else null
	# High leaves tuned values alone.
	q.use_preset("high")
	var near := MeshInstance3D.new(); var far := MeshInstance3D.new()
	add_child(near); add_child(far)
	q.distance(near, "scenery", 0., 164.); q.distance(far, "scenery", 164., 0.)
	check(near.visibility_range_end == 164. and far.visibility_range_begin == 164., "High keeps distances")
	var sun := DirectionalLight3D.new(); add_child(sun); sun.directional_shadow_split_1 = .055; q.sun(sun, 152.)
	check(sun.directional_shadow_max_distance == 152., "High keeps the shadow reach")
	var lamp := OmniLight3D.new(); add_child(lamp); q.lamp(lamp, true)
	var chief := OmniLight3D.new(); add_child(chief); q.lamp(chief, true, true)
	var plain := OmniLight3D.new(); add_child(plain); q.lamp(plain, false, true)
	check(lamp.shadow_enabled and chief.shadow_enabled and not plain.shadow_enabled, "High keeps lamp shadows")
	var env := Environment.new(); q.air(env, true, true)
	check(env.glow_enabled and env.ssao_enabled, "High keeps bloom and corners")
	var field := MultiMeshInstance3D.new(); field.multimesh = MultiMesh.new()
	field.multimesh.transform_format = MultiMesh.TRANSFORM_3D
	field.multimesh.mesh = QuadMesh.new(); field.multimesh.instance_count = 1000
	for i in 1000: field.multimesh.set_instance_transform(i, Transform3D(Basis(), Vector3(i, 0, 0)))
	add_child(field); q.scatter(field)
	check(field.multimesh.visible_instance_count == -1, "High shows every blade")
	# Changes reach things that already exist.
	for id in ["low", "medium", "best"]:
		q.use_preset(id)
		check(near.visibility_range_end == far.visibility_range_begin and near.visibility_range_end > 0., id + ": near and far still meet")
	q.use_preset("medium")
	check(chief.shadow_enabled and not lamp.shadow_enabled, "Medium keeps the main lamp only")
	q.use_preset("low")
	check(is_equal_approx(sun.directional_shadow_max_distance, 152. * .45), "Low shortens a living sun")
	check(sun.directional_shadow_mode == DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS and sun.shadow_enabled, "Low retains two living cascades")
	check(not env.ssao_enabled and env.glow_enabled, "Low: corners off, bloom on")
	check(field.multimesh.visible_instance_count == 400, "Low shows 400 of 1000 blades")
	if field.multimesh.buffer.size() == 12000:
		var left := 0
		for i in 400:
			if field.multimesh.get_instance_transform(i).origin.x < 500.: left += 1
		check(left > 160 and left < 240, "Thinned evenly: %d of 400 on the left half" % left)
	else: print("skip even thinning: this renderer returns no buffer")
	# Custom, saving, broken files, later presets.
	q.use_preset("high")
	check(sun.directional_shadow_mode == DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS and is_equal_approx(sun.directional_shadow_split_1,.055), "High restores the authored near split")
	q.choose("shadows", 0)
	check(q.preset() == "custom", "One change makes it custom")
	var cfg := ConfigFile.new(); cfg.set_value("audio", "sfx_volume", 55.); q.store_to(cfg)
	q.use_preset("best"); q.load_from(cfg)
	check(q.level.shadows == 0 and q.level.scenery == 2 and q.preset() == "custom", "Custom survives saving")
	check(cfg.get_value("audio", "sfx_volume") == 55., "Audio section untouched")
	cfg.set_value("graphics", "shadows", 99); cfg.set_value("graphics", "water", "wet"); q.load_from(cfg)
	check(q.level.shadows == 1 and q.level.water == 1, "Broken values fall back to Medium")
	near.free(); env = null; q.use_preset("low")
	check(q._airs.is_empty(), "Freed things are forgotten")
	print("RESULT ", "PASS" if bad == 0 else "%d FAILED" % bad)
	get_tree().quit(mini(bad, 1))
