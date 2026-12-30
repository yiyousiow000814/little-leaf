extends SceneTree
const FIX=preload("res://terrain/places/street_fix.gd")
const BED=preload("res://town/station/pavement.gd")

func block(fp):
	var size = fp.get_32()
	return fp.get_buffer(fp.get_32()).decompress(size,FileAccess.COMPRESSION_DEFLATE)

func _initialize():
	call_deferred("run")

func run():
	var a=FIX.new()
	var b=FIX.new(false,"station_lane")
	var count=0
	var failed=0
	for file in b._walks:
		var fp=FileAccess.open("res://"+file,FileAccess.READ)
		for off in b._walks[file]:
			fp.seek(int(off))
			var geo=a.patch(file,int(off),[block(fp),block(fp),block(fp)])
			geo=b.patch(file,int(off),geo)
			assert(geo[0].size()==geo[1].size() and geo[0].size()/3==geo[2].size()/4)
			count+=1
		fp.close()
	print("verified visual + collision overlays ", count)
	var d=JSON.parse_string(FileAccess.get_file_as_string("res://town/station/street.json"))
	var s=Node3D.new()
	root.add_child(s)
	for p in d["人行道"]:
		var n=Node3D.new()
		n.name="paving_"+p["名"]
		var r=p["往右"]
		var i=p["往屋里"]
		var o=p["原点"]
		n.transform=Transform3D(Basis(Vector3(r[0],0,r[1]).normalized(),Vector3.UP,-Vector3(i[0],0,i[1]).normalized()),Vector3(o[0],o[1],o[2]))
		s.add_child(n)
		var m=MeshInstance3D.new()
		m.name="joint_"+p["名"]
		m.mesh=load("res://town/station/meshes/"+m.name+".res")
		n.add_child(m)
	BED.solid(s)
	BED.solid(s)
	await physics_frame
	await physics_frame
	for n in s.get_children():
		assert(n.get_child_count()==2)
		var body=n.get_node("WalkingPlane")
		var verts=body.get_child(0).shape.get_faces()
		var ntest=0
		var errors=0
		for j in range(0,verts.size(),3):
			var center=body.get_child(0).to_global((verts[j]+verts[j+1]+verts[j+2])/3.)
			var cast=PhysicsRayQueryParameters3D.create(center+Vector3.UP,center-Vector3.UP,8)
			var r=s.get_world_3d().direct_space_state.intersect_ray(cast)
			if r.is_empty() or absf(r.position.y-center.y)>.003:errors+=1
			ntest+=1
		failed+=errors
		print(n.name," faces ",ntest," misses ",errors)
	s.queue_free()
	await process_frame
	quit(1 if failed>0 or count!=33 else 0)
