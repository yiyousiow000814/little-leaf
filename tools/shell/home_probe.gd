extends SceneTree
var island
var errors=0
var origin
var right
var front
func _initialize():
	island=load("res://shell/island.tscn").instantiate()
	start.call_deferred()

func pos(x,v):
	return origin+right*x-front*v

func start():
	root.add_child(island)
	island.set_process(false)
	await physics_frame
	await physics_frame
	var q=PhysicsShapeQueryParameters3D.new()
	q.shape=CapsuleShape3D.new()
	q.shape.radius=.5 if "--wide" in OS.get_cmdline_user_args() else island.body.get_child(0).shape.radius
	q.shape.height=island.body.get_child(0).shape.height
	q.exclude=[island.body.get_rid()]
	for key in ["home12102","home12157","home12109"]:
		var plan=JSON.parse_string(FileAccess.get_file_as_string(ProjectSettings.globalize_path("res://../tools/shell/plans/"+key+".json")))
		var m=plan["地图位置"]
		origin=Vector3(m["门面正中"][0],m["一楼地面海拔"],m["门面正中"][1])
		right=Vector3(m["往右一米"][0],0,m["往右一米"][1]).normalized()
		front=right.cross(Vector3.UP)
		var grid={}
		var sites={}
		var scale=20
		for i in range(-int(scale*plan.W*.5),int(scale*plan.W*.5)):
			for j in range(-37,int(scale*plan.D)):
				var x=float(i)/scale
				var v=float(j)/scale
				q.transform=Transform3D(Basis.IDENTITY,pos(x,v)+Vector3.UP*(q.shape.height*.5+.044))
				if island.get_world_3d().direct_space_state.intersect_shape(q,1).is_empty():grid[Vector2i(i,j)]=1
		if key=="home12109" and q.shape.radius<.45:
			for v in range(116,146):
				if not grid.has(Vector2i(43,v)):
					print("BLOCKED BED SIDE ",v)
					errors+=1
		var entry=(plan["门窗"][0]["从"]+plan["门窗"][0]["到"])*.5
		var queue=[Vector2i(round(entry*scale),-22)]
		while queue.size():
			var p=queue.pop_back()
			if sites.has(p) or not grid.has(p):continue
			sites[p]=1
			for a in [Vector2i.RIGHT,Vector2i.LEFT,Vector2i.UP,Vector2i.DOWN]:
				var n=p+a
				if grid.has(n) and not sites.has(n):queue.append(n)
		print(key," reached ",sites.size()," radius ",q.shape.radius)
		if key=="home12109" and q.shape.radius<.45:
			for v in range(116,146):
				if not sites.has(Vector2i(43,v)):errors+=1
			island.body.position=pos(2.15,5.43)+Vector3.UP*.06
			for i in range(69):
				island.body.velocity=-front*1.6+Vector3.DOWN*2.
				island.body.move_and_slide()
				await physics_frame
			print("bedside walk ",(pos(2.15,5.43)-island.body.position).dot(front))
			if (pos(2.15,5.43)-island.body.position).dot(front)<1.6:errors+=1
		for item in plan["家具"]:
			var rect=Rect2(item.u,item.v,item.w,item.d)
			if key=="home12102" and item["编号"]==13:rect=Rect2(1.755,1.835,.8,1.35)
			if key=="home12109":
				if item["编号"]==4:rect=Rect2(-2.043,7.25,2.917,.60)
				if item["编号"]==5:rect=Rect2(.929,6.631,.498,1.033)
				if item["编号"]==16:rect=Rect2(.964,5.734,.432,.432)
			var best=INF
			var point
			for p in sites:
				var v=Vector2(p)/scale
				if key=="home12109" and item["编号"] in [5,16] and v.x>1.5:continue
				if item.v>0 and v.y<.62:continue
				if key=="home12109" and item["编号"] in [12,13,14] and v.y>3.32:continue
				var distance=v.distance_to(v.clamp(rect.position,rect.end))
				if distance<best:
					best=distance
					point=v
			if best>.81:errors+=1
			print(item["东西"]," ",point," ",best)
		for start in ([[entry,-1.31],[1.05,2.13]] if key=="home12109" else [[entry,-1.31]]):
			island.body.position=pos(start[0],start[1])+Vector3.UP*.084
			for n in range(93):
				island.body.velocity=-front*1.74+Vector3.DOWN*2.
				island.body.move_and_slide()
				await physics_frame
			var delta=island.body.position-pos(start[0],start[1])
			print(key," door ",start," moved ",-front.dot(delta)," rise ",delta.y)
			if -front.dot(delta)<2.04 or abs(delta.y)>.18:errors+=1
	if island.room_doors.size()!=200 or island.door_sets.size()!=134:errors+=1
	for door in island.room_doors:
		check_joinery(door)
		if door.paired:continue
		var across=Vector3(-sin(door.yaw),0,cos(door.yaw))
		var centre=door.center-Vector3.UP*1.062
		island.body.position=centre+across*.94+Vector3.UP*.05
		island.cam.position=island.body.position+Vector3.UP*1.6
		island.cam.look_at(door.center)
		if not island.use_room_door() or door.goal!=0.:errors+=1
		for i in range(50):island.step_room_doors(1./60)
		await physics_frame
		q.transform=Transform3D(Basis.IDENTITY,centre+Vector3.UP)
		var closed=not island.get_world_3d().direct_space_state.intersect_shape(q,1).is_empty()
		if not closed or door.amount!=0.:errors+=1
		if not island.use_room_door():errors+=1
		for i in range(50):island.step_room_doors(1./60)
		await physics_frame
		var clear=island.get_world_3d().direct_space_state.intersect_shape(q,1).is_empty()
		if not clear or door.amount!=1.:errors+=1
		print(door.item.name," closed ",closed," clear ",clear," fraction ",door.amount)
		if q.shape.radius<.45:
			var start_pos=island.body.position
			# Use the room side of the same door, outside the leaf sweep.
			island.body.position=centre-across*(1.58 if door.travel==0. else .86)+Vector3.UP*.05
			island.cam.position=island.body.position+Vector3.UP*1.6
			island.cam.look_at(door.center)
			for end in [0.,1.]:
				if not island.use_room_door() or door.goal!=end:errors+=1
				for i in range(50):island.step_room_doors(1./60)
				if door.amount!=end:
					print("room-side toggle failed ",door.item.name)
					errors+=1
			island.body.position=start_pos
			await physics_frame
			for i in range(55):
				island.body.velocity=-across*1.74+Vector3.DOWN*2.
				island.body.move_and_slide()
				await physics_frame
			var progress=(centre-island.body.position).dot(across)
			print("walked through ",progress)
			if progress<.46:errors+=1
			# Walk back from the actual arrival point, without resetting the player.
			for i in range(55):
				island.body.velocity=across*1.74+Vector3.DOWN*2.
				island.body.move_and_slide()
				await physics_frame
			var back=(island.body.position-centre).dot(across)
			print(door.item.name," return ",back)
			if back<.46:errors+=1
			island.body.position=centre
			door.goal=0.
			for i in range(110):island.step_room_doors(1./60)
			if door.amount!=1.:errors+=1
	for leaves in island.door_sets.values():
		if leaves[0].paired:await entrance_probe(leaves,q)
	# The side opening must clear both widths across the former dogleg.
	var gate=Vector3(5906.55,0,15831.)
	var dir=Vector3(4.2,0,-1.9).normalized()
	var ray=PhysicsRayQueryParameters3D.create(gate+Vector3.UP*8,gate-Vector3.UP*3)
	ray.exclude=[island.body.get_rid()]
	var hit=island.get_world_3d().direct_space_state.intersect_ray(ray)
	print("gate ground ",hit.get("position"))
	if hit.is_empty():errors+=1
	else:
		for i in range(-22,23):
			var surface=gate+dir*i*.05
			ray.from=surface+Vector3.UP*6.
			ray.to=surface-Vector3.UP
			var h=island.get_world_3d().direct_space_state.intersect_ray(ray)
			q.transform=Transform3D(Basis.IDENTITY,h.position+Vector3.UP*1.105)
			if not island.get_world_3d().direct_space_state.intersect_shape(q,1).is_empty():
				errors+=1
				print("gate blocked ",i,h.position)
			if i%5==0:print("slope ",i,h.position.y)
		island.body.position=hit.position-dir*1.1+Vector3.UP*.7
		for i in range(34):
			island.body.velocity=Vector3.DOWN*2.
			island.body.move_and_slide()
			await physics_frame
		for i in range(100):
			island.body.velocity=dir*1.68+Vector3.DOWN*2.
			island.body.move_and_slide()
			await physics_frame
		print("side gate travel ",(island.body.position-hit.position).dot(dir),island.body.position)
		if (island.body.position-hit.position).dot(dir)<1.:errors+=1
		for i in range(110):
			island.body.velocity=-dir*2.6+Vector3.DOWN*2.
			island.body.move_and_slide()
			await physics_frame
			if i%15==0:print("return ",i," ",island.body.position)
		print("uphill exit ",(island.body.position-hit.position).dot(dir))
		if (island.body.position-hit.position).dot(dir)>-.7:errors+=1
	print("FAIL ",errors)
	quit(1 if errors else 0)


