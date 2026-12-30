extends SceneTree
var world
var stand
var c
var out=OS.get_environment("CAFE_OUT")
func _initialize():run.call_deferred()
func frame(n:int):
	for i in n:
		world.update_lod()
		await RenderingServer.frame_post_draw
func aim(p:Vector3,q:Vector3,fov:float):
	world.cam.fov=fov
	world.cam.global_position=stand.to_global(p)
	world.cam.look_at(stand.to_global(q))
	world.update_lod(true)
func photo(id:String,a:Vector3,b:Vector3,f:float):
	aim(a,b,f)
	await frame(20)
	print("PHOTO ",id)
	root.get_texture().get_image().save_png(out+"/"+id+".png")
func run():
	seed(765)
	world=load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.set_process(false)
	world.manual=true
	world.cam.near=.025
	world.sky.hour=15.5
	world.sky.rate=0.
	world.atmosphere(2.)
	stand=world.get_node("LeafCar")
	aim(Vector3(8,2,-6),Vector3(0,.72,0),45.)
	for i in 12:
		await frame(12)
		world.get_node("places").focus(world.cam.position)
	var walk=load("res://terrain/footpath.gd").new(world)
	walk.foot=stand.global_position
	walk.refresh()
	await physics_frame
	for p in [Vector3(0,0,0),Vector3(.67,0,-1.08),Vector3(-.67,0,-1.08),Vector3(.67,0,1.05),Vector3(-.67,0,1.05)]:
		var at=stand.to_global(p)
		var ray=PhysicsRayQueryParameters3D.create(at+Vector3.UP*.15,at-Vector3.UP*7.,1|8)
		ray.hit_back_faces=true
		var hit=world.get_world_3d().direct_space_state.intersect_ray(ray)
		print("ROAD ",at," dem=",world.height_at(at.x,at.z)," hit=",hit)
	c=stand.car
	stand.refresh_reflection()
	await frame(18)
	await photo("across",Vector3(11.2,1.62,-5.),Vector3(0,1.04,0),28.)
	await photo("nose",Vector3(3.55,1.47,-4.45),Vector3(0,.78,-.23),27.)
	await photo("back",Vector3(3.5,1.45,4.8),Vector3(0,.74,.26),30.)
	await photo("tire",Vector3(2.1,.53,-1.75),Vector3(.73,.358,-1.04),34.)
	var occupant=load("res://terrain/leafcar/occupant.gd").new()
	c.add_child(occupant)
	c.goal=Vector4(1,0,0,0)
	occupant.look_out()
	await frame(85)
	c.openings=c.goal
	c.pose()
	await photo("seat",Vector3(2.49,1.26,.32),Vector3(.42,.90,-.24),40.)
	await photo("side",Vector3(1.83,1.19,.17),Vector3(.36,1.06,-.045),38.)
	c.goal=Vector4.ZERO
	c.openings=c.goal
	c.pose()
	occupant.first_person(true)
	await photo("dash",Vector3(.34,1.231,.079),Vector3(.34,1.075,-1.1),71.)
	occupant.queue_free()
	c.openings=Vector4(0,0,1,1)
	c.goal=c.openings
	c.pose()
	await photo("load",Vector3(1.22,1.49,3.85),Vector3(0,.9,1.18),42.)
	await photo("hood",Vector3(.53,1.88,-2.44),Vector3(0,.84,-1.46),52.)
	c.goal=Vector4.ZERO
	c.openings=c.goal
	c.pose()
	world.sky.hour=18.70
	world.atmosphere(3.)
	c.lamps_auto=false
	c.lamps=Vector4(1,.7,0,.6)
	c.update_lights()
	stand.refresh_reflection()
	await frame(25)
	await photo("lights",Vector3(4.,1.22,-5.85),Vector3(0,.93,0),34.)
	for z in [18.5,49.,39.,13.]:
		aim(Vector3(z,2.,-4.),Vector3(0,.7,0),32.)
		await frame(23)
		print("CHECK LOD ",z," -> ",c.tier)
	stand.probe.queue_free()
	await frame(6)
	world.queue_free()
	c.catalogue.clear()
	for i in 10:await process_frame
	quit()
