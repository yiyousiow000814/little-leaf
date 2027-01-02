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
				world.cam.position=last+Vector3.UP*1.51
				for ii in 5:
					world.update_lod()
					await process_frame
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
	await focus(Vector3(9311.,70.1,7109.),Vector3.BACK,Vector3.RIGHT)
	await both("through",[Vector3(0,-2,0),Vector3(0,46,-1.4),Vector3(1.10,46,-1.4),Vector3(1.10,47.8,-1.4),Vector3(3.1,47.8,-1.4),Vector3(3.1,49,-1.4)])
	for u in [-.5,.275,1.]:
		await both("east/"+str(u),[Vector3(u,39.2,0),Vector3(u,46,-1.4)])
	walker.leave()
	world.queue_free()
	for i in 6:await process_frame
	print("completed ",tested," failures ",failures)
	quit(1 if failures or tested!=8 else 0)
