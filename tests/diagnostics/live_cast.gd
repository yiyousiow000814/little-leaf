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
		assert(rig.face.get_blend_shape_count()==3)
		var rest=cast._sample("tuck",16.0)[1]
		var root_pose=rest.Root
		Cast.rest_paws(rest,1.0)
		var peaks=Vector3.ZERO
		var moved=false
		var tail_peak=0.0
		for i in 600:
			var t=i/30.0
			var sample=rest.duplicate()
			rig.expression(sample,t,1.0,.41 if i>=180 and i<219 else 0.0,false)
			for slot in 3:
				peaks[slot]=maxf(peaks[slot],rig.face.get_blend_shape_value(slot))
			moved=moved or not sample.Head.is_equal_approx(rest.Head)
			assert(sample.Root==root_pose and sample["Foot.R"]==rest["Foot.R"])
			if rig.brush:
				var values=[]
				rig.rest_brush(values,1.0,t,false)
				assert(values.size()==rig.brush.get_blend_shape_count())
				assert(values[14]==1.0)
				tail_peak=maxf(tail_peak,absf(values[19]))
		assert(moved and peaks.x>.90 and peaks.y>.28 and peaks.z>.28)
		assert(not rig.brush or tail_peak>.01)
		var quiet=rest.duplicate()
		rig.expression(quiet,20.0,1.0,.4,true)
		assert(quiet.Head==rest.Head and rig.face.get_blend_shape_value(1)==0)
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
