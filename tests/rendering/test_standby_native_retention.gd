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


# A settled skeleton must give the same joint transforms as a full update.
# Force the reference through the uncached path on every sample.
func run():
	for role in ["chef","cashier","waiter","cleaner","guest"]:
		for id in ([1,2,3] if role=="guest" else [0]):
			var live = cast.acquire(root,id,role)
			var reference = cast.acquire(root,id,role)
			for yaw in [0.0,PI]:
				for step in 17:
					var t = float(step)/16
					var joints = cast._sample("idle0",0)[1]
					Cast.CastMotion.animate(joints,"standby","none",t,t,id,false,{}, {})
					live.apply("idle0",joints,yaw,t,0,false,0,[],true)
					reference.apply("idle0",joints,yaw,t,0,false,0,[],false)
					for bone in live.skeleton.get_bone_count():
						check(live.skeleton.get_bone_pose(bone).is_equal_approx(reference.skeleton.get_bone_pose(bone)),"retained stance differs at "+live.joint_names[bone])
				check(live.breathing_ready,"settled stance becomes reusable")
				var moving = cast._sample("walk",5)[1]
				live.apply("walk",moving,yaw,1.05,0,false,0,[],false)
				reference.apply("walk",moving,yaw,1.05,0,false,0,[],false)
				check(not live.breathing_ready,"walking invalidates reuse")
				live.apply("walk",moving,yaw,1.3,0,false,0,[],false)
				check(live.pose["Paw.L"].is_equal_approx(moving["Paw.L"]),"moving palm updates")
				reference.apply("walk",moving,yaw,1.3,0,false,0,[],false)
			reference.view.free()
			var observed = weakref(live.actor)
			live.view.free()
			check(observed.get_ref()==null,"viewport releases the actor")
	var report = {"checks":checks,"failures":failures,"scope":"3D skeleton transforms and lifetime, no pixel claims"}
	if OS.get_environment("OUTPUT")!="":
		FileAccess.open(OS.get_environment("OUTPUT"),FileAccess.WRITE).store_string(JSON.stringify(report,"  "))
	print("STANDBY_NATIVE_RETENTION_RESULT ",JSON.stringify(report))
	quit(0 if failures.is_empty() else 1)
