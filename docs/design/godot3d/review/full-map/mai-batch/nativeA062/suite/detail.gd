extends "v7.gd"
# Walk the existing capsule in the loaded full world, including native colliders.
func route(label,a,z):
	var h=Vector3(z.x-a.x,0,z.z-a.z)
	var n=ceili(h.length()/.035)
	walk.foot=a
	walk.foot.y=walk.ground(a)
	var jump=0.
	var missing=0
	for j in range(1,n+1):
		var step=a+h*(float(j)/n)-walk.foot
		step.y=0.
		var prev=walk.foot.y
		if not walk.advance(step):
			var p=walk.foot+step
			p.y=walk.ground(p)
			walk.barrier(p)
			var hits=world.get_world_3d().direct_space_state.intersect_shape(walk.probe,4)
			print("BLOCK ",label," ",j,"/",n," ",p," dy ",p.y-prev," bodies ",hits.map(names)," gaps ",missing)
			return
		var foot=walk.foot
		var ray=PhysicsRayQueryParameters3D.create(foot+Vector3.UP*.06,foot-Vector3.UP*.07,9)
		if world.get_world_3d().direct_space_state.intersect_ray(ray).is_empty():missing+=1
		jump=maxf(jump,absf(walk.foot.y-prev))
	print("PASS ",label," ",n," max ",jump," gaps ",missing)
func pair(label,a,b):
	route(label+"+",a,b)
	route(label+"-",b,a)
func photo(key,pos,aim):
	world.cam.look_at_from_position(pos,aim)
	world.cam.fov=61.
	world.update_lod(true)
	world.atmosphere(0.)
	await create_timer(.65).timeout
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_jpg(dst+"/"+key+".jpg",.96)
	print("PHOTO ",key," ",pos," ",aim)
func road():
	await ready_at(Vector3(7405.52,71.,8587.52))
	var shops=world.get_node("places").direct_a08
	for i in 280:
		if shops.near.get("11059",false):break
		await process_frame
	if shops.near.get("11059",false):
		var shop=shops.active["11059"]
		var start=shop.to_global(Vector3(-2.12,-1.26,.84))
		var landing=shop.to_global(Vector3(1.06,-.02,.84))
		await ready_at(start)
		pair("11059-stair",start,landing)
		pair("11059-landing",landing,shop.to_global(Vector3(1.06,-.02,.45)))
		await photo("11059-cross",shop.to_global(Vector3(0,3.5,2.5)),shop.to_global(Vector3(0,-1.15,5.65)))
		await photo("11059-street",shop.to_global(Vector3(-3,.29,2.85)),shop.to_global(Vector3(3,-.78,2.85)))
	var threshold=Vector3(7317.65,68.90,8681.33)
	var outward=Vector3(-.637,0,-.771).normalized()
	await ready_at(threshold+outward*1.8-Vector3.UP*.54)
	var a=world.get_node("places").direct_a08
	print("A08 ",a.near," failed ",a.failed)
	var home=a.active["11065"]
	if not home.has_method("set_open"):push_error("11065 near unavailable");return
	await photo("11065-front",threshold+outward*4+Vector3.UP*1.15,threshold+Vector3.UP*.4)
	print("11065 M1 proximity ",home.is_open("M1"))
	home.set_open("M1",true)
	await photo("11065-top",threshold+outward*2.1+Vector3.UP*4,threshold+outward*.6)
	await create_timer(.3).timeout
	for k in [-.30,-.15,0.,.15,.30]:
		var p=threshold+outward.cross(Vector3.UP)*k
		pair("11065-M1-open-"+str(k),p+outward*1.95-Vector3.UP*.54,p-outward*.62)
	home.set_open("M1",false)
	var stair=Vector3(7324.31,65.62,8637.17)
	var end=Vector3(7326.82,62.78,8632.09)
	var path=Vector3(7323.87,62.78,8631.53)
	await ready_at(stair)
	yard=world.mai_batch2.a12_scene
	var gate=yard.gates[59]
	walk.foot=gate.at
	if not yard.is_open(59):input_k()
	await create_timer(1.).timeout
	print("59 open ",yard.is_open(59))
	await photo("59-stair",stair+Vector3.UP*1.51,end)
	await photo("59-wall",path+Vector3.UP*1.51,end+Vector3.UP*.6)
	await photo("59-over",end+Vector3(1,6,1),end)
	for k in [-.3,0.,.3]:
		var side=(end-stair).cross(Vector3.UP).normalized()*k
		pair("59-steps-"+str(k),stair+side,end+side)
		pair("59-path-"+str(k),end+side,path+side)
	var p96=Vector3(7474.28,70.8,8453.27)
	await ready_at(p96)
	await photo("11096",p96+Vector3(-5,4,-8),p96+Vector3.UP*1.5)
