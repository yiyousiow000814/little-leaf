extends "res://../tools/country/through_walk.gd"

func pt(p:Array)->Vector3:
	return Vector3(p[0],p[1],p[2])

func visit():
	var done=await super.visit()
	if not subject.has("out") or done or failure!="no_flight" or visits.size()+1!=subject.storeys:
		return done
	failure=""
	detail=""
	stage="down"
	# Retrace the real indoor stair first. There is no stair between the
	# lower dwelling and the separate hut with the door on the platform.
	var gate=subject.gates[0][0]
	var door:=Vector3(gate[0],gate[1],gate[2])
	var normal:=Vector3(gate[4],0.,-gate[3]).normalized()
	var count:=trace.size()
	for i in range(count-2,-1,-1):
		if not await stride(trace[i]):return false
		if absf(walker.foot.y-trace[i].y)>.095:return reject("down_level",str(walker.foot))
		if (walker.foot-door).dot(normal)<-.19:break
	stage="outside"
	var steps=subject.out[0]
	if not await go(pt(steps[0]),.07):return false
	for t in steps:
		if not await stride(pt(t)):return false
		if absf(walker.foot.y-t[1])>.07:return reject("tread",str(walker.foot," -> ",t))
	stage="deck"
	if not await go(pt(subject.out[1]),.105):return false
	if not await stride(pt(subject.out[2])):return false
	if absf(walker.foot.y-subject.out[2][1])>.105:return reject("deck",str(walker.foot))
	visits.append(trace.size()-1)
	stage="return"
	for i in range(trace.size()-2,-1,-1):
		if i<visits[0]:entered=false
		if not await stride(trace[i]):return false
		if absf(walker.foot.y-trace[i].y)>.095:return reject("return_level",str(walker.foot))
	if walker.foot.distance_to(trace[0])>.01:return reject("street_return")
	return visits.size()==int(subject.storeys)

func plan(goal:Vector3,tolerance:float):
	var path=super.plan(goal,tolerance)
	if path.is_empty() and subject.id in ["124","131","145","147","128","134"] and goal.distance_to(walker.foot)<7.:
		return grid_route(walker.foot,goal,tolerance,.108,4000)
	return path
