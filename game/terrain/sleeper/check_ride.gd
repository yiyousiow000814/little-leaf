extends SceneTree
## godot --headless --path game --script res://terrain/sleeper/check_ride.gd

func _initialize():
	run.call_deferred()

# Inspect the runtime mesh rather than the unmodified GLB. Every section
# must retain four edges with height, rather than a zero-thickness cap.
static func roof_sections(room):
	var count=0
	for node in room.find_children("*","MeshInstance3D",true,false):
		for i in node.mesh.get_surface_count():
			var mat=node.get_surface_override_material(i)
			if not mat is ShaderMaterial or mat.get_shader_parameter("rib")!=true:continue
			var v=node.mesh.surface_get_arrays(i)[Mesh.ARRAY_VERTEX]
			if v.size()%4!=0:return -1
			for j in range(0,v.size(),4):
				if v[j].distance_to(v[j+3])<.04 or v[j].distance_to(v[j+1])<.04:return -1
			count+=v.size()/4
	return count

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
			if line==1:
				var sections=roof_sections(visit.rig.parts["2_"+str(car+1)+"_near"])
				print("Car ",car+1," rib sections ",sections)
				ok=sections==[143,138,88,126][car]*51 and ok
			for panel in visit.rig.portals:ok=ok and panel[0].position.is_zero_approx()
			for node in visit.rig.get_child(car).find_children("*","MeshInstance3D",true,false):
				if node.is_visible_in_tree():ok=ok and node.get_aabb().is_finite()
	print("RIDE PASS ",ok)
	visit.effects.music.stop()
	visit.effects.player.stop()
	visit.queue_free()
	await process_frame
	quit(0 if ok else 1)
