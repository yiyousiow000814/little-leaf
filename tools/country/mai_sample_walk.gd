extends SceneTree
func _initialize():run.call_deferred()

func run():
	var w=preload("res://terrain/world.tscn").instantiate()
	w.manual=true
	root.add_child(w)
	w.set_process(false)
	var t=Transform3D(Basis(Vector3.UP,deg_to_rad(231.34)),Vector3(7287.26,64.20,8528.13))
	w.cam.position=t*Vector3(.08,1.6,1.)
	w.walk.foot=w.cam.position-Vector3.UP*1.7
	w.update_lod(true)
	for i in 120:
		if i%5==0:w.update_lod()
		await process_frame
	var holder=w.get_node("entries/wheat/Sample11082")
	var house=holder.house
	print("loaded ",house.find_children("*","MeshInstance3D",true,false).size()," ",house.find_children("*","CollisionShape3D",true,false).size()," interior ",holder.inside)
	for key in house.LEAVES:house.set_open(key,false,.05)
	w.get_node("entries").set_process(false)
	w.walk.refresh()
	await create_timer(.88).timeout
	var closed={}
	for key in house.LEAVES:
		closed[key]=house._leaf[key].rotation.y
		house.set_open(key,true,.05)
	var failures=0
	if not w.walk.barrier(t*Vector3(.08,0.,-.165)):
		print("FAIL closed front door")
		failures+=1
	await create_timer(.15).timeout
	for key in house.LEAVES:
		var degrees=rad_to_deg(house._leaf[key].rotation.y-closed[key])
		print(key," ",degrees)
		if absf(degrees-house.LEAVES[key][1])>.02:failures+=1
	var tests=[
		[.08,6.4,-.85,.08,-1.15],
		[7.05,6.4,-.75,7.05,-1.33],
		[2.15,-9.65,-.15,2.15,-7.68],
		[1.5,1.05,-.15,5.8,1.05],
		[6.55,-1.10,-.61,6.55,-3.8]]
	for line in tests.duplicate():
		tests.append([line[3],line[4],0. if line[4]< -2. or line[4]<= -1.15 and line[0]<1. else -.62,line[0],line[1]])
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
			if not w.walk.advance(delta):
				var dst=w.walk.foot+delta
				dst.y=w.walk.ground(dst)
				w.walk.barrier(dst)
				var hits=w.get_world_3d().direct_space_state.intersect_shape(w.walk.probe,2)
				print("FAIL ",line," at ",t.affine_inverse()*dst," from ",h," to ",dst.y," ",hits.map(func(hit):return hit.collider.get_path()))
				failures+=1
				break
			peak=maxf(peak,absf(w.walk.foot.y-h))
		print("END ",t.affine_inverse()*w.walk.foot," peak ",peak)
	w.queue_free()
	await process_frame
	quit(failures)
