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
func trace_path(label,start,dir,dist,turn,runout,stride):
	var path=[start]
	for spec in [[dir,dist],[turn,runout]]:
		var n=ceili(spec[1]/stride)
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
	var p=Vector3(7317.65,68.90,8681.33)
	var axis=Vector3(-.637,0,-.771).normalized()
	await ready_at(p)
	var house=world.get_node("places").direct_a08.active["11065"]
	house.set_open("M1",true)
	await create_timer(1.).timeout
	var sw=axis.cross(Vector3.UP)*-1.
	for j in range(-15,73):
		var foot=p+axis*j*.02
		var ray=PhysicsRayQueryParameters3D.create(foot+Vector3.UP*.3,foot-Vector3.UP*1.,9)
		ray.hit_back_faces=true
		var h=world.get_world_3d().direct_space_state.intersect_ray(ray)
		print("STEP65 ",j," ",foot," ",h.get("position")," ",names(h))
	for dx in [-.18,-.1,0.,.1,.18]:
		for dist in [.86,.96,1.06,1.16,1.26,1.36,1.46,1.56]:
			for stride in [.02,.035,.06]:
				trace_path("sill-"+str(dx)+"/"+str(dist)+"/"+str(stride),p-axis*.33+sw*dx,axis,.33+dist,sw,3.6-dx,stride)
				trace_path("path-"+str(dx)+"/"+str(dist)+"/"+str(stride),p+axis*.14+sw*dx,axis,dist-.14,sw,3.6-dx,stride)
	house.set_open("M1",false)
	await ready_at(Vector3(7313.,65.245,8650.))
	var c=Vector3(7312.535,65.245,8650.32)
	var edges=[Vector3(7307.29,65.245,8651.69),Vector3(7314.81,65.245,8645.40),Vector3(7317.78,65.245,8648.95),Vector3(7310.26,65.245,8655.24)]
	for k in 4:
		var edge=edges[k].lerp(edges[(k+1)%4],.5)
		await capture("wall"+str(k),c+Vector3.UP*1.20,edge+Vector3.UP*.23)
		var bad=0
		for j in range(1,50):
			var f=edges[k].lerp(edges[(k+1)%4],j/50.)
			var at=f+(c-edge).normalized()*.38
			var ray=PhysicsRayQueryParameters3D.create(at+Vector3.UP*.04,at-Vector3.UP*.05,9)
			var h=world.get_world_3d().direct_space_state.intersect_ray(ray)
			if h.is_empty() or absf(h.position.y-65.245)>.015:bad+=1
			print("WALL ",k," ",j," ",at," ",world.height_at(at.x,at.z)," ",h.get("position")," ",names(h))
		print("FLOOR ",k," nofloor ",bad,"/49")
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
	walk.leave()
	world.queue_free()
	for i in 4:await process_frame
	quit()
