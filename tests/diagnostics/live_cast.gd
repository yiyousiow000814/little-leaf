extends SceneTree
## Run with --path game --script <absolute path to this file>. No cafe save.
const Cast = preload("res://scripts/rendering/live_cast.gd")

func _initialize():
	run.call_deferred()

func run():
	var cast = Cast.new()
	var stage := Node2D.new()
	root.add_child(stage)
	check_reuse(cast,stage)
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

func check_reuse(cast,stage):
	assert(cast.models.size()==3)
	for id in [1,2,3]:
		var rig=cast.acquire(stage,id,"guest")
		var peer=cast.acquire(stage,id+12,"guest")
		assert(rig.skeleton!=peer.skeleton and rig.view!=peer.view)
		assert(rig.uniform.mesh==peer.uniform.mesh)
		assert(rig.uniform.material_override==peer.uniform.material_override)
		var tint=peer.uniform.material_override
		var joints=cast._sample("walk",5,true)[1]
		rig.apply("walk",joints,1.2,2,0,false,0,[])
		rig.prop("plate",false,.5,1.0)
		rig.foreground()
		var old_skeleton=rig.skeleton
		var original_view=rig.view
		cast.pool_release(rig)
		assert(rig.view.render_target_update_mode==SubViewport.UPDATE_DISABLED)
		assert(rig.overlay.render_target_update_mode==SubViewport.UPDATE_DISABLED)
		var next=cast.acquire(stage,id+3,"guest")
		assert(next==rig and next.last_time<0 and next.pose.is_empty() and next.previous.is_empty())
		assert(next.view==original_view and not is_instance_valid(old_skeleton))
		assert(next.item=="" and not next.props.plate.visible)
		assert(next.uniform.material_override!=tint and peer.uniform.material_override==tint)
		next.apply("idle0",cast.clips.idle0[0][1],0,3,0,false,0,[])
		peer.apply("idle0",cast.clips.idle0[0][1],0,3,0,false,0,[])
		for bone in next.skeleton.get_bone_count():
			assert(next.skeleton.get_bone_pose(bone).is_equal_approx(peer.skeleton.get_bone_pose(bone)))
		var third=cast.acquire(stage,id+6,"guest")
		cast.pool_release(next)
		cast.pool_release(peer)
		cast.pool_release(third)
		assert(third.view.is_queued_for_deletion())
		assert(cast.idle_rigs[next.pool_key].size()==2)
	var waiter=cast.acquire(stage,0,"waiter")
	waiter.fit_to_screen(4.0)
	cast.pool_release(waiter)
	assert(waiter.view.is_queued_for_deletion())
