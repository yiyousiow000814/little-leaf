extends SceneTree
func _initialize():run.call_deferred()

func run():
	var w=preload("res://terrain/world.tscn").instantiate()
	w.manual=true
	root.add_child(w)
	w.set_process(false)
	w.sky.hour=14.
	w.sky.rate=0.
	w.cam.look_at_from_position(Vector3(7296.,65.8,8652.),Vector3(7296.,63.2,8655.))
	w.walk.foot=w.cam.position-Vector3.UP*1.7
	w.update_lod(true)
	for i in 120:
		if i%5==0:w.update_lod()
		await process_frame
	var holder=w.get_node("entries/wheat/SlopeHomes")
	var t=holder.global_transform
	var house=holder.houses
	var failures=0
	# Missing GLB textures can leave an empty node even with valid collisions.
	for part in ["house_51_store_post","house_51_store_a","house_51_store_b","house_51_door_S","house_51_door_W","house_84_door_S","house_84_door_N"]:
		var node=house.get_node_or_null("Near/"+part)
		if not node or (not node is MeshInstance3D and node.find_children("*","MeshInstance3D",true,false).is_empty()):
			push_error("Empty door assembly "+part)
			failures+=1
	var shapes=house.find_children("*","CollisionShape3D",true,false).size()
	print("shapes ",shapes," lamps ",house._spill.size()," fish ",house._fish.size())
	if shapes!=174 or house._spill.size()!=6 or house._fish.size()!=3:failures+=1
	for id in house.WAIT_INSIDE:
		house.set_open(id,true)
		if house.is_open(id):failures+=1
	w.get_node("entries").set_process(false)
	w.walk.refresh()
	for id in holder.GATES:
		house.set_open(id,true,.1)
	await create_timer(.65).timeout
	for id in holder.GATES:
		if not house.is_open(id):failures+=1
		var n=house._car if id=="11084_车门" else house._leaf[id]
		var offset=n.position.x-house._car_x if n==house._car else rad_to_deg(n.rotation.y-house._base[id])
		print(id," ",offset)
		if absf(offset-(-3.36 if n==house._car else house.LEAVES[id][1]))>.01:failures+=1
	var tests=[]
	for id in holder.GATES:
		var center=holder.GATES[id]
		var approach=Vector3(.91,0.,.413) if id=="11051_后院门" else Vector3.BACK
		var a=center-approach*.74
		var b=center+approach*(.41 if id=="11051_后院门" else .74)
		tests.append([a.x,a.z,center.y-1.5,b.x,b.z])
		tests.append([b.x,b.z,center.y-1.5,a.x,a.z])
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
	var start=house._fish.map(func(f):return f.node.position)
	await create_timer(1.).timeout
	for i in start.size():
		var delta=start[i].distance_to(house._fish[i].node.position)
		print("fish ",i," ",delta)
		if delta<.001:failures+=1
	print("failures ",failures)
	w.queue_free()
	await process_frame
	quit(failures)