func doors():
	await ready_at(Vector3(7311.487,68.,8658.735))
	var ent=world.get_node("entries")
	var a=ent.active.wheat[0].get_node("A18Rooms")
	var total_rooms=0
	for id in a.rooms.inside:
		var room_owner=a.rooms.inside[id]
		total_rooms+=room_owner.plan.rooms.size()
		print("ROOMS ",id," ",room_owner.plan.rooms.keys())
	print("ROOM_TOTAL ",total_rooms," INNER ",a.inner.size())
	var ramp=a.rooms.inside["11051"].find_child("楼梯斜板",true,false)
	if ramp!=null:
		var span=ramp.shape.size
		var bottom=ramp.global_transform*Vector3(-span.x*.49,span.y*.5,0)
		var top=ramp.global_transform*Vector3(span.x*.49,span.y*.5,0)
		await ready_at(bottom)
		pair("11051-stairs",bottom,top)
		await photo("11051-stairs",bottom+Vector3.UP*1.51,top+Vector3.UP*.82)
	var rows=a.portals.duplicate()
	for v in [["M1",.08,-.165],["M2",2.15,-8.635]]:
		var frame=a.sample.global_transform*Transform3D(Basis.IDENTITY,Vector3(v[1],0,v[2]))
		rows.append([[v[0]],frame])
	for row in rows:
		var p=row[1].origin
		var dir=row[1].basis.z.normalized()
		await ready_at(p+dir*.65)
		await create_timer(.82).timeout
		var shell=a.sample if row[0][0].begins_with("M") else a.slope
		for key in row[0]:print("ANGLE ",key," ",shell.is_open(key)," ",rad_to_deg(shell._leaf[key].rotation.y-shell._base[key]))
		pair("outer"+str(row[0][0]),p+dir*.65,p-dir*.65)
		await photo("outer"+str(rows.find(row)),p+dir*1.32+Vector3.UP*1.51,p+Vector3.UP*.97)
	for row in a.inner:
		var p=row[2].origin
		var dir=row[2].basis.z.normalized()
		var label=row[0]+"-"+row[1]
		await ready_at(p+dir*.45)
		await create_timer(.84).timeout
		print("AUTO ",label," ",a.rooms.inside[row[0]].open[row[1]])
		pair(label,p+dir*.45,p-dir*.45)
		world.cam.position=p+Vector3.UP*4.
		await create_timer(.85).timeout
		print("CLOSED ",label," ",not a.rooms.inside[row[0]].open[row[1]]," blocked ",walk.barrier(p))
	# Exercise the shared portal after suspending only automatic proximity inputs.
	ent.set_process(false)
	a.set_outer("11051_库房_右",false)
	a.set_outer("11051_库房_左",true)
	await create_timer(.8).timeout
	a.set_outer("11051_库房_左",false)
	await create_timer(.1).timeout
	a.set_outer("11051_库房_右",true)
	await create_timer(.8).timeout
	print("M3 right only ",a.rooms.inside["11051"].open["M3"])
	a.set_outer("11051_库房_右",false)
	await create_timer(.8).timeout
	print("M3 both closed ",not a.rooms.inside["11051"].open["M3"])
	ent.set_process(true)
func run():
	dst=OS.get_cmdline_user_args()[0]
	world=load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.manual=true
	world.set_process(false)
	world.sky.hour=14.
	world.sky.rate=0.
	walk=world.walk
	await road()
	a08_flags()
	await verify_routes()
	await doors()
	walk.leave()
	await wet_lod()
	world.queue_free()
	for i in 5:await process_frame
	quit()
func wet_lod():
	var a=world.get_node("places").direct_a08
	var views=JSON.parse_string(FileAccess.get_file_as_string(OS.get_cmdline_user_args()[1]))
	await inspect_pixels(views)
	for hour in [14.,20.]:
		world.sky.hour=hour
		var r=views["11058"]
		await photo("lighting"+str(int(hour)),Vector3(r[0],r[1],r[2]),Vector3(r[3],r[4],r[5]))
		var current=world.mai_batch2.a12_scene
		var matches=0
		var data={}
		for mat in current._mats.values():
			var fill=mat.get_shader_parameter("day_sky")
			var sun=mat.get_shader_parameter("sun_k")
			if fill==world.sky.wheat_fill() and sun==world.sky.wheat_sun():matches+=1
			var key=str(fill)+" "+str(sun)
			data[key]=data.get(key,0)+1
		print("LIGHT ",hour," ",matches,"/",current._mats.size()," requested ",world.sky.wheat_fill()," ",world.sky.wheat_sun()," actual ",data)
	world.sky.hour=14.
	world.sky.target_rain=1.
	world.sky.rain=1.
	for key in views:
		var r=views[key]
		await photo("wet-"+key,Vector3(r[0],r[1],r[2]),Vector3(r[3],r[4],r[5]))
		print("RAIN ",key," ",world.sky.rain," ",world.mai_batch2._last_wet," near ",a.near.get(key,false))
	world.sky.target_rain=0.
	world.sky.rain=0.
	var anchor=Vector3(7394,72,8574)
	for distance in [25,365,30]:
		await photo("lod-"+str(distance),anchor+Vector3(0,distance*.45,-distance),anchor)
		await create_timer(1.8).timeout
		print("LOD ",distance," ",a.near," failures ",a.failed)
	for id in views:
		var p=a.POSES[id][0]
		world.cam.position=p+Vector3(0,3,-8)
		world.update_lod(true)
		for i in 240:
			await process_frame
			if a.near.get(id,false):break
		print("RETURN ",id," ",a.near.get(id,false)," ",a.failed.has(id))
