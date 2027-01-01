extends SceneTree
# Survey the original right-hand door sweep and the opposite body edge.
func _initialize():call_deferred("run")

func run():
	var world=preload("res://terrain/world.tscn").instantiate()
	world.manual=true
	root.add_child(world)
	world.set_process(false)
	var places=world.get_node("places")
	places.lock.lock()
	places.finished=true
	places.lock.unlock()
	places.wake.post()
	places.reader.wait_to_finish()
	var atlas=FileAccess.open(places.ATLAS,FileAccess.READ)
	var files={}
	var area=places.districts["fogport"]
	var cars=[]
	for key in range(area[1],area[2]):
		var cell=places.cells[key]
		if cell[1]!=2:continue
		atlas.seek(cell[2]+cell[3])
		var rows=atlas.get_buffer(16*cell[4]).to_int32_array()
		for i in range(0,rows.size(),4):
			if places.paths[rows[i]][0]!="town/fogport/town_traffic00.bin":continue
			for item in places.detailed(rows.slice(i,i+4),files):
				if item.size()==6 and item[0]=="car_yuan":cars.append(item[1])
	var space=world.get_world_3d().direct_space_state
	for key in range(area[1],area[2]):
		var cell=places.cells[key]
		if cell[1]==3:continue
		var near=false
		for pose in cars:
			if cell[0].grow(4.).has_point(pose.origin):near=true
		if not near:continue
		atlas.seek(cell[2]+cell[3])
		var rows=atlas.get_buffer(16*cell[4]).to_int32_array()
		for item in places.detailed(rows,files):
			if item.size() not in [2,4] or not item[0] is Array or item[0].size()!=Mesh.ARRAY_MAX:continue
			var points=item[0][Mesh.ARRAY_VERTEX]
			if not points or points.size()%3!=0:continue
			var shape=ConcavePolygonShape3D.new()
			shape.backface_collision=true
			shape.set_faces(points)
			var body=StaticBody3D.new()
			var hit=CollisionShape3D.new()
			hit.shape=shape
			if item.size()==4:body.position=item[3]
			body.add_child(hit)
			root.add_child(body)
	await physics_frame
	await physics_frame
	var probe=PhysicsShapeQueryParameters3D.new()
	probe.shape=BoxShape3D.new()
	print("MESH ",root.get_child_count())
	for pose in cars:
		if pose.origin.z>12850.:continue
		for step in [Vector3.ZERO,Vector3(-.56,0,-1.235),Vector3(.56,0,-1.235),Vector3(-.56,0,1.25),Vector3(.56,0,1.25)]:
			var pt=pose*step
			var ray=PhysicsRayQueryParameters3D.create(pt+Vector3.UP*2.5,pt-Vector3.UP*2.)
			var h=space.intersect_ray(ray)
			assert(h and absf(h.position.y-pt.y)<.008)
	var hulls=[]
	for pose in cars:
		var body=StaticBody3D.new()
		var hit=CollisionShape3D.new()
		hit.shape=BoxShape3D.new()
		hit.shape.size=Vector3(1.55,1.47,3.86)
		body.add_child(hit)
		body.transform=pose.translated_local(Vector3.UP*.96)
		root.add_child(body)
		hulls.append(body.get_rid())
	await physics_frame
	await physics_frame
	var pass_count=0
	for pose in cars:
		var result=-1
		probe.exclude=[hulls[cars.find(pose)]]
		for step in range(0,20):
			var shift=-(step%10)*.05
			var candidate=pose if step<10 else pose.rotated_local(Vector3.UP,PI)
			probe.shape.size=Vector3(1.09,1.445,1.32)
			probe.transform=candidate.translated_local(Vector3(1.28+shift,.985,-.145))
			if not space.intersect_shape(probe,1).is_empty():continue
			probe.shape.size=Vector3(1.63,1.51,3.90)
			probe.transform=candidate.translated_local(Vector3(shift,.985,0))
			if not space.intersect_shape(probe,1).is_empty():continue
			result=step
			break
		if result!=0:print("BAY ",pose.origin," ",result)
		else:pass_count+=1
	assert(cars.size()==81 and root.get_child_count()>100 and pass_count==81)
	print("CLEAR ",pass_count," / ",cars.size())
	quit()
