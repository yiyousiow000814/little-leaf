extends SceneTree
func _initialize():call_deferred("run")

func run():
	var world=preload("res://terrain/rooms/main.gd").new()
	var cam=Camera3D.new()
	root.add_child(world)
	root.add_child(cam)
	var file=FileAccess.open("res://town/interior_data/qiaotou.bin",FileAccess.READ)
	var plans=JSON.parse_string(file.get_buffer(file.get_32()).get_string_from_utf8())
	var total=0
	var src=preload("res://terrain/rooms/decor/mai.gd").new("qiaotou")
	var packed=preload("res://terrain/rooms/decor/qiaotou.gd").new()
	var built:=0
	var seen:={}
	for p in src.manifest.plans.values():
		for r in p.rails:
			var key:=Vector3(r[4],r[5]-.015,float(r[8]))
			if seen.has(key):continue
			seen[key]=true
			var before=Time.get_ticks_usec()
			var fresh=src._pleats(r[4],r[5]-.015,r[8])
			built+=Time.get_ticks_usec()-before
			var mesh=packed._pleats(r[4],r[5]-.015,r[8])
			var a=fresh.surface_get_arrays(0)
			var b=mesh.surface_get_arrays(0)
			for col in [Mesh.ARRAY_VERTEX,Mesh.ARRAY_INDEX,Mesh.ARRAY_TEX_UV,Mesh.ARRAY_TEX_UV2]:
				assert(a[col]==b[col])
			for j in a[Mesh.ARRAY_NORMAL].size():assert(a[Mesh.ARRAY_NORMAL][j].distance_to(b[Mesh.ARRAY_NORMAL][j])<.0003)
	print("types ",seen.size()," geometry_us ",built," packed_us ",packed.cold_us)
	var collisions=0
	var linens=0
	var portals=0
	var issues=[]
	var cap:=CapsuleShape3D.new()
	cap.radius=.29
	cap.height=1.82
	var q:=PhysicsShapeQueryParameters3D.new()
	q.shape=cap
	q.collision_mask=16
	for plan in plans:
		var id=plan[0]
		if not id in preload("res://terrain/rooms/decor/qiaotou.gd").IDS:continue
		cam.position=Vector3(plan[1],plan[2]+1.6,plan[3])
		world.focus(cam.position)
		for j in 6:await process_frame
		await physics_frame
		var district=world.active.qiaotou
		var home=district.occupants[id]
		var decor=district.decor
		var row=decor.manifest.plans[id]
		var solid=0
		assert(home.get_children().filter(func(c):return c.has_meta("detail")).size()==row.fit.size())
		assert(home.get_children().filter(func(c):return c.has_meta("return")).size()==row.returns.size())
		if id in ["11738","11742","11744"]:
			var seat=decor._shape("椅_能躺的沙发")[0]
			assert(absf(seat.get_aabb().position.y)<.0001)
		for rect in row.regions:
			cam.position=home.to_global(Vector3((rect[0]+rect[2])*.5,1.6,-(rect[1]+rect[3])*.5))
			world.focus(cam.position)
			for j in 2:await process_frame
			assert(home.has_node("ParkRoad/Near"))
		var detail=home.get_node("ParkRoad/Near")
		for group in [detail,detail.get_parent()]:
			for child in group.get_children():
				if child is StaticBody3D:
					assert(child.collision_layer==16 and child.get_child(0).shape is BoxShape3D)
					solid+=1
		await physics_frame
		for p in row.doors:
			var pt=home.to_global(Vector3(p[0],p[1],p[2]))
			q.transform=Transform3D(Basis.IDENTITY,pt)
			if not world.get_world_3d().direct_space_state.intersect_shape(q,1).is_empty():issues.append([id,pt])
			portals+=1
		assert(solid==row.items.filter(func(r):return r[6].size()>0).size())
		var fabrics=home.get_meta("linen")
		assert(fabrics.size()==row.rails.size())
		for node in fabrics:
			var a=node.mesh.surface_get_arrays(0)
			assert(a[Mesh.ARRAY_TEX_UV2].size()==a[Mesh.ARRAY_VERTEX].size())
		decor.draw_pair(home,0,false)
		decor.air_window(home,0,true)
		print(id," items ",home.get_meta("decor")," lamps ",row.lights.size()," solids ",solid," fabrics ",fabrics.size()," extra ",row.extra.size()," openings ",row.doors.size())
		collisions+=solid
		total+=home.get_meta("decor")
		linens+=fabrics.size()
	print("items ",total," cloth ",linens," solids ",collisions," portals ",portals," blocked ",issues)
	assert(collisions==85 and total==474 and linens==124 and portals==51)
	world.focus(Vector3(-1000,0,-1000))
	await process_frame
	world.free()
	cam.free()
	quit(0 if issues.is_empty() else 1)
