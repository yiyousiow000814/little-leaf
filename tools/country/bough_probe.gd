extends SceneTree
## Test baked solids at the design stations. Include the trunk, omit furniture and NPCs.
func _initialize():
	call_deferred("run")

func run():
	var out:=OS.get_environment("CAFE_OUT")
	var probes=JSON.parse_string(FileAccess.get_file_as_string(out.path_join("probes.json")))
	var village=preload("res://terrain/elder/village.gd").new()
	root.add_child(village)
	village.index_pages()
	# Build collision pages once in isolation so that the test does not depend
	# on the order in which routes happen to visit overlapping streaming cells.
	for i in village.pages.size():
		var page=village.pages[i]
		if page[3]==0:continue
		village.load_page(i)
		var shape:=ConcavePolygonShape3D.new()
		var faces:PackedVector3Array=village.live[i].mesh.get_faces()
		shape.set_faces(faces.slice(0,page[3]))
		shape.backface_collision=true
		var collision:=CollisionShape3D.new()
		collision.shape=shape
		var body:=StaticBody3D.new()
		body.add_child(collision)
		village.live[i].add_child(body)
	var bark:=StaticBody3D.new()
	bark.name="Bark"
	var trunk=preload("res://terrain/elder/main.gd").new()
	var hull:ConcavePolygonShape3D=trunk.read_mesh("trunk0").create_trimesh_shape()
	trunk.free()
	hull.backface_collision=true
	var tree_shape:=CollisionShape3D.new()
	tree_shape.shape=hull
	bark.add_child(tree_shape)
	root.add_child(bark)
	await physics_frame
	await physics_frame
	var space=village.get_world_3d().direct_space_state
	var q:=PhysicsRayQueryParameters3D.new()
	q.collision_mask=1
	var capsule:=CapsuleShape3D.new()
	capsule.height=1.27
	capsule.radius=.185
	var body_test:=PhysicsShapeQueryParameters3D.new()
	body_test.shape=capsule
	body_test.collision_mask=1
	var summary:=FileAccess.open(out.path_join("walk.csv"),FileAccess.WRITE)
	summary.store_line("section,stations,missing_floor,blocked,first_issue")
	var bad:={}
	for key in probes:
		var miss:=0
		var blocked:=0
		var first:=""
		for p in probes[key]:
			var foot:=Vector3(p[0],p[1],p[2])
			q.from=foot+Vector3.UP*.276
			q.to=foot-Vector3.UP*.28
			var result=space.intersect_ray(q)
			if result.is_empty() or absf(result.normal.y)<.48:
				miss+=1
			else:
				body_test.transform=Transform3D(Basis.IDENTITY,result.position+Vector3.UP*.966)
				var contacts=space.intersect_shape(body_test,1)
				if contacts.is_empty():continue
				blocked+=1
				if first.is_empty():first="tree " if contacts[0].collider==bark else str(contacts[0].collider.get_parent().name)+" "
			if "(" not in first:first+=str(foot).replace(","," ")
		if miss+blocked>0:bad[key]=[miss,blocked]
		summary.store_line("%s,%s,%s,%s,%s"%[key,probes[key].size(),miss,blocked,first])
	summary.close()
	print("Probed ",probes.size()," sections, flagged ",bad.size())
	bark.queue_free()
	village.queue_free()
	await process_frame
	quit()
