extends SceneTree
## Headless in the running streamed world, not an isolated collision fixture.
var scene
var ship
var cabin
var records := []
var errors := 0

func _initialize():run.call_deferred()

func mount(id:int,eye:Vector3):
	scene.cam.position=eye
	scene.update_lod(true)
	for i in 12:await physics_frame
	var slot=scene.get_node("boats").afloat[id]
	ship=slot.root
	cabin=slot.cabin
	assert(cabin.cabin.visible and not cabin.proxy.visible)

func route(label:String,path:Array,expected:=true):
	var walk=scene.walk
	var start:Vector3=ship.to_global(path.front())
	walk.enter(start+Vector3.UP*1.51)
	var ok:=true
	var rise:=0.
	var count:=0
	var travel:=0.
	var initial:Vector3=ship.to_local(walk.foot)
	if absf(initial.y-path.front().y)>.14:
		print("SPAWN ",label," ",initial," target ",path.front())
		errors+=1
	for j in range(1,path.size()):
		var a:Vector3=path[j-1]
		var b:Vector3=path[j]
		var n:=ceili(a.distance_to(b)/.045)
		for i in range(1,n+1):
			var goal:Vector3=ship.to_global(a.lerp(b,float(i)/n))
			var prev:Vector3=walk.foot
			var delta:=goal-prev
			delta.y=0.
			if not walk.advance(delta):
				ok=false
				break
			rise=maxf(rise,absf(walk.foot.y-prev.y))
			travel+=prev.distance_to(walk.foot)
			count+=1
		if not ok:break
	var end_point:Vector3=ship.to_local(walk.foot)
	if ok!=expected or ok and end_point.distance_to(path.back())>.12:
		print("FAIL ",label," at ",end_point," wanted ",path.back()," pass ",ok)
		errors+=1
	var record:="%s,%s,%s,%d,%.4f,%.4f,%.4f,%.4f,%.4f"%[label,expected,ok,count,travel,rise,end_point.x,end_point.y,end_point.z]
	print(record)
	records.append(record)
	walk.leave()

func both(label:String,path:Array):
	route(label+"-in",path)
	var back:=path.duplicate()
	back.reverse()
	route(label+"-out",back)

func open_panel(i:int,eye:Vector3):
	var p:Vector3=ship.to_global(eye)
	var aim:Vector3=p.direction_to(ship.to_global(cabin.doors[i].centre))
	if not cabin.toggle(p,aim):
		print("CONTROL ",i)
		errors+=1
	for tick in 58:await physics_frame
	assert(cabin.doors[i].phase==1.)

func run():
	scene=load("res://terrain/world.tscn").instantiate()
	root.add_child(scene)
	scene.set_process(false)
	scene.manual=true
	await mount(225,Vector3(11121,4.6,10331))
	var ramp=[Vector3(-19.82,2.82,0.),Vector3(-15.,2.596,0.),Vector3(-11,2.62,0.)]
	both("ramp",ramp)
	both("turntable",[Vector3(-11,2.62,-.85),Vector3(5.,2.64,-.85)])
	var steps=[Vector3(-11.,2.62,0.),Vector3(-10.6,2.62,2.66),
		Vector3(-9.70,2.62,2.66),Vector3(-5.81,5.55,2.66),
		Vector3(-5.81,5.55,.10),Vector3(5.4,5.55,.10)]
	both("stairs",steps)
	# Start on the flat portion of the permanent port slab and cross the
	# moving ramp, stern threshold, each of 14 treads and the lounge.
	var full:=[Vector3(-24.,2.80,0.)]
	full.append_array(ramp)
	full.append_array(steps.slice(1))
	both("quay-lounge",full)
	for i in 2:
		var signum:=2.*i-1.
		var x:float=-9.77 if i else -9.63
		var door=[Vector3(x,5.55,1.17*signum),Vector3(x,5.5,3.73*signum)]
		route("door%d-closed"%i,door,false)
		await open_panel(i,Vector3(x,7.,2.7*signum))
		both("door%d"%i,door)
	await mount(248,Vector3(24816.04,3.,10403.29))
	for i in 3:
		var z:float=1. if i==1 else -1.
		var door=[Vector3(-5.33,1.45,2.43*z),Vector3(-5.33,1.48,0.)]
		if i==2:door=[Vector3(-8.,1.45,0.),Vector3(-5.33,1.48,0.)]
		route("bus%d-closed"%i,door,false)
		await open_panel(i*2,door.front()+Vector3.UP*1.48)
		both("bus%d"%i,door)
	both("boat-through",[Vector3(-5.33,1.45,2.43),Vector3(-5.33,1.48,0.),Vector3(-8.,1.45,0.)])
	for side in [-1.,1.]:
		both("aisle%d"%int(side),[Vector3(-5.33,1.48,.1*side),
			Vector3(-4.6,1.48,1.24*side),Vector3(2.12,1.48,1.24*side),
			Vector3(2.62,1.48,.72*side),Vector3(3.72,1.48,.72*side)])
	if not OS.get_environment("WALK_REPORT").is_empty() and errors==0:
		var f:=FileAccess.open(OS.get_environment("WALK_REPORT"),FileAccess.WRITE)
		f.store_line("route,expected,pass,steps,distance_m,max_step_m,end_x,end_y,end_z")
		for row in records:f.store_line(row)
		f.close()
	print("PASSAGES ",records.size()," errors ",errors)
	scene.queue_free()
	for i in 4:await process_frame
	quit(1 if errors else 0)