func inspect_pixels(views):
	var pixels={"11060":[[.282,.552],[.96,.59]],"11062":[[.613,.708]],"11065":[[.463,.766]],"13607":[[.541,.69]],"11064":[[.421,.715]],"11059":[[.82,.965]]}
	var cam=world.cam
	for id in pixels:
		var r=views[id]
		cam.fov=r[6]
		cam.look_at_from_position(Vector3(r[0],r[1],r[2]),Vector3(r[3],r[4],r[5]))
		world.update_lod(true)
		await create_timer(.64).timeout
		for sample in pixels[id]:
			var pt=Vector2(root.size)*Vector2(sample[0],sample[1])
			var origin=cam.project_ray_origin(pt)
			var tip=origin+cam.project_ray_normal(pt)*22.
			var hits=[]
			for mesh in world.find_children("*","MeshInstance3D",true,false):
				if not mesh.is_visible_in_tree() or not mesh.mesh:continue
				var inv=mesh.global_transform.affine_inverse()
				var u=inv*origin
				var v=inv*tip
				if mesh.get_aabb().intersects_segment(u,v)==null:continue
				for i in mesh.mesh.get_surface_count():
					if not mesh.mesh is ArrayMesh:continue
					if mesh.mesh.surface_get_primitive_type(i)!=Mesh.PRIMITIVE_TRIANGLES:continue
					var a=mesh.mesh.surface_get_arrays(i)
					if a.size()<Mesh.ARRAY_MAX:continue
					var verts:PackedVector3Array=a[0]
					var ids=a[Mesh.ARRAY_INDEX]
					var count=ids.size() if ids!=null else verts.size()
					var closest=INF
					var hit=Vector3.ZERO
					for j in range(0,count-2,3):
						var p=Geometry3D.segment_intersects_triangle(u,v,verts[ids[j] if ids!=null else j],verts[ids[j+1] if ids!=null else j+1],verts[ids[j+2] if ids!=null else j+2])
						if p!=null and p.distance_to(u)<closest:
							closest=p.distance_to(u)
							hit=mesh.global_transform*p
					if closest<INF:hits.append([hit.distance_to(origin),str(mesh.get_path()),i,hit])
			hits.sort_custom(func(a,b):return a[0]<b[0])
			print("PIXEL ",id," ",sample," ",hits.slice(0,3))
func verify_routes():
	var lines=FileAccess.get_file_as_string(dst+"/../gates/trace.log").split("\n")
	var ids=[1,43,56,59,63]
	for line in lines:
		if line.begins_with("FAIL "):
			var k=int(line.split(" ")[1])
			if k not in ids and k not in [0,42]:ids.append(k)
	for id in ids:
		var gate=world.mai_batch2.a12_scene.gates[id]
		var axis=(gate.leaves[0][0].global_position-gate.at).cross(Vector3.UP).normalized()
		await ready_at(gate.at-axis*.59)
		yard=world.mai_batch2.a12_scene
		if id in [20,21]:await create_timer(1.4).timeout
		elif not yard.is_open(id):
			input_k()
			input_k(false,false)
			await create_timer(1.06).timeout
		print("GATE ",id," state ",yard.is_open(id)," ",gate.at," axis ",axis)
		if not yard.is_open(id):continue
		if id==59:
			var v=gate.at-axis.cross(Vector3.UP)*.30
			pair("59-offset",v-axis*.68,v+axis*2.28)
		for signum in [-1,1]:
			var unit=axis*signum
			walk.foot=gate.at
			walk.foot.y=walk.ground(walk.foot)
			var ok=0
			var total=54 if id in [59,63] else 19
			var back=0
			var height=[]
			var start_y=walk.foot.y
			for j in total:
				var step=gate.at+unit*(.04*(j+1))-walk.foot
				step.y=0.
				if not walk.advance(step):break
				ok+=1
				height.append(snappedf(walk.foot.y,.001))
			var peak=walk.foot
			if ok!=total:
				var stop=peak+unit*.04
				stop.y=walk.ground(stop)
				walk.barrier(stop)
				var hits=world.get_world_3d().direct_space_state.intersect_shape(walk.probe,4)
				print("ROUND_STOP ",id," ",signum," ",stop," dy ",stop.y-peak.y," bodies ",hits.map(names))
			for j in ok:
				var step=gate.at+unit*(.04*(ok-j-1))-walk.foot
				step.y=0.
				if not walk.advance(step):break
				back+=1
			print("ROUND ",id," ",signum," ",ok,"/",total," back ",back," at ",peak," base ",start_y," heights ",height)
		if id in [1,43,56,59,63]:
			await photo("gate"+str(id),gate.at-axis*2.6+Vector3.UP*2.52,gate.at)
func a08_flags():
	var w=world.get_node("places").direct_a08
	for id in w.active:
		if w.near.get(id,false):
			var home=w.active[id]
			print("A08_HOUSE ",id," ",home.global_position," ",home.get("_open"))
