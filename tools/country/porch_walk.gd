extends SceneTree
func _initialize():call_deferred("run")
func run():
	var failed=false
	var views={
		"12420outer":[22269.576, 71.67, 12958.834, 22270.52, 71.08, 12953.058, 57, 14.1],
		"12865outer":[27001.273, 32.57, 9379.656, 27005.86, 31.98, 9383.29, 57, 14.1],
		"13032outer":[24407.276, 14.57, 14221.77, 24401.427, 13.98, 14221.979, 57, 14.1],
		"13035outer":[24364.956, 16.77, 14269.594, 24361.469, 16.18, 14264.894, 57, 14.1]
	}
	root.size=Vector2i(480,300)
	var world=preload("res://terrain/world.tscn").instantiate()
	world.manual=true
	root.add_child(world)
	world.set_process(false)
	world.sky.rate=0.
	world.sky.hour=12.6
	var cam=world.cam
	cam.near=.041
	var readings={"12420outer": ["12420", 22270.4715, 70.6, 12953.1457, 0.8723, 0.489, 1.0, 2.15, 0], "12865outer": ["12865", 27005.8073, 31.5, 9383.205, -0.8515, 0.5244, 1.0, 2.15, 0], "13032outer": ["13032", 24401.5222, 13.5, 14222.0094, 0.3081, -0.9514, 1.0, 2.15, 0], "13035outer": ["13035", 24361.4971, 15.7, 14264.99, 0.9584, -0.2856, 1.0, 2.15, 0]}
	for key in views:
		root.size=Vector2i(384,240)
		var row=views[key]
		var eye=Vector3(row[0],row[1],row[2])
		var target=Vector3(row[3],row[4],row[5])
		world.sky.hour=row[7] if row.size()>7 else 12.6
		cam.fov=row[6]
		cam.look_at_from_position(eye,target)
		world.atmosphere(1.)
		world.update_lod(true)
		world.walk.foot=eye-Vector3.UP*1.7
		var places=world.get_node("places")
		for j in 600:
			if j%6==0:world.update_lod()
			for tick in 3:places._process(0.)
			if j>55 and places.active.size()>=places.wanted.size():break
			await process_frame
		if readings.has(key):
			var a=readings[key]
			var o=Vector3(a[1],a[2],a[3])
			var axis=Vector3(a[4],0,a[5]).normalized()
			var into=-axis.cross(Vector3.UP)
			world.walk.foot=o
			world.walk.refresh()
			for j in 4:await physics_frame
			var t=preload("res://terrain/places/porch.gd").plan
			var spec=[]
			for area in t:
				if t[area].has(a[0]):spec=t[area][a[0]]
			var path=[o+into*(-2.65),o+into*(spec[5]+.72)]
			if a[0]=="13032":path=[o-into*2.65,o+into*2.58,o+into*2.58+axis*2.12]
			for reverse in 2:
				world.walk.foot=path[0]
				world.walk.foot.y=spec[1]+(.11 if reverse==0 else o.y-spec[1])
				world.walk.foot.y=world.walk.ground(world.walk.foot)
				var passed=true
				var highest=0.
				for segment in range(1,path.size()):
					var start=path[segment-1]
					var n=ceili(start.distance_to(path[segment])/.055)
					for j in range(1,n+1):
						var move=start.lerp(path[segment],float(j)/n)-world.walk.foot
						move.y=0.
						var h=world.walk.foot.y
						if not world.walk.advance(move):
							var pt=world.walk.foot+move
							pt.y=world.walk.ground(pt)
							print("BLOCK ",key," at ",snappedf((pt-o).dot(into),.01)," cross ",snappedf((pt-o).dot(axis),.01)," height ",h," to ",pt.y," barrier ",world.walk.barrier(pt))
							passed=false
							failed=true
							break
						highest=maxf(highest,absf(h-world.walk.foot.y))
					if not passed:break
				print("CROSS ",key," ",reverse," ",passed," max ",highest)
				path.reverse()
	world.queue_free()
	await process_frame
	quit(1 if failed else 0)
