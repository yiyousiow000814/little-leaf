extends SceneTree
func _initialize():run.call_deferred()

func run():
	var w=preload("res://terrain/world.tscn").instantiate()
	w.manual=true
	root.add_child(w)
	w.set_process(false)
	w.sky.hour=14.
	w.sky.rate=0.
	w.cam.look_at_from_position(Vector3(23343.,51.34,6852.),Vector3(23342.,50.7,6848.))
	w.walk.foot=w.cam.position-Vector3.UP*1.7
	w.update_lod(true)
	for i in 120:
		if i%5==0:w.update_lod()
		await process_frame

	var area=w.get_node("places")
	area.set_process(false)
	w.walk.refresh()
	var failures=0
	var inn=preload("res://terrain/places/onsen_inn.gd")
	var pts=[]
	var rooms=w.get_node("rooms").active.onsen.plans.filter(func(plan):return plan[0]=="226")
	if rooms.size()!=1 or Vector3(rooms[0][1],rooms[0][2],rooms[0][3]).distance_to(inn.FRONT)>.003:failures+=1
	var doors=[]
	for pivot in area.entries.leaves:
		var p=area.entries.leaves[pivot]
		if p[0].distance_to(Vector3(23342.01,49.45,6847.47))<.05:doors.append(pivot)
	if doors.size()!=2:failures+=1
	for is_open in [false,true,false]:
		area.entries.tick(inn.at(-3.27,1.6,0. if is_open else 5.),1.)
		for pivot in doors:
			var p=area.entries.leaves[pivot]
			var travel=(pivot.position-p[2]).dot(inn.RIGHT)
			var expected=0. if not is_open else (-1.1 if p[5]==3 else 1.1)
			print("slide ",travel," / ",expected)
			if absf(travel-expected)>.005:failures+=1
	for pass_id in 6:
		if pass_id%2==0:
			var x:float=[-3.27,-3.94,-2.59][pass_id/2]
			pts=[inn.at(x,inn.street(x),2.7),inn.at(x,0.,0.),inn.at(x,0.,-1.38),inn.at(x,0.,-2.33)]
		w.walk.foot=pts[0]
		w.walk.foot.y=w.walk.ground(pts[0])
		print("start ",w.walk.foot)
		var last=w.walk.foot.y
		for i in range(1,pts.size()):
			var a=pts[i-1]
			var b=pts[i]
			var n=ceili(a.distance_to(b)/.04)
			for j in range(1,n+1):
				var dst=a.lerp(b,float(j)/n)
				var delta=(dst-w.walk.foot).slide(Vector3.UP)
				area.entries.tick(w.walk.foot+Vector3.UP*1.7,.05)
				var h=w.walk.foot.y
				if not w.walk.advance(delta):
					dst.y=w.walk.ground(dst)
					w.walk.barrier(dst)
					var hits=w.get_world_3d().direct_space_state.intersect_shape(w.walk.probe,2)
					print("FAIL ",dst," from ",w.walk.foot," ",hits.map(func(hit):return hit.collider.get_path()))
					failures+=1
					break
				if absf(w.walk.foot.y-last)>.08:
					last=w.walk.foot.y
					print(w.walk.foot)
				if absf(w.walk.foot.y-h)>.185:failures+=1
		print("END ",w.walk.foot)
		pts.reverse()
	print("failures ",failures)
	w.queue_free()
	await process_frame
	quit(failures)
