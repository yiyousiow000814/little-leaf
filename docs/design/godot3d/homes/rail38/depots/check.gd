extends SceneTree

func _initialize():
	verify.call_deferred()

func verify():
	var depots = preload("res://terrain/depots/main.gd").new()
	root.add_child(depots)
	var aprons = preload("res://terrain/outland/ground.gd").new()
	root.add_child(aprons)
	var missed := 0
	var rail_count := 0
	for key in ["1966","1972","1975","1978"]:
		if key!="1978":
			aprons.load_site(key)
			var apron:MeshInstance3D = aprons.active[key]
			var land := StaticBody3D.new()
			var slab := CollisionShape3D.new()
			slab.shape = apron.mesh.create_trimesh_shape()
			slab.shape.backface_collision = true
			land.collision_layer = 8
			land.add_child(slab)
			apron.add_child(land)
			var level:float=apron.get_aabb().end.y+apron.position.y
			if absf(level-depots.anchors[key][1])>.025:missed+=1
		var entry = depots.plans[key][0]
		var eye := Vector3(entry[0],entry[1]+1.55,entry[2])
		depots.focus(eye)
		for i in 300:
			if depots.active.has(key):break
			await process_frame
		if not depots.active.has(key) or not depots.rooms.rooms.occupants.has(key):
			printerr("Missing ", key)
			missed+=1
			continue
		var occupant:Node3D=depots.rooms.rooms.occupants[key]
		var cars:=0
		for obj in occupant.get_children():
			if obj is MeshInstance3D and obj.get_aabb().size.z>16.9 and obj.get_aabb().size.z<17.1:
				var width:float=obj.get_aabb().size.x
				if absf(width-3.6)>.001 or absf(obj.get_aabb().size.y-4.2)>.001:missed+=1
				cars+=1
		if cars!={"1966":3,"1972":5,"1975":2,"1978":0}[key]:missed+=1
		print(key,",",cars,",",depots.rooms.rooms.hinges[key].size())
		var shell:MeshInstance3D=depots.active[key]
		var body:=StaticBody3D.new()
		var shape:=CollisionShape3D.new()
		shape.shape=shell.mesh.create_trimesh_shape()
		shape.shape.backface_collision=true
		body.collision_layer=8
		body.add_child(shape)
		shell.add_child(body)
		depots.doors.set_process(false)
		for gate in depots.doors.gates[key]:
			var rail:bool = gate[1][4]>=4.
			if rail:rail_count+=1
			var pivot:Node3D=gate[0]
			var width:float=gate[1][4]
			var height:float=gate[1][5]
			var sweep := PhysicsShapeQueryParameters3D.new()
			var box := BoxShape3D.new()
			box.size=Vector3(width-.02 if rail else .66,height-.2 if rail else 1.72,1.)
			sweep.shape=box
			sweep.transform=pivot.global_transform*Transform3D(Basis.IDENTITY,Vector3.UP*(height/2+.035 if rail else 1.05))
			sweep.collision_mask=9
			var physics:=pivot.get_world_3d().direct_space_state
			var hits:=[]
			for opening in [0.,1.]:
				depots.doors.pose(gate,opening)
				await physics_frame
				await physics_frame
				var found=physics.intersect_shape(sweep,64)
				hits.append(found.size())
				if opening and not found.is_empty():
					for row in found:print("collision ",row.collider.get_path())
			print("portal," if rail else "service,",key,",",width,",",height,",",hits[0],",",hits[1])
			if hits[0]==0 or hits[1]!=0:missed+=1
	aprons.queue_free()
	depots.queue_free()
	await process_frame
	print("rail_portals=",rail_count," failed=",missed)
	quit(0 if (rail_count==7 and missed==0) else 1)
