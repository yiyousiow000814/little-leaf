extends SceneTree
## Run with --path game --script <absolute path to this file>. No cafe save.
const Cast = preload("res://scripts/rendering/live_cast.gd")

func _initialize():
	run.call_deferred()

func run():
	var cast = Cast.new()
	var stage := Node2D.new()
	root.add_child(stage)
	var clock := 0.0
	for role in ["chef", "cashier", "waiter", "cleaner", "guest"]:
		var rig = Cast.Rig.new()
		var ok = rig.setup(stage, 1, role)
		assert(ok and rig.skeleton.get_bone_count() == 16)
		assert(stage.get_child_count() == 0, "Rig viewport displaced a canvas painter")
		for direction in 8:
			for frame in 24:
				var joints = cast._sample("walk", frame, true)[1]
				rig.apply("walk", joints, direction*TAU/8, clock, 0, false, 0, [])
				clock += 1.0/30
				for bone in rig.skeleton.get_bone_count():
					assert(rig.skeleton.get_bone_pose(bone).is_finite())
		for action in ["cooking","taking_order","taking_payment","washing","wiping","sweeping","mopping","serving","paying","eating","drinking"]:
			for frame in 31:
				var seated = action in ["eating","drinking"]
				var joints = cast._sample("seat4" if seated else "idle0", 0)[1]
				var t = frame/30.0
				Cast.CastMotion.animate(joints,action,"none",t,clock,1,seated,{"washing_seconds":t,"cooking_elapsed":t},{"elapsed":t})
				for joint in joints.values():
					assert(joint.is_finite() and absf(joint.basis.determinant()-1)<.01)
		rig.view.free()
	await process_frame
	cast.travel("guest_1", Vector2.ZERO)
	await process_frame
	var state = cast.travel("guest_1", Vector2(.05,0))
	assert(state.moving)
	var phase = state.cycle
	var again = cast.travel("guest_1", Vector2(.05,0))
	assert(again.moving and again.cycle==phase)
	await process_frame
	assert(not cast.travel("guest_1",Vector2(.05,0)).moving)
	stage.free()
	print("PASS live cast, eight headings, action bones, painter isolation and stride")
	quit()
