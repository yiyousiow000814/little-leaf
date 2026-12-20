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


func run():
	for id in [1,2,3]:
		var guest = cast.acquire(root,id,"guest")
		var peer = cast.acquire(root,id+3,"guest")
		check(guest.pool_key=="guest:"+["rabbit","fox","bear"][id-1],"guest species order")
		check(guest.actor!=peer.actor and guest.skeleton!=peer.skeleton,"distinct posing state")
		check(guest.actor.get_world_3d()!=peer.actor.get_world_3d(),"distinct character layers")
		for part in guest.actor.find_children("*","MeshInstance3D",true,false):
			if part.name in ["Pad","Sling","Hat","PadSkin"]:check(not part.visible,"guest hides staff equipment")
		var joints = cast._sample("idle0",0)[1]
		guest._blink_at=2.0
		for t in [1.8,2.0,2.3]:
			guest.expression(joints,t,0,0,false)
			check(is_equal_approx(guest.face.get_blend_shape_value(0),1.0 if t==2.0 else 0.0),"blink closes and reopens")
			check(is_zero_approx(peer.face.get_blend_shape_value(0)),"blink stays local")
		var actor = weakref(guest.actor)
		var view = guest.view
		var mesh = guest.face.mesh
		cast.pool_release(guest)
		var next = cast.acquire(root,id+6,"guest")
		check(next.view==view and actor.get_ref()==null and next.face.mesh==mesh and not next.breathing_ready,"reassignment resets the pose and reuses the mesh")
		for frame in 24:
			var pose = cast._sample("walk",frame,true)[1]
			next.apply("walk",pose,frame*TAU/24,frame*.04,0,false,0,[],false)
			for bone in next.skeleton.get_bone_count():
				check(next.skeleton.get_bone_global_pose(bone).is_finite(),"finite walk transform "+next.joint_names[bone])
		next.view.free()
		peer.view.free()
	var report = {"checks":checks,"failures":failures}
	print("CHARACTER_APPEARANCE_RESULT ",JSON.stringify(report))
	quit(0 if failures.is_empty() else 1)
