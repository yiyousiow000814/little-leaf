extends SceneTree
## Query the moving bodies in isolation. Full walk with deck and town lives separately.
const Cabin=preload("res://terrain/boats/cabin.gd")
const DIR="res://terrain/boats/"
var failures:=0
var boat:Node3D
var rig
var queries:=0

func _initialize():call_deferred("run")

func expect(result:bool,label:String):
	if not result:
		print("FAIL ",label)
		failures+=1

func cast(local:Vector3,axis:Vector3):
	queries+=1
	var q:=PhysicsRayQueryParameters3D.create(boat.to_global(local-axis),boat.to_global(local+axis),8)
	return boat.get_world_3d().direct_space_state.intersect_ray(q)

func load_hull(kind:int,lod:int):
	boat=Node3D.new()
	boat.position=Vector3(11130.6,0.,10331.) if kind==20 else Vector3(24816.,0.,10403.)
	if kind==5:boat.rotation.y=PI/2.
	for level in [lod,mini(lod+1,2)]:
		boat.add_child(load(DIR+"m%02d_%d.scn"%[kind,level]).instantiate())
	root.add_child(boat)
	if lod!=0:
		Cabin.moor(boat)
		for leaf in boat.find_children("门_跳板*","MeshInstance3D",true,false):
			expect(leaf.rotation.z>1.47,"far ramp")
		return
	rig=Cabin.new()
	rig.fit(boat,{},kind)
	expect(not rig.cabin and rig.proxy.visible,"initial proxy")
	rig.approach(boat.to_global(Vector3.ZERO))
	expect(rig.cabin and not rig.proxy.visible,"detail in")

func same_motion(indices:Array):
	for i in indices:
		var d=rig.doors[i]
		var p:MeshInstance3D=d.panels[0]
		expect(d.panels.size()==2 and p.transform.is_equal_approx(d.panels[1].transform),"mirror "+p.name)
		var body:AnimatableBody3D=p.get_child(0)
		var centre:=p.get_aabb().get_center()
		var axis:=Vector3.RIGHT if p.get_aabb().size.x<p.get_aabb().size.z else Vector3.BACK
		var hit=cast(p.transform*centre,p.basis*axis*.34)
		expect(not hit.is_empty() and hit.collider==body,"physical panel "+p.name)

func door(index:int,indices:Array,centre:Vector3,axis:Vector3):
	var eye:=boat.to_global(centre+axis*1.33+Vector3.UP*.43)
	var aim:=eye.direction_to(boat.to_global(centre))
	centre+=Vector3(.06,0.,.06) if rig.model==5 else Vector3.ZERO
	var test_axis:=axis*.4
	expect(not cast(centre,test_axis).is_empty(),"closed")
	expect(rig.toggle(eye,aim),"F open")
	if rig.model==20:
		var outside:=boat.to_global(centre-axis*.52)
		for n in 36:rig.step(1./60.,outside)
		expect(rig.doors[index].phase==0.,"pause swing")
	for step in 2:
		for n in 27:rig.step(1./60.,eye)
		await physics_frame;await physics_frame
		same_motion(indices)
	for j in indices:
		var d=rig.doors[j]
		var p:MeshInstance3D=d.panels[0]
		expect(d.phase==1. and d.open and p.position.is_equal_approx(d.origin+d.travel) and is_equal_approx(p.rotation.y,d.angle),"fully open")
	expect(cast(centre,test_axis).is_empty(),"open passage "+str(index))
	expect(rig.toggle(eye,aim),"F close")
	rig.step(1./60.,boat.to_global(centre+Vector3.UP*.5))
	for j in indices:expect(rig.doors[j].open,"obstructed close")
	expect(rig.toggle(eye,aim),"F close again")
	for n in 54:rig.step(1./60.,eye)
	await physics_frame;await physics_frame
	for j in indices:expect(rig.doors[j].phase==0.,"closed again")
	expect(not cast(centre,test_axis).is_empty(),"closed again physics")
	print("Door ",rig.model," ",indices," closed / motion / clear / safe / shut")

