extends SceneTree

func _initialize():call_deferred("run")

func run():
	var game=load("res://terrain/world.tscn").instantiate()
	root.add_child(game)
	game.set_process(false)
	var walk=game.walk
	walk.probe.shape.radius=.29
	var failed=0
	var routes=JSON.parse_string(FileAccess.get_file_as_string("../tools/country/answered_steps.json"))
	for key in routes:
		if OS.get_cmdline_user_args() and not key in OS.get_cmdline_user_args():continue
		var path=PackedVector3Array()
		for p in routes[key]:path.append(Vector3(p[0],p[2],p[1]))
		var c=path[path.size()/2]
		game.cam.look_at_from_position(c+Vector3(4,6,4),c)
		game.update_lod(true)
		var places=game.get_node("places")
		for k in 550:
			await process_frame
			if k>10 and places.active.size()==places.wanted.size():break
		for direction in 2:
			if direction:path.reverse()
			walk.foot=path[0]
			walk.refresh()
			await physics_frame
			await physics_frame
			walk.foot.y=walk.ground(walk.foot)
			var start=walk.foot
			var steps=0
			var grade=0.
			var ok=true
			for i in range(1,path.size()):
				var delta=path[i]-path[i-1]
				delta.y=0.
				var n=ceili(delta.length()/.042)
				for j in n:
					if steps%56==0:
						walk.refresh()
						await physics_frame
						await physics_frame
					var stride=path[i-1].lerp(path[i],float(j+1)/n)-walk.foot
					stride.y=0.
					var last=walk.foot.y
					if not walk.advance(stride):
						var point=walk.foot+stride
						point.y=walk.ground(point)
						print("stopped ",key," run ",direction," world ",walk.foot," next ",point," blocked ",walk.barrier(point)," DEM ",game.height_at(point.x,point.z))
						for collision in game.get_world_3d().direct_space_state.intersect_shape(walk.probe,5):
							print("barrier ",collision.collider.get_path())
							var curb=collision.collider.get_parent()
							if curb is MeshInstance3D:
								var tri=curb.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
								var count=0
								for k in range(0,tri.size(),3):
									var box=AABB(curb.to_global(tri[k]),Vector3.ZERO).expand(curb.to_global(tri[k+1])).expand(curb.to_global(tri[k+2]))
									if box.grow(.31).has_point(point+Vector3.UP*.65):
										print("mesh ",box)
										count+=1
										if count>8:break
						ok=false
						break
					steps+=1
					if absf(last-walk.foot.y)>.20:print("rise ",last," to ",walk.foot)
					grade=maxf(grade,absf(last-walk.foot.y))
				if not ok:break
			if not ok or grade>.20 or absf(walk.foot.y-path[-1].y)>.24:failed+=1
			print("Walk ",key," run ",direction," steps ",steps," max delta ",grade," start ",start," end ",walk.foot)
			walk.leave()
	game.queue_free()
	await process_frame
	quit(int(failed>0))
