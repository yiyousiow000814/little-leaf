extends SceneTree
func _initialize():call_deferred("run")
func shape_for(key:String,names:Array)->ArrayMesh:
	var no=names.find(key)
	var data=FileAccess.get_file_as_bytes("res://model_packets/"+str(no)+".bin")
	var shape:=ArrayMesh.new()
	var cur:=0
	while cur<data.size():
		var n:=data.decode_u32(cur+4)
		var ni:=data.decode_u32(cur+8)
		cur+=12
		var arrays:=[];arrays.resize(Mesh.ARRAY_MAX)
		for a in [Mesh.ARRAY_VERTEX,Mesh.ARRAY_NORMAL]:
			arrays[a]=data.slice(cur,cur+n*12).to_vector3_array();cur+=n*12
		for a in [Mesh.ARRAY_TEX_UV,Mesh.ARRAY_TEX_UV2]:
			arrays[a]=data.slice(cur,cur+n*8).to_vector2_array();cur+=n*8
		arrays[Mesh.ARRAY_INDEX]=data.slice(cur,cur+ni*4).to_int32_array();cur+=ni*4
		preload("res://town/upholstery.gd").new().tailor(arrays,shape,key)
		shape.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
	return shape
func vs(v:Vector3)->Array:return [v.x,v.y,v.z]
func run():
	var names:Array=JSON.parse_string(FileAccess.get_file_as_string("res://model_packets/keys.json"))
	var data=JSON.parse_string(FileAccess.get_file_as_string("res://manifest.json"))
	var cnt:=0;var fail:=0;var report:=[]
	var query=PhysicsShapeQueryParameters3D.new()
	var cap:=CapsuleShape3D.new();cap.radius=.185;cap.height=1.27
	query.shape=cap;query.collision_mask=1|8|16
	for h in data.furniture:
		for change in data.furniture[h].changes:
			var row=change[2]
			var mesh=shape_for(row[0],names)
			var node:=MeshInstance3D.new();node.mesh=mesh
			node.position=Vector3(row[1],row[2],row[3]);node.rotation.y=row[4]
			root.add_child(node)
			var bounds=node.get_aabb()
			# Exact current footpath.gd furniture collision branch for these chairs.
			var volume:=BoxShape3D.new();volume.size=bounds.size.max(Vector3.ONE*.012)
			var hit:=CollisionShape3D.new();hit.shape=volume;hit.position=bounds.get_center()
			var body:=StaticBody3D.new();body.collision_layer=16;body.collision_mask=0
			body.add_child(hit);node.add_child(body)
			await physics_frame;await physics_frame
			query.transform=Transform3D(Basis.IDENTITY,node.global_position+Vector3.UP*.966)
			var collisions=root.world_3d.direct_space_state.intersect_shape(query,2)
			var pass_test=body.global_transform.is_equal_approx(node.global_transform) and hit.global_position.is_equal_approx(node.to_global(bounds.get_center())) and collisions.size()==1 and collisions[0].collider==body
			if not pass_test:fail+=1
			cnt+=1
			var entry={"house":h,"chair":row[0],"position":vs(node.global_position),"yaw":rad_to_deg(node.rotation.y),"box":vs(volume.size),"box_center":vs(hit.global_position),"one_body_hit":collisions.size(),"pass":pass_test}
			report.append(entry);print("PASS " if pass_test else "FAIL ",entry)
			node.free()
			await physics_frame
	var f=FileAccess.open("res://../chair-pose-result.json",FileAccess.WRITE);f.store_string(JSON.stringify({"checks":cnt,"failures":fail,"tests":report},"\t"))
	print("CHAIR PHYSICS=",cnt," FAILURES=",fail)
	quit(0 if fail==0 else 1)
