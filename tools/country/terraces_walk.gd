extends SceneTree
func _initialize():call_deferred("run")
func run():
	var game=load("res://terrain/world.tscn").instantiate()
	root.add_child(game)
	game.set_process(false)
	var walk=game.walk
	walk.probe.shape.radius=.29
	var failed=0
	for r in JSON.parse_string(FileAccess.get_file_as_string("res://terrain/terraces/site.json")):
		var id=int(r[0])
		if id not in [11219,11495]:continue
		var c=Vector3(r[1],r[2],r[3])
		game.cam.look_at_from_position(c+Vector3(9,8,9),c)
		game.update_lod(true)
		var places=game.get_node("places")
		for k in 660:
			await process_frame
			if k>10 and places.active.size()==places.wanted.size():break
		var frame=game.get_node("terraces").active[id]
		var path
		if id==11219:
			frame=frame.get_node("BrickStairs")
			path=[Vector3(-.51,-9.68,.035),Vector3(-.51,-6.6166667,-8.12),
				Vector3(.91,-6.6166667,-8.12),Vector3(.91,-3.5533333,-.48),
				Vector3(-.51,-3.5533333,-.48),Vector3(-.51,-.49,-9.05)]
		else:
			path=[Vector3(6.63,-4.453,2.6),Vector3(6.855,-4.453,2.60),Vector3(6.855,-5.6206,5.15),Vector3(5.485,-5.6206,5.15),Vector3(5.485,-7.04,8.33)]
		for direction in 2:
			if direction:path.reverse()
			walk.foot=frame.to_global(path[0])
			var steps=0
			var grade=0.
			var ok=true
			for i in range(1,path.size()):
				var delta=path[i]-path[i-1]
				delta.y=0.
				var n=ceili(delta.length()/.042)
				var stride=frame.global_basis*delta/n
				for j in n:
					if j%48==0:
						walk.refresh()
						await physics_frame
						await physics_frame
					var last=walk.foot.y
					if not walk.advance(stride):
						var point=walk.foot+stride
						point.y=walk.ground(point)
						print("stopped ",id," run ",direction," local ",frame.to_local(walk.foot)," world ",walk.foot," next ",frame.to_local(point)," blocked ",walk.barrier(point))
						ok=false
						break
					steps+=1
					grade=maxf(grade,absf(last-walk.foot.y))
				if not ok:break
			if not ok or grade>.24:failed+=1
			print("Walk ",id," run ",direction," steps ",steps," max delta ",grade," end ",frame.to_local(walk.foot))
			walk.leave()
	game.queue_free()
	await process_frame
	quit(int(failed>0))