func check_joinery(d):
	# Inspect both sides of every pivot over the complete stroke, including
	# the transform used for collision. Tolerance accounts for 16 km float32.
	var max_error=0.
	var tangent=Vector3(cos(d.yaw),0,sin(d.yaw))
	if d.travel>0. and d.wheels.size()!=2:errors+=1
	for i in range(101):
		var t=i/100.
		island.pose_door(d,t,false)
		var u=smoothstep(0.,1.,t)
		var offset=tangent*d.travel*u
		var expected=d.pivot+offset
		var pose=d.item.global_transform
		max_error=maxf(max_error,pose.origin.distance_to(expected))
		max_error=maxf(max_error,(pose*(d.center-d.pivot)).distance_to(d.solid.global_position))
		max_error=maxf(max_error,(pose.basis*tangent).distance_to(tangent.rotated(Vector3.UP,u*d.turn)))
		for wheel in d.wheels:
			var rot=wheel[0].global_transform
			max_error=maxf(max_error,rot.origin.distance_to(wheel[2]+offset))
			var roll=Vector3.UP.rotated(wheel[1],-u*d.travel/wheel[3])
			max_error=maxf(max_error,(rot.basis*Vector3.UP).distance_to(roll))
	if max_error>.0015:errors+=1
	print("JOINT ",d.item.name," max error ",max_error)

