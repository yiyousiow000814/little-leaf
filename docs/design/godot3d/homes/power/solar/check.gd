extends SceneTree
var world
var failures:=0
var s
var old_counts:=0

func _initialize():
	run.call_deferred()

func check(ok:bool,label:String):
	if not ok:
		failures+=1
		print("FAIL ",label)

func examine(which:int,eye:Vector3):
	world.walk.enter(eye)
	var places=world.get_node("places")
	for i in 1800:
		await process_frame
		places.lock.lock()
		var end=places.work.is_empty() and places.busy==-2147483648 and places.results.is_empty()
		places.lock.unlock()
		if end and places.uploading.is_empty():break
		OS.delay_msec(2)
	world.walk.refresh()
	await physics_frame
	await physics_frame
	check(s.site==which and s.body!=null,"site")
	var spec=s.rows[which]
	var mm:MultiMesh=s.active.get_node("sol_panel").multimesh
	check(mm.instance_count==spec.p.size(),"row count")
	var max_tilt:=0.
	var hits:=0
	var pins:=0
	var worst:=0.
	var high:=-99.
	var low:=99.
	for i in spec.p.size():
		var m=s.active.global_transform*s.poses[i]
		max_tilt=maxf(max_tilt,absf(m.basis.x.y))
		var ref=spec.p[i]
		check(m.origin.distance_to(Vector3(ref[0],ref[1],ref[2]))<.002,"anchor")
		for x in [-7.2,-2.6,0.,2.6,7.2]:
			var pt=m*Vector3(x,0.,0.)
			var delta=world.height_at(pt.x,pt.z)-pt.y
			low=minf(low,delta)
			high=maxf(high,delta)
			var rq=PhysicsRayQueryParameters3D.create(pt+Vector3.UP*4.,pt+Vector3.UP*.7,8)
			var r=world.get_world_3d().direct_space_state.intersect_ray(rq)
			if r and r.collider==s.body:hits+=1
			if world.walk.barrier(pt):pins+=1
		var delta=absf(m.origin.y-world.height_at(m.origin.x,m.origin.z))
		worst=maxf(worst,delta)
	check(hits==spec.p.size()*5,"panels")
	check(pins==spec.p.size()*5,"columns")
	check(low>=-.5,"foot gap")
	check(max_tilt<1e-6,"horizontal")
	var xcalls=0
	for n in world.get_node("crossings").find_children("*","MultiMeshInstance3D",true,false):
		if n.multimesh.mesh==world.get_node("crossings").catalogue.get("solarrow"):xcalls+=1
	check(xcalls==0,"old crossings")
	var mead=world.get_node("meadows")
	for n in mead.find_children("*","MultiMeshInstance3D",true,false):
		if n.multimesh.mesh==mead.assets[2]:old_counts+=n.multimesh.instance_count
	check(old_counts==0,"old meadows")
	var passed:=0
	var walk=world.walk
	var start:Vector3=walk.foot
	var step:=Vector3(-.09239,0.,.03826) if which==0 else Vector3(.00188,0.,-.09998)
	for k in 60:
		if not walk.advance(step):break
		passed+=1
	print("SITE ",which," rows=",spec.p.size()," tilt_y=",max_tilt," ground_lo_hi=",low," ",high," max_centre=",worst," hits=",hits," pins=",pins," walk=",passed,"/60 ",start," to ",walk.foot," colliders=",s.body.get_shape_owners().size()," old=",xcalls,"/",old_counts)
	check(passed==60,"walk aisle")
	for hour in [8.,14.,22.]:
		world.sky.hour=hour
		world.sky.advance(0.)
		s.tick(eye,0.)
		print("LIGHT ",which," ",hour," fill=",s.mats.panel.get_shader_parameter("fill")," pilot=",s.mats.glow.get_shader_parameter("power"))
	world.walk.leave()

func run():
	world=load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.set_process(false)
	world.manual=true
	world.sky.rate=0.
	s=world.get_node("utilities/solar")
	check(s.modified==34599,"grade")
	await examine(0,Vector3(12954.45,76.233,6823.49))
	await examine(1,Vector3(6673.5,22.251,14835.5))
	s.tick(Vector3(2000.,1.,2000.),0.)
	check(not s.active and not s.body,"unload")
	world.queue_free()
	for i in 6:await process_frame
	print("FAILURES ",failures)
	quit(1 if failures else 0)
