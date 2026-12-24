extends SceneTree
const Cast = preload("res://scripts/rendering/live_cast.gd")
var cast = Cast.new()
var checks = 0
var failures = []

func check(ok, label):
	checks += 1
	if not ok and label not in failures:
		failures.append(label)
		printerr("FAIL ",label)

func _initialize():
	run.call_deferred()


# World depth now comes from the same camera as the paw and body.
func run():
	var rig = cast.acquire(root,0,"cleaner")
	var now = 0.0
	for action in ["sweeping","mopping"]:
		var tool = "broom" if action=="sweeping" else "mop"
		for direction in 8:
			var yaw = TAU*direction/8
			var previous = Vector3.ZERO
			var previous_tip = Vector2.ZERO
			for step in 121:
				now += 1.0/60
				var p = step/120.0
				var joints = cast._sample("idle0",0)[1]
				var prop = Cast.CastMotion.animate(joints,action,"none",p,now,0,false,{}, {})
				var litter=Vector2(.07,.65).rotated(-yaw)
				var facing=rig.next_angle(yaw,now)
				var brush=Cast.broom_contact(litter,facing,p)
				if tool=="broom":
					Cast.CastMotion.broom_grip(joints,brush.rotated(Vector3.UP,-facing)/Cast.Rig.CHARACTER_SCALE,prop.scale)
				rig.apply("idle0",joints,yaw,now,0,false,0,[],false)
				rig.prop(prop.kind,false,prop.tilt,prop.scale)
				if tool=="broom":rig.sweep_to(brush)
				check(rig.item==tool and rig.props[tool].visible,"correct tool visible")
				check(rig.props[tool].get_world_3d()==rig.actor.get_world_3d(),"tools share body depth")
				var palm = rig.skeleton.get_bone_global_pose(rig.skeleton.find_bone("Paw.R")).origin
				check(rig.held.position.is_equal_approx(rig.actor.global_transform*palm),"grip tracks right paw")
				var tip = rig.held.transform*Vector3(0,-29,0)
				check(absf(tip.y-.25)<.01,"tool stays on floor")
				if tool=="broom":
					var ground_tip = Vector2(tip.x,tip.z)
					var debris = litter*39.0*sqrt(2.0)
					var distance = ground_tip.distance_to(debris)
					# A stationary or snapping tool can still pass the end contact check.
					# A 19-unit smoothstep over .68 phase travels at most .35 per sample.
					if p<=.28:check(distance>18.9,"stroke has a wind-up")
					if p>=.30 and p<=.95:
						check(distance<previous_tip.distance_to(debris),"bristles keep approaching debris")
					if p>=.28:check(ground_tip.distance_to(previous_tip)<.36,"no jumps in the stroke")
					if p>=.95:
						check(rig.held.scale.x>.99,"bristles remain visible until ownership changes")
						check(distance<.1,"stroke finishes on the debris")
					previous_tip=ground_tip
				if step>0:check(palm.distance_to(previous)<2,"grip moves continuously")
				previous=palm
				if step==60:
					for mesh in rig.props[tool].get_children():
						check((mesh.layers & rig.view.get_camera_3d().cull_mask)!=0,"tool visible to character camera")
			rig.prop("",false,0,0)
			check(not rig.props[tool].visible,"tool removed at release")
	rig.view.free()
	var report = {"checks":checks,"failures":failures}
	print("FLOOR_TOOL_DEPTH_RESULT ",JSON.stringify(report))
	quit(0 if failures.is_empty() else 1)
