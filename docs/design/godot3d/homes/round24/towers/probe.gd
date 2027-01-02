extends "through_walk.gd"

func visit():
	stage="approach"
	var street:=Vector3(subject.start[0],subject.start[1],subject.start[2])
	var door:=Vector3(subject.route[0][0],subject.route[0][1],subject.route[0][2])
	game.cam.look_at_from_position(street+Vector3.UP*walker.EYE,door)
	walker.enter(game.cam.position)
	for i in 6000:
		await process_frame
		if i<5:continue
		if i%100==0:OS.delay_msec(4)
		# A far silhouette can be deliberately superseded by the opening
		# facade. Wait for all collision-bearing pages in the walk area.
		var ready:bool=not rural or rural.active.has(subject.id)
		if rural and rural.streams.has(subject.id) and not rural.wanted.has(subject.id) and horizontal(street-door).length()>48.:
			# The destination is not streamed yet. Insist on the local
			# collision pages instead. The door must load before entry.
			ready=true
			for key in rural.wanted:
				if rural.wanted[key]<48. and not rural.active.has(key):
					ready=false
					break
		for key in places.wanted:
			if key>=0 and places.cells[key][1]!=3 and not places.active.has(key):
				if places.cells[key][0].grow(street.distance_to(door)+20.).has_point(street):
					ready=false
					break
		if ready:break
		if i==5999:return reject("stream_wait")
	walker.refresh()
	for i in 3:await physics_frame
	walker.settle_spawn(.05)
	walker.foot.y=walker.ground(walker.foot)
	if not await load_near():return false
	trace.append(walker.foot)

	var threshold:=0
	for p in subject.route:
		var target:=Vector3(p[0],p[1],p[2])
		walker.cast.from=target+Vector3.UP*.06
		walker.cast.to=target-Vector3.UP*.06
		var hit=game.get_world_3d().direct_space_state.intersect_ray(walker.cast)
		if hit.is_empty():print("MISSING ",subject.id," ",target)
		elif walker.barrier(target):print("BARRIER ",subject.id," ",target)
	for i in subject.route.size():
		stage="step_%d"%(i+1)
		var p=subject.route[i]
		var target:=Vector3(p[0],p[1],p[2])
		if i==0:
			if not await go(target,.075):return false
		else:
			if not await stride(target):return false
		if absf(walker.foot.y-target.y)>.075:return reject("tread",str(walker.foot," -> ",target))
	visits.append(trace.size()-1)
	stage="return"
	var count:=trace.size()
	for k in range(count-2,-1,-1):
		if k<threshold:entered=false
		var dest:=trace[k]
		if not await stride(dest):return false
		if absf(walker.foot.y-dest.y)>.095:return reject("return_level",str(walker.foot," -> ",dest))
	if walker.foot.distance_to(trace[0])>.01:return reject("street_return")
	if visits.size()!=int(subject.storeys):return reject("floor_count")
	return true
