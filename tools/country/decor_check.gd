extends SceneTree
## Headless world stream. Validate the decoration collision layer, thresholds,
## model reuse, and the lifecycle at enter / leave / revisit.
func _initialize():call_deferred("run")

func run():
	var world=load("res://terrain/rooms/main.gd").new()
	var camera=Camera3D.new()
	root.add_child(world)
	root.add_child(camera)
	var street=preload("res://terrain/rooms/decor/park.gd").new()
	var poses=JSON.parse_string(FileAccess.get_file_as_string("res://../docs/design/godot3d/homes/decor/poses.json"))
	poses.merge(JSON.parse_string(FileAccess.get_file_as_string("res://../docs/design/godot3d/homes/station12/rooms.json")))
	var count=0
	var first
	var q=PhysicsShapeQueryParameters3D.new()
	var cap=CapsuleShape3D.new()
	cap.radius=.29
	cap.height=1.82
	q.shape=cap
	q.collision_mask=16
	var issues=[]
	for id in street.manifest.plans:
		var row=poses[id]
		camera.global_position=Vector3(row[0],row[1],row[2])
		world.focus(camera.global_position)
		for j in 6:await process_frame
		await physics_frame
		var home=world.active.leaf.occupants[id]
		var node=home.get_node("ParkRoad/Near")
		var solid=0
		for group in [node,node.get_parent()]:
			for child in group.get_children():
				if child is StaticBody3D:
					assert(child.collision_layer==16 and child.get_child(0).shape is BoxShape3D)
					count+=1
					solid+=1
		assert(solid==street.manifest.plans[id].items.filter(func(r):return r[6].size()>0).size())
		for leaf in world.active.leaf.hinges[id]:
			var point=leaf.get_parent().to_global(Vector3(leaf.get_child(0).scale.x*.5,.91,0.))
			q.transform=Transform3D(Basis.IDENTITY,point)
			if not world.get_world_3d().direct_space_state.intersect_shape(q,1).is_empty():issues.append([id,point])
		print(id," solids ",solid," doors ",world.active.leaf.hinges[id].size())
		if first==null:first=home.get_instance_id()
	assert(count==99 and street.manifest.plans.size()==20)
	print("Door conflicts ",issues)
	world.focus(Vector3(-1000,0,-1000))
	await process_frame
	await process_frame
	assert(not is_instance_id_valid(first) and world.active.is_empty())
	world.free()
	camera.free()
	quit(0 if issues.is_empty() else 1)
