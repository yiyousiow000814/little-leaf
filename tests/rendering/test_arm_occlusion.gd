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
	for role in ["chef","waiter","cashier","cleaner","guest"]:
		var rig=cast.acquire(root,1,role)
		var parts=rig.actor.find_children("*","MeshInstance3D",true,false)
		var front=[]
		for part in parts:
			if part.layers & 2:front.append(str(part.name))
		front.sort()
		# Rabbit paws are separate meshes. The fox and bear bake both into ForeLayer.
		var expected = ["Paw_L","Paw_R"] if Cast.Rig.species(1,role)==0 else ["ForeLayer"]
		check(front==expected,role+" isolates the correct reach meshes "+str(front))
		var now=0.0
		for direction in 8:
			for action in ["taking_payment","paying","cooking","washing","taking_order"]:
				for step in 21:
					var p=step/20.0
					now+=.05
					var joints=cast._sample("idle0",0)[1]
					Cast.CastMotion.animate(joints,action,"none",p,now,1,false,{}, {})
					rig.apply("idle0",joints,direction*PI/4,now,0,false,0,[],false)
					for side in ["L","R"]:
						var hand=rig.skeleton.get_bone_global_pose(rig.skeleton.find_bone("Paw."+side))
						check(hand.is_finite() and hand.basis.determinant()>0,"valid wrist orientation")
						var elbow=rig.skeleton.get_bone_global_pose(rig.skeleton.find_bone("Fore."+side))
						check(is_equal_approx(hand.origin.distance_to(elbow.origin),joints["Paw."+side].origin.length()),"forearm keeps its length")
			for cropped in [false,true,false]:
				rig.foreground(cropped)
				check(rig.overlay.get_camera_3d().cull_mask==2,"foreground excludes torso and head")
				check(rig.overlay.get_camera_3d().get_world_3d()==rig.actor.get_world_3d(),"foreground shares pose")
				check(rig.overlay.size==(rig.view.size/2 if cropped else rig.view.size),"reach crop resets across poses")
		rig.view.free()
	var report = {"checks":checks,"failures":failures}
	print("ARM_OCCLUSION_RESULT ",JSON.stringify(report))
	quit(0 if failures.is_empty() else 1)
