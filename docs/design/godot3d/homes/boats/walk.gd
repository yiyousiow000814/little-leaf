extends SceneTree

var scene
var ferry
var hull
var steps:=0
var errors:=0
var paths:=0

func _initialize():call_deferred("run")

func pass_through(path:Array,should_pass:bool):
	var walk=scene.walk
	var start:Vector3=hull.to_global(path.front())
	walk.enter(start+Vector3.UP*1.51)
	var ok:=true
	for j in range(1,path.size()):
		var a:Vector3=path[j-1]
		var b:Vector3=path[j]
		var count:=ceili(a.distance_to(b)/.045)
		for i in range(1,count+1):
			var goal=hull.to_global(a.lerp(b,float(i)/count))
			var delta:Vector3=goal-walk.foot
			delta.y=0.
			if not walk.advance(delta):
				ok=false
				break
			steps+=1
		if not ok:break
	if should_pass!=ok:
		print("BLOCK ",path.front()," -> ",path.back()," expected ",should_pass," at ",hull.to_local(walk.foot))
		errors+=1
	elif should_pass:paths+=1
	walk.leave()

func run():
	scene=load("res://terrain/world.tscn").instantiate()
	root.add_child(scene)
	scene.set_process(false)
	scene.manual=true
	scene.cam.position=Vector3(1332.54,3.,10909.89)
	scene.update_lod(true)
	for i in 12:await physics_frame
	var ships=scene.get_node("boats")
	var slot=ships.afloat[82]
	hull=slot.root
	ferry=slot.cabin
	assert(ferry.cabin.visible and not ferry.proxy.visible)
	var routes=[
		[Vector3(-5.76,1.56,-2.32),Vector3(-5.76,1.58,0.)],
		[Vector3(-5.76,1.56,2.32),Vector3(-5.76,1.58,0.)],
		[Vector3(-7.83,1.39,-.85),Vector3(-5.78,1.58,-.85)],
		[Vector3(-.21,4.02,.08),Vector3(1.86,4.055,.08)]]
	for i in 4:
		var route=routes[i]
		pass_through(route,false)
		var eye=hull.to_global(route.front())+Vector3.UP*1.5
		var dir=eye.direction_to(hull.to_global(ferry.doors[i].centre))
		if not ferry.toggle(eye,dir) or not ferry.doors[i].open:
			print("CONTROL ",i)
			errors+=1
		for tick in 58:await physics_frame
		assert(ferry.doors[i].phase==1.)
		pass_through(route,true)
		route.reverse()
		pass_through(route,true)
	for route in [[Vector3(-5.72,1.58,0.),Vector3(3.42,1.58,0.)],
			[Vector3(-5.97,4.02,0.),Vector3(1.77,4.055,0.)]]:
		pass_through(route,true)
		route.reverse()
		pass_through(route,true)
	scene.cam.position=hull.to_global(Vector3(12.,6.,0.))
	for d in ferry.doors:d.open=false
	for tick in 58:await physics_frame
	for i in 4:
		assert(ferry.doors[i].phase==0.)
		pass_through(routes[i],false)
	scene.cam.position=hull.to_global(Vector3(19.,6.,0.))
	for i in 5:await physics_frame
	assert(not ferry.cabin and ferry.proxy.visible)
	print("WALK ",paths," steps ",steps," errors ",errors)
	scene.queue_free()
	for i in 4:await process_frame
	quit(1 if errors else 0)