func entrance_probe(leaves,q):
	var d=leaves[0]
	var old_errors=errors
	if leaves.size()!=2 or leaves[1].turn!=-d.turn:
		errors+=1
		return
	var swing=Vector3(sin(d.yaw),0,-cos(d.yaw))
	var outside=-swing if d.inward else swing
	if d.inward!=("Front" in str(d.item.name)):errors+=1
	var sill=d.focus-Vector3.UP*1.06
	for direction in [outside,-outside]:
		island.body.position=sill+direction*1.21+Vector3.UP*.051
		island.cam.position=island.body.position+Vector3.UP*1.6
		island.cam.look_at(d.focus)
		for end in [0.,1.]:
			if not island.use_room_door() or d.goal!=end:errors+=1
			for i in range(70):
				island.step_room_doors(1./60)
				if d.amount!=leaves[1].amount:errors+=1
			await physics_frame
			q.transform=Transform3D(Basis.IDENTITY,sill+Vector3.UP)
			var free=island.get_world_3d().direct_space_state.intersect_shape(q,1).is_empty()
			if free!=(end==1.) or d.amount!=end:errors+=1
		if q.shape.radius<.45:
			for i in range(79):
				island.body.velocity=-direction*1.74+Vector3.DOWN*2.
				island.body.move_and_slide()
				await physics_frame
			var travel=1.21+(sill-island.body.position).dot(direction)
			print(d.item.name," crossing ",travel)
			if travel<2.05:errors+=1
	# Stand off centre to block only one leaf. Both must reverse together.
	for leaf in leaves:
		island.body.position=leaf.center-Vector3.UP+swing*.24
		for panel in leaves:panel.goal=0.
		for i in range(140):island.step_room_doors(1./60)
		for panel in leaves:
			if panel.amount!=1.:errors+=1
	print("PAIR ",d.item.name," errors ",errors-old_errors)
