extends SceneTree
## godot --headless --path game --script res://terrain/sleeper/check_ride.gd

func _initialize():
	run.call_deferred()

func run():
	var visit=load("res://terrain/sleeper/visit.tscn").instantiate()
	root.add_child(visit)
	visit.capturing=true
	var ok=visit.cycle_check()
	for line in 2:
		visit.board(line)
		visit.tick_train(4.)
		ok=visit.trial() and ok
		visit.board(line,true)
		ok=ok and visit.foot.is_finite() and visit.foot.y<=.2
		var initial=visit.viewpoint()
		var peak=0.
		for i in 650:
			visit.tick_train(.05)
			ok=ok and not visit.rig.cycle.can_cross() and visit.viewpoint().is_finite()
			for car in visit.rig.count:
				var pose=visit.rig.get_child(car).transform
				for end in [-7.6,7.6]:
					var at=visit.rig.anchor+visit.spacing*car-visit.rig.cycle.distance+end
					var axle=pose*Vector3(end,0,0)-Vector3.UP*1.12
					peak=maxf(peak,axle.distance_to(visit.rig.along(at)))
		print("Line ",line+1," rail error ",peak," m, travel ",visit.viewpoint().distance_to(initial))
		ok=ok and peak<.025 and visit.viewpoint().distance_to(initial)>72.
		for car in visit.rig.count:
			visit.rig.refresh(car)
			visit.rig.sync()
			for panel in visit.rig.portals:ok=ok and panel[0].position.is_zero_approx()
			for node in visit.rig.get_child(car).find_children("*","MeshInstance3D",true,false):
				if node.is_visible_in_tree():ok=ok and node.get_aabb().is_finite()
	print("RIDE PASS ",ok)
	visit.effects.music.stop()
	visit.effects.player.stop()
	visit.queue_free()
	await process_frame
	quit(0 if ok else 1)