func ramp():
	var outside:=boat.to_global(Vector3(-20.9,4.3,0.))
	var aim:=outside.direction_to(boat.to_global(Vector3(-20.12,3.25,0.)))
	var d=rig.doors[2]
	var panel:MeshInstance3D=d.panels[0]
	var low:=99.
	var high:=0.
	for tick in 65:
		var t:=tick*TAU/64.
		boat.rotation=Vector3(.004*cos(t),0.,.001*sin(t-.77))
		boat.position.y=.009*sin(t)
		rig.step(1./60.,outside)
		await physics_frame;await physics_frame
		var toe:=panel.to_global(Vector3(-.068,3.38,0.))
		low=minf(low,toe.y)
		high=maxf(high,toe.y)
		var hit=cast(Vector3(-20.11,2.835,0.),Vector3.DOWN*.35)
		expect(not hit.is_empty() and absf(hit.position.y-toe.y)<.008,"toe on quay")
		for z in [-2.65,0.,2.65]:
			var deck=cast(Vector3(-16.76,2.62,z),Vector3.DOWN*.25)
			expect(not deck.is_empty(),"ramp sill")
	print("Ramp lip Y ",low," .. ",high," angle ",rad_to_deg(panel.rotation.z))
	boat.rotation=Vector3.ZERO
	boat.position.y=0.
	expect(not rig.toggle(boat.to_global(Vector3(-19.,4.3,0.)),Vector3.DOWN),"on ramp")
	expect(rig.toggle(outside,aim),"F raise")
	for n in 4:
		for j in 61:rig.step(1./60.,outside)
		await physics_frame;await physics_frame
		same_motion([2])
	expect(d.phase==0. and not cast(Vector3(-16.78,3.5,0.),Vector3.RIGHT*.45).is_empty(),"closed ramp")
	expect(rig.toggle(outside,outside.direction_to(boat.to_global(d.centre))),"F lower")
	for j in 30:rig.step(1./60.,boat.to_global(Vector3(-18.,4.3,0.)))
	expect(d.phase==0.,"pause on obstruction")
	for j in 244:rig.step(1./60.,outside)
	await physics_frame;await physics_frame
	expect(d.phase==1. and cast(Vector3(-16.78,3.5,0.),Vector3.RIGHT*.45).is_empty(),"open ramp")

func table():
	var p:MeshInstance3D=rig.table
	var eye:=boat.to_global(p.position+Vector3.UP*1.5)
	expect(rig.toggle(eye,Vector3.DOWN),"F turn")
	for i in 2:
		for j in 180:rig.step(1./60.,eye)
		await physics_frame;await physics_frame
		var hit=cast(p.position+Vector3.RIGHT*2.55,Vector3.DOWN*.13)
		expect(not hit.is_empty() and hit.collider.get_parent()==p,"disk edge")
		expect(cast(p.position+Vector3.RIGHT*2.62,Vector3.UP*.13).is_empty(),"disk outside")
		expect(absf(p.basis.x.dot(Vector3.RIGHT)+i)<.002,"turn stage")
	print("Turntable ",rad_to_deg(p.rotation.y)," deg, physical radius bracket [2.55,2.62]")

func run():
	load_hull(5,0)
	await physics_frame;await physics_frame
	await door(0,[0,1],Vector3(-5.33,2.5,-2.23),Vector3.FORWARD)
	await door(2,[2,3],Vector3(-5.33,2.5,2.23),Vector3.BACK)
	await door(4,[4,5],Vector3(-6.72,2.48,0.),Vector3.LEFT)
	rig.approach(boat.to_global(Vector3(21.,0.,0.)))
	expect(not rig.cabin and rig.proxy.visible,"bus detail out")
	boat.queue_free()
	await physics_frame;await physics_frame
	load_hull(20,0)
	await physics_frame;await physics_frame
	await door(0,[0],Vector3(-9.63,6.57,-3.4),Vector3.BACK)
	await door(1,[1],Vector3(-9.63,6.57,3.4),Vector3.FORWARD)
	await ramp()
	await table()
	rig.approach(boat.to_global(Vector3(-21.,4.,0.)))
	expect(not rig.cabin and not rig.table and rig.proxy.visible,"ferry detail out")
	await physics_frame;await physics_frame
	rig.approach(boat.to_global(Vector3(-16.,4.,0.)))
	expect(rig.table and rig.cabin and not rig.proxy.visible,"ferry detail restored")
	boat.queue_free()
	for lod in [1,2]:
		load_hull(20,lod)
		boat.queue_free()
	await physics_frame;await physics_frame
	print("Physics queries ",queries," failures ",failures)
	quit(int(failures>0))
