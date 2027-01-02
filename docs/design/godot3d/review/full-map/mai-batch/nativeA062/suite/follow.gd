extends "v7.gd"
# Author XZ samples, ground and player movement from the complete game.
var retry=false
var failed={}
func spot(p):
	return Vector3(p[0],world.height_at(p[0],p[1]),p[1])

func route(key,points,side):
	if retry and not failed.has(key+str(side)):return
	var start=spot(points[0])
	world.cam.position=start+Vector3.UP*walk.EYE
	world.update_lod()
	var places=world.get_node("places")
	var stable=0
	for frame in 600:
		await process_frame
		world.update_lod()
		var done=true
		for k in places.wanted:
			if not places.active.has(k):done=false;break
		stable=stable+1 if done else 0
		if stable>=5:break
	if stable<5:push_error("stream did not settle");quit(2);return
	if not walk.enabled:walk.enter(world.cam.position)
	start.y=world.height_at(start.x,start.z)
	walk.foot=start
	walk.spawn_origin=start
	walk.spawn_retry=2.
	walk.refresh()
	await physics_frame
	walk.motion=Vector3.ZERO
	walk.move(.016,Vector3.ZERO)
	var spawn_ray=PhysicsRayQueryParameters3D.create(walk.foot+Vector3.UP*.08,walk.foot-Vector3.UP*.08,9)
	print("NATIVE_SPAWN ",key," ",side," ",start," -> ",walk.foot," hit ",names(world.get_world_3d().direct_space_state.intersect_ray(spawn_ray)))
	if retry:
		var cast=PhysicsRayQueryParameters3D.create(start+Vector3.UP*3.,start-Vector3.UP*.4,9)
		var omitted:Array[RID]=[]
		for k in 12:
			cast.exclude=omitted
			var hit=world.get_world_3d().direct_space_state.intersect_ray(cast)
			if hit.is_empty():break
			if str(hit.collider.get_path()).contains("/Pavement/"):
				print("DECK ",key," ",side," change ",hit.position.y-walk.foot.y)
				walk.foot=hit.position
				break
			omitted.append(hit.rid)
	print("SPAWN ",key," ",side," ",start," ground ",walk.foot.y," blocked ",walk.barrier(walk.foot))
	var high=0.
	var distance=0.
	var steps=0
	var changed=walk.foot
	var off_deck=0
	for i in range(1,points.size()):
		var a=spot(points[i-1])
		var b=spot(points[i])
		var n=ceili((b-a).slide(Vector3.UP).length()/.04)
		if changed.distance_to(walk.foot)>3.:
			changed=walk.foot
			world.cam.position=walk.foot+Vector3.UP*walk.EYE
			world.update_lod()
			await process_frame
			walk.refresh()
			await physics_frame
		for j in range(1,n+1):
			var before=walk.foot
			var delta=(a.lerp(b,float(j)/n)-before).slide(Vector3.UP)
			if not walk.advance(delta):
				var dest=before+delta
				var y=walk.ground(dest)
				var why="height"
				if abs(y-before.y)<=walk.STEP+.002:
					dest.y=y
					walk.barrier(dest)
					why=str(world.get_world_3d().direct_space_state.intersect_shape(walk.probe,3).map(func(h):return str(h.collider.get_path())))
				print("BLOCK ",key," ",side," ",steps," ",distance," ",high," target ",dest," dy ",y-before.y," ",why)
				if retry:
					var aim=before+Vector3.UP*.42
					world.cam.look_at_from_position(aim+Vector3.UP*3.3-delta.normalized()*3.,aim)
					world.atmosphere(0.)
					await create_timer(.45).timeout
					await RenderingServer.frame_post_draw
					root.get_texture().get_image().save_jpg(dst+"/"+key+str(side)+".jpg",.94)
				return
			distance+=delta.length()
			high=maxf(high,absf(walk.foot.y-before.y))
			steps+=1
			if steps%4==0:
				var normal=delta.normalized().cross(Vector3.UP)
				for dx in [-.185,0.,.185]:
					var pt=walk.foot+normal*dx
					var ray=PhysicsRayQueryParameters3D.create(pt+Vector3.UP*.18,pt-Vector3.UP*.18,9)
					var h=world.get_world_3d().direct_space_state.intersect_ray(ray)
					if h.is_empty() or not str(h.collider.get_path()).contains("/Pavement/"):
						off_deck+=1
						var ray2=PhysicsRayQueryParameters3D.create(pt+Vector3.UP*.30,pt-Vector3.UP*.32,9)
						var layers=[]
						var ids:Array[RID]=[]
						for surface_index in 8:
							ray2.exclude=ids
							var hh=world.get_world_3d().direct_space_state.intersect_ray(ray2)
							if hh.is_empty():break
							ids.append(hh.rid)
							layers.append([names(hh),hh.position.y-pt.y])
						print("SURFACE ",steps," ",side," ",dx," ",pt," ",layers)
	print("CLEAR ",key," ",side," ",steps," ",distance," ",high," offDeck ",off_deck)

