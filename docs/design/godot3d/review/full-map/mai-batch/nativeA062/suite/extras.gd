extends "v7.gd"
func capture(key,eye,target):
	world.cam.fov=60.
	world.cam.look_at_from_position(eye,target)
	world.atmosphere(0.)
	await create_timer(.36).timeout
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_jpg(dst+"/"+key+".jpg",.95)

func cars():
	await ready_at(Vector3(7332.,66.,8548.))
	var v=world.get_node("places").villages
	var src="wheat/village.bin"
	var rows=v.props[src].cars
	var first=4100+v.props.keys().find(src)*100
	var rem=[10,16,18,21,22,24,25,26,29,30,32,33,34,35,36,37,38,39,40,41,42]
	var delta={12:Vector3(0,.125,0),14:Vector3(-.02,.004,-.02),15:Vector3(-.03,0,0),17:Vector3(0,-.021,0),19:Vector3(-.07,.114,-.19),20:Vector3(0,.56,0),23:Vector3(-.02,-1.417,0)}
	for i in rows.size():
		var row=rows[i]
		var p=Vector3(row[1],row[2]-.003,row[3])+delta.get(i,Vector3.ZERO)
		if not await ready_at(p):continue
		if not v.live.has(src) or not v.mai_parking_live_mode:
			print("UNLOADED ",i," ",p)
			continue
		var want=not i in rem and i!=28
		var cars_here=[]
		var visual=0
		var rigid=0
		for car in v.live[src].get_children():
			if car.get("registration")!=first+i:continue
			cars_here.append(car.global_position.distance_to(p))
			for mesh in car.find_children("*","MeshInstance3D",true,false):
				if mesh.is_visible_in_tree():visual+=1
			for shape in car.find_children("*","CollisionShape3D",true,false):
				if not shape.disabled and shape.get_parent().collision_layer&16:rigid+=1
		var ray=PhysicsRayQueryParameters3D.create(p+Vector3.UP*2.1,p-Vector3.UP*.21,16)
		var hit=world.get_world_3d().direct_space_state.intersect_ray(ray)
		print("PARK ",i," ",p," want ",want," poseErrors ",cars_here," visual ",visual," bodies ",rigid," ray ",hit.collider.get_path() if hit else "-")
		if not want or i in [11,43] or i in delta:
			await capture("park"+str(i),p+Vector3(2.2,8.3,3.1),p)
func trace_path(label,start,dir,dist,turn,runout):
	var path=[start]
	for spec in [[dir,dist],[turn,runout]]:
		var n=ceili(spec[1]/.03)
		var last=path.back()
		for k in range(1,n+1):path.append(last+spec[0]*spec[1]*k/n)
	walk.foot=start
	walk.foot.y=walk.ground(start)
	var hi=0.
	var gaps=0
	for side in [1,-1]:
		for k in range(1,path.size()):
			var step=(path[k]-walk.foot).slide(Vector3.UP)
			var prev=walk.foot.y
			if not walk.advance(step):
				var next=walk.foot+step
				next.y=walk.ground(next)
				walk.barrier(next)
				var hits=world.get_world_3d().direct_space_state.intersect_shape(walk.probe,3)
				print("EDGE_STOP ",label," ",side," ",k,"/",path.size()-1," ",next," dy ",next.y-prev," bodies ",hits.map(func(h):return str(h.collider.get_path())))
				return
			var f=walk.foot
			var ray=PhysicsRayQueryParameters3D.create(f+Vector3.UP*.065,f-Vector3.UP*.08,9)
			if world.get_world_3d().direct_space_state.intersect_ray(ray).is_empty():gaps+=1
			hi=maxf(hi,absf(f.y-prev))
		print("EDGE_OK ",label," ",side," ",walk.foot," peak ",hi," cumulative_no_ray ",gaps)
		path.reverse()
func turns():
	var p=Vector3(7317.65,68.9,8681.33)
	var axis=Vector3(-.637,0,-.771).normalized()
	await ready_at(p)
	var house=world.get_node("places").direct_a08.active["11065"]
	house.set_open("M1",true)
	await create_timer(1.).timeout
	var sw=axis.cross(Vector3.UP)*-1.
	await capture("path65",p+Vector3(-1.8,7.,1.1),p+sw*1.6)
	for d in [.83,.90,.97,1.04,1.11,1.18,1.25]:
		trace_path("65-"+str(d),p-axis*.32,axis,d+.32,sw,3.6)
	house.set_open("M1",false)
	await ready_at(Vector3(7316.6,68.,8657.16))
	var room=world.get_node("entries").active.wheat[0].get_node("A18Rooms")
	for portal in room.portals:
		if portal[0][0]!="11051_前门":continue
		p=portal[1].origin
		axis=portal[1].basis.z.normalized()
		await ready_at(p+axis*.36)
		await create_timer(.95).timeout
		print("TURN51 ",p," ",axis," open ",room.slope.is_open("11051_前门"))
		for d in [.32,.42,.52]:
			for side in [-1.,1.]:trace_path("51-"+str(d)+"-"+str(side),p-axis*.46,axis,d+.46,axis.cross(Vector3.UP)*side,1.1)
	await ready_at(Vector3(7062.07,57.88,8504.76))
	yard=world.mai_batch2.a12_scene
	if not yard.is_open(63):input_k();input_k(false,false)
	await create_timer(1.1).timeout
	p=Vector3(7062.34,57.86,8504.517)
	axis=Vector3(.777,0,-.629).normalized()
	await capture("ramp63",p+Vector3(3.5,5.,-5.),p+axis*1.7)
	for off in [-.30,0.,.30]:
		trace_path("63-"+str(off),p+axis.cross(Vector3.UP)*off-axis*.88,axis,5.,Vector3.ZERO,0.)
func run():
	dst=OS.get_cmdline_user_args()[0]
	world=load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.manual=true
	world.set_process(false)
	world.sky.hour=14.
	world.sky.rate=0.
	walk=world.walk
	await turns()
	await cars()
	walk.leave()
	world.queue_free()
	for i in 4:await process_frame
	quit()
