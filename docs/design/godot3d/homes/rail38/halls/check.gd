extends SceneTree
var world
var walker
var failures:=0
var tested:=0
var basis: Transform3D

func _initialize():
	run.call_deferred()

func coords(pt: Vector3)->Vector3:
	return basis*pt

func route(key:String,points:Array):
	var count=0
	var peak=0.
	walker.foot=coords(points[0])
	var last:=Vector3.INF
	for j in range(1,points.size()):
		var start=coords(points[j-1])
		var goal=coords(points[j])
		var n=ceili((goal-start).length()/.085)
		for i in range(1,n+1):
			if last.distance_to(walker.foot)>3:
				last=walker.foot
				walker.refresh()
				await physics_frame
			var desired=start.lerp(goal,float(i)/n)
			var delta=desired-walker.foot
			delta.y=0.
			var before=walker.foot
			if not walker.advance(delta):
				print("FAIL ",key," at ",basis.affine_inverse()*before," to ",walker.ground(before+delta)-basis.origin.y)
				failures+=1
				return
			peak=maxf(peak,absf(walker.foot.y-before.y))
			count+=1
	if absf(walker.foot.y-coords(points[-1]).y)>.06:
		failures+=1
		print("LEVEL ",key," at ",basis.affine_inverse()*walker.foot," expected ",points[-1])
		return
	print("PASS ",key," peak ",peak," count ",count)
	tested+=1

func both(key:String,points:Array):
	await route(key,points)
	points.reverse()
	await route(key+" back",points)

func focus(origin:Vector3,u:Vector3,v:Vector3):
	basis=Transform3D(Basis(u,v,Vector3.UP),origin)
	var p=coords(Vector3(0,8,2))
	world.cam.position=p
	world.update_lod(true)
	var places=world.get_node("places")
	for i in 900:
		world.update_lod()
		await process_frame
		if i%15!=14:continue
		places.focus(p)
		if i>=59 and places.active.size()>=places.wanted.size():break
	await physics_frame
	await physics_frame

func run():
	world=load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.set_process(false)
	world.manual=true
	walker=preload("res://terrain/footpath.gd").new(world)
	await focus(Vector3(9881.99,88.3,9859.27),Vector3(.9394,0,-.3429),Vector3(-.3429,0,-.9394))
	await both("oldcity/front",[Vector3(.1,-4.8,.05),Vector3(.1,7,0)])
	await both("oldcity/stairs",[Vector3(.1,7,0),Vector3(.1,18.3,.91)])
	await both("oldcity/ramp",[Vector3(.1,7,0),Vector3(.1,12.3,0),Vector3(6.92,12.3,0),Vector3(6.92,13.7,0),Vector3(18,13.7,.84),Vector3(18,18.3,.84)])
	await both("oldcity/transfer",[Vector3(.1,17.5,.91),Vector3(35.4,17.5,.77),Vector3(35.4,16.4,.77)])
	for v in [26.7,43.5]:
		await both("oldcity/bridge/"+str(v),[Vector3(35.4,16.4,.77),Vector3(47,16.4,5.27),Vector3(47,v,5.27),Vector3(35.4,v,.77)])
	await focus(Vector3(6131.18,17.2,10851.77),Vector3(.1205,0,.9927),Vector3(.9927,0,-.1205))
	for y in [-4.2,4.2]:
		await both("coast/entrance/"+str(y),[Vector3(y,-5,-4.3),Vector3(y,2.2,-4.3)])
	for y in [-9,-3]:
		await both("coast/exit/"+str(y),[Vector3(y,6.7,3.2),Vector3(y,16.3,3.24)])
	await both("coast/hall",[Vector3(0,-5,-4.3),Vector3(0,2.4,-4.3),Vector3(7.89,2.4,-4.3),Vector3(7.89,8.5,-2.15),Vector3(9.26,8.5,-2.15),Vector3(9.26,3.3,0),Vector3(7.89,3.3,0),Vector3(7.89,7.9,1.6),Vector3(9.26,7.9,1.6),Vector3(9.26,3.3,3.2),Vector3(3,3.3,3.2),Vector3(3,16.3,3.21)])
	await both("coast/transfer",[Vector3(3,15.6,3.21),Vector3(29,15.6,3.11),Vector3(29,13.4,3.11)])
	await both("coast/bridge",[Vector3(29,13.4,3.11),Vector3(40,13.4,8.25),Vector3(40,24.7,8.25),Vector3(29,24.7,2.89)])
	await focus(Vector3(24451.5,12.5,13360),Vector3(-.0002,0,1),Vector3(1,0,.0002))
	await both("fogport/front",[Vector3(0,-5,-.78),Vector3(0,7,0)])
	for sign in [-1,1]:
		await both("fogport/stairs/"+str(sign),[Vector3(0,7,0),Vector3(0,12.3,-.01),Vector3(sign*5,12.3,1.03),Vector3(sign*5,16.25,1.03+sign*.025)])
	await both("fogport/transfer",[Vector3(5,15.6,1.06),Vector3(29,15.6,1.26),Vector3(29,13.2,1.26)])
	await both("fogport/bridge",[Vector3(29,13.2,1.26),Vector3(39,13.2,6.12),Vector3(39,23.8,6.12),Vector3(29,23.8,1.26)])
	walker.leave()
	world.queue_free()
	for i in 6:await process_frame
	print("completed ",tested," failures ",failures)
	quit(1 if failures else 0)