func run():
	dst=OS.get_cmdline_user_args()[0]
	world=load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.manual=true
	world.set_process(false)
	world.sky.hour=14.
	world.sky.rate=0.
	walk=world.walk
	var paths=JSON.parse_string(FileAccess.get_file_as_string(get_script().resource_path.get_base_dir()+"/detours.json"))
	for key in paths:
		if not key.begins_with("沿街_6(-0.65"):continue
		await route(key,paths[key],1)
		paths[key].reverse()
		await route(key,paths[key],-1)
	yard=world.mai_batch2.a12_scene
	var gate=yard.gates[1]
	var axis=(gate.leaves[0][0].global_position-gate.at).cross(Vector3.UP).normalized()
	await ready_at(gate.at-axis*.68)
	if not yard.is_open(1):
		input_k()
		input_k(false,false)
		await create_timer(1.1).timeout
	print("OPEN ",yard.is_open(1))
	for j in range(11,23):
		var pt=gate.at-axis*.04*j
		var ray=PhysicsRayQueryParameters3D.create(pt+Vector3.UP*1.,pt-Vector3.UP*1.,9)
		var ids:Array[RID]=[]
		var layers=[]
		for k in 8:
			ray.exclude=ids
			var hit=world.get_world_3d().direct_space_state.intersect_ray(ray)
			if hit.is_empty():break
			ids.append(hit.rid)
			layers.append([names(hit),hit.position.y])
		for y in [gate.at.y,65.07]:
			var p=Vector3(pt.x,y,pt.z)
			p.y=walk.ground(p)
			var bad=walk.barrier(p)
			var contacts=world.get_world_3d().direct_space_state.intersect_shape(walk.probe,6)
			print("LAYER ",j," ",y," ",p," ",bad," ",contacts.map(names)," ",layers)
	for span in [.64,.68,.72,.76,.80]:
		for side in [1,-1]:across(1,gate.at,axis,side,span,true)
	walk.leave()
	for id in [20,21]:
		var at=yard.gates[id].at
		for dist in [10.,48.,365.,10.]:
			world.cam.look_at_from_position(at+Vector3(0,dist*.5,dist),at)
			world.update_lod(true)
			for j in 100:
				await process_frame
				world.update_lod()
				if world.cover.tufts.settled() and j>35:break
			var tuft=world.cover.tufts
			var instances=0
			var near=0
			for cell in tuft.cells.values():
				var holder=cell[1]
				if is_instance_valid(holder):
					for child in holder.get_children():
						if child is MultiMeshInstance3D:
							instances+=child.multimesh.instance_count
							if cell[0]==0:near+=child.multimesh.instance_count
			print("GRASS ",id," ",dist," ",tuft.settled()," ",tuft.cells.size()," ",instances," tier0 ",near)
		for hr in [14.,20.]:
			world.sky.hour=hr
			for rain in [1.,0.]:
				world.sky.rain=rain
				world.sky.target_rain=rain
				world.atmosphere(0.)
				await create_timer(.65).timeout
				var join=world.mai_batch2._lit_join
				var count=0
				if join:
					for mat in join._lit:
						if mat.get_shader_parameter("day_sky")==world.sky.wheat_fill() and mat.get_shader_parameter("sun_k")==world.sky.wheat_sun():count+=1
				print("JOIN ",id," ",hr," ",world.mai_batch2._last_wet," ",count,"/",join._lit.size() if join else 0)
				await RenderingServer.frame_post_draw
				root.get_texture().get_image().save_jpg(dst+"/yard"+str(id)+"-"+str(int(hr))+"-"+str(int(rain))+".jpg",.95)
	world.queue_free()
	for i in 4:await process_frame
	quit()
