extends SceneTree
func _initialize():run.call_deferred()

func run():
	var w=preload("res://terrain/world.tscn").instantiate()
	w.manual=true
	root.add_child(w)
	w.set_process(false)
	w.sky.hour=14.
	w.sky.rate=0.
	w.cam.look_at_from_position(Vector3(8879.,66.,7042.),Vector3(8879.,65.7,7046.))
	w.walk.foot=w.cam.position-Vector3.UP*1.7
	w.update_lod(true)
	for i in 120:
		if i%5==0:w.update_lod()
		await process_frame

	var t=Transform3D(Basis(Vector3.UP,3.047),Vector3(8879.47,64.5,7044.92))
	var failures=0
	var area=w.get_node("places")
	area.set_process(false)
	w.walk.refresh()
	var tests=[]
	for pair in [[.07,0.],[1.88,10.]]:
		var x=pair[0]
		var z=pair[1]
		var pts=[]
		for i in range(-15,16):
			var pt=t*Vector3(x,0,-z+i*.10)
			w.walk.foot=pt
			pts.append(snappedf(w.walk.ground(pt),.001))
		if z==0.:
			for i in range(11,24):
				if absf(pts[i]-64.33)>.003:failures+=1
			if absf(pts[10]-64.50)>.003:failures+=1
			print("front outside / recess / step ",pts[19]," ",pts[13]," ",pts[10])
		tests.append([x,-z+1.3,0.,x,-z-1.3])
		tests.append([x,-z-1.3,0.,x,-z+1.3])
	var count=0
	for pivot in area.entries.leaves:
		var row=area.entries.leaves[pivot]
		if row[0].distance_to(t.origin)>11.:continue
		count+=1
		var front=row[0].distance_to(t.origin)<1.
		area.entries.tick(row[0]+Vector3.UP*1.65,1.)
		if absf(pivot.rotation.y-(-1.567 if front else 1.567))>.001:failures+=1
		if absf(row[3]-(1.05 if front else .90))>.001:failures+=1
		if absf(row[4]-(2.20 if front else 2.10))>.001:failures+=1
		area.entries.tick(row[0]+Vector3.UP*10.,1.)
		if absf(pivot.rotation.y)>.001:failures+=1
	if count!=2:failures+=1
	var panels=0
	for sash in get_nodes_in_group("mai_shutters"):
		if sash.owner_id=="864":
			panels+=1
			if not is_equal_approx(sash.height,1.45) or not is_equal_approx(sash.span,.525):failures+=1
	if panels!=2:failures+=1
	print("doors ", count, " shutter pairs ",panels)
	for line in tests:
		var a=t*Vector3(line[0],line[2],line[1])
		var b=t*Vector3(line[3],line[2],line[4])
		w.walk.foot=a
		w.walk.foot.y=w.walk.ground(a)
		var peak=0.
		for j in range(161):
			var delta=a.lerp(b,j/160.)-w.walk.foot
			delta.y=0.
			var h=w.walk.foot.y
			area.entries.tick(w.walk.foot+Vector3.UP*1.7,.05)
			if not w.walk.advance(delta):
				var dst=w.walk.foot+delta
				dst.y=w.walk.ground(dst)
				print("ray ",w.get_world_3d().direct_space_state.intersect_ray(w.walk.cast))
				w.walk.barrier(dst)
				var hits=w.get_world_3d().direct_space_state.intersect_shape(w.walk.probe,2)
				print("FAIL ",line," at ",t.affine_inverse()*dst," from ",h," to ",dst.y," ",hits.map(func(hit):return hit.collider.get_path()))
				failures+=1
				break
			peak=maxf(peak,absf(w.walk.foot.y-h))
		print("END ",t.affine_inverse()*w.walk.foot," peak ",peak)
	print("failures ",failures)
	w.queue_free()
	await process_frame
	quit(failures)
