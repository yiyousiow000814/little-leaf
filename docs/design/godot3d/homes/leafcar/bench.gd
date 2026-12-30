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
	Engine.max_fps=0
	world.cam.near=.025
	world.sky.hour=15.5
	world.sky.rate=0.
	world.atmosphere(2.)
	stand=world.get_node("LeafCar")
	stand.parked=false
	aim(Vector3(6.,2.6,26.),Vector3(0,.70,10.),48.)
	for i in 12:
		await frame(12)
		world.get_node("places").focus(world.cam.position)
	var walk=load("res://terrain/footpath.gd").new(world)
	walk.foot=stand.global_position
	walk.refresh()
	await physics_frame
	var cars=[]
	for i in range(-5,5):
		var at=stand.to_global(Vector3(0,0,i*4.1))
		var ray=PhysicsRayQueryParameters3D.create(at+Vector3.UP*3.,at-Vector3.UP*7.,1|8)
		ray.hit_back_faces=true
		var hit=world.get_world_3d().direct_space_state.intersect_ray(ray)
		if hit:at.y=hit.position.y
		if i==0:
			stand.load_car()
			cars.append(stand.car)
		else:cars.append(stand.add_car(stand.to_local(at)))
	stand.set_process(false)
	stand.refresh_reflection()
	await frame(110)
	print("LODS ",cars.map(func(m):return m.tier))
	root.get_texture().get_image().save_png(out+"/ten.png")
	for number in [0,10,10,0]:
		for item in cars:
			item.visible=number>0
			item.set_process(number>0)
		stand.probe.visible=number>0
		await frame(48)
		var times:=[]
		var start:=Time.get_ticks_usec()
		var last:=start
		for i in 240:
			await frame(1)
			var now:=Time.get_ticks_usec()
			times.append((now-last)*.001)
			last=now
		times.sort()
		print("SAMPLE ",number," FPS ",240000000./(last-start)," p95 ",times[227]," max ",times[239])
	world.queue_free()
	for i in 8:await process_frame
	quit()
