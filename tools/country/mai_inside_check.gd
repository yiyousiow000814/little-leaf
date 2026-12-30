extends SceneTree
func _initialize():call_deferred("run")

func run():
	var world=preload("res://terrain/rooms/main.gd").new()
	var cam=Camera3D.new()
	root.add_child(world)
	root.add_child(cam)
	var file=FileAccess.open("res://town/interior_data/wheat.bin",FileAccess.READ)
	var plans=JSON.parse_string(file.get_buffer(file.get_32()).get_string_from_utf8())
	var total=0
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
		if not id in preload("res://terrain/rooms/decor/mai.gd").HOMES:continue
		cam.position=Vector3(plan[1],plan[2]+1.6,plan[3])
		world.focus(cam.position)
		for j in 6:await process_frame
		await physics_frame
		var district=world.active.wheat
		var home=district.occupants[id]
		var decor=district.decor
		var row=decor.manifest.plans[id]
		var solid=0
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
		for door in district.hinges[id]:
			var frame=door.get_parent().get_child(0).position
			var pt=door.get_parent().to_global(Vector3(frame.x,.91,frame.z*.5))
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
		print(id," items ",home.get_meta("decor")," lamps ",row.lights.size()," solids ",solid," fabrics ",fabrics.size()," portals ",district.hinges[id].size())
		collisions+=solid
		total+=home.get_meta("decor")
		linens+=fabrics.size()
	print("items ",total," cloth ",linens," solids ",collisions," portals ",portals," blocked ",issues)
	assert(collisions==73 and total==530 and linens==94 and portals==36)
	world.focus(Vector3(-1000,0,-1000))
	await process_frame
	world.free()
	cam.free()
	quit(0 if issues.is_empty() else 1)
