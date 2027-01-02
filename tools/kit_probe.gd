extends SceneTree
var failures=0
var checks=0

func check(ok:bool,tag):
	checks+=1
	if not ok:
		push_error(tag)
		failures+=1

func _initialize():
	run.call_deferred()

func run():
	var lab=load("res://kit/studio.tscn").instantiate()
	root.add_child(lab)
	await physics_frame
	var c=lab.climate
	c.hour=12.
	c.advance(0.)
	var house=lab.houses[&"Kiln"]
	var other=lab.houses[&"Reed"]
	var pos=other.global_transform
	check(house.mats.glass.get_shader_parameter("glow")==0.,"day pane")
	for l in c.lights:check(not l[0].visible,"day lamp")
	c.hour=22.
	c.advance(0.)
	for l in c.lights:check(l[0].visible and l[0].light_energy>0.,"night lamp")
	check(house.mats.glass.get_shader_parameter("glow")>.7,"night pane")
	c.target_rain=1.
	for i in range(60):c.advance(.1)
	check(c.rain==1. and c.drops._field.visible,"downpour")
	var flow=lab.runoff
	flow.clear()
	flow.refresh()
	var source=flow.catchment.duplicate()
	var peak=0.
	for step in 80:flow.step(1.)
	var before=flow.remaining
	for i in flow.incoming.size():
		peak=maxf(peak,flow.cells[i*4+1])
	check(peak>.002 and peak<.05,"bounded pools")
	check(absf(flow.supplied-before-flow.discharged-flow.absorbed)<.001,"conserved water")
	for step in 10:flow.step(0.)
	check(flow.remaining>0. and flow.remaining<before,"slow retreat")
	for step in 300:flow.step(0.)
	check(flow.remaining<.0001,"infiltration")
	print("Peak depth ",peak," m, residual ",flow.remaining)
	var saved={}
	for node in house.find_children("*","Node3D",true,false):
		saved[node]=house.global_transform.affine_inverse()*node.global_transform
	var from=house.global_transform
	house.transform=Transform3D(Basis(Vector3.UP,1.38),Vector3(-11.,4.6,-6.3))
	await physics_frame
	c.advance(0.)
	for node in saved:check((house.global_transform*saved[node]).is_equal_approx(node.global_transform),"assembly "+str(node.name))
	flow.refresh()
	var free=0
	var covered=0
	for i in source.size():
		if source[i]==0. and flow.catchment[i]==1.:free+=1
		if source[i]==0. and flow.catchment[i]==0.:covered+=1
	check(free>50 and covered>50,"roof supply follows only moved assembly")
	check(other.global_transform==pos,"other address")
	check(lab.houses[&"Kiln"]==house,"address")
	var map=c.drops._roof_map
	var ok=false
	for i in map.get_height():
		var rect=map.get_pixel(0,i)
		if abs(rect.r+11.)<.001 and abs(rect.g+6.3)<.001:ok=true
	check(ok,"rain shelter")
	for pose in [from,house.transform]:
		var query=PhysicsRayQueryParameters3D.create(pose*Vector3(1.1,1.3,3.5),pose*Vector3(1.1,1.3,1.6))
		var hit=house.get_world_3d().direct_space_state.intersect_ray(query)
		check(hit.is_empty()==(pose==from),"wall physics")
	for angle in [0.,92.]:
		house.hinge.rotation.y=deg_to_rad(angle)
		await physics_frame
		var query=PhysicsRayQueryParameters3D.create(house.to_global(Vector3(.21,1.3,3.1)),house.to_global(Vector3(.21,1.3,1.4)))
		check(house.get_world_3d().direct_space_state.intersect_ray(query).is_empty()==(angle>0.),"leaf physics")
	c.target_rain=0.
	for i in range(60):c.advance(.1)
	for stream in c.drops._streams.values():check(stream.visible,"drips outlast rain")
	c.advance(10.)
	for stream in c.drops._streams.values():check(not stream.visible,"drips fade")
	check(c.rain==0. and not c.drops._field.visible,"rain off")
	for i in range(96):
		c.hour=i*.25
		c.advance(0.)
		check(c.sun.basis.is_finite() and c.moon.basis.is_finite() and c.day>=0. and c.day<=1.,"cycle")
	print("KIT ",checks," checks, ",saved.size()," children, ",failures," failures")
	quit(1 if failures else 0)
