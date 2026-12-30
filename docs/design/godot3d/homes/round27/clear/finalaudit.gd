extends SceneTree

var library=preload("res://terrain/places/lamp_meshes.gd").new()
var poses={}
var variants={}
func touching(geo,id,reference):
	var a=poses[id]
	var key=variants.get(id,library.recipe(a))
	var basis=Basis(Vector3.UP,-float(a[4])).scaled(Vector3.ONE*float(a[5]))
	for part in 2:
		var verts=library.templates[key][part].get_faces()
		var f=Transform3D(basis,reference+(Vector3(a[7]-a[0],a[8]-a[1],a[9]-a[2]) if part else Vector3.ZERO))
		var v=f*verts
		for i in range(0,v.size(),3):
			for j in 3:
				var hit=geo.intersect_segment(v[i+j],v[i+(j+1)%3])
				if not hit.is_empty():
					if hit.position.y-reference.y<.13:continue
					return hit.position
	return null
func _initialize():
	call_deferred("go")

func go():
	var dir=OS.get_cmdline_user_args()[0]
	var game=preload("res://terrain/world.tscn").instantiate()
	game.manual=true
	root.add_child(game)
	game.set_process(false)
	var places=game.get_node("places")
	var atlas=FileAccess.open(places.ATLAS,FileAccess.READ)
	# QA: avoid the moved fixture intersecting its own reference by
	# probing against the streamed city with the mapped lamps separated.
	for bucket in places.lamp_shifts.index.values():
		for run in bucket.values():
			for r in run[1]:r[3]=null
	var points={}
	library.read_library()
	var table=JSON.parse_string(FileAccess.get_file_as_string("res://terrain/places/world_lamps.json"))
	variants=table.get("variants",{})
	var moved=JSON.parse_string(FileAccess.get_file_as_string(dir+"/probeids.json"))
	for row in table["new"]+table["old"]:
		var id=str(int(row[10]))
		if not row[10] in moved or row[10] in table["skip"] or id in table["wall"]:continue
		points[id]=Vector3(row[0],row[1],row[2])
		poses[id]=row
		if int(row[10])>=10000 and int(row[3])!=1:
			poses[id][5]=1.
	print("Live: ",points.size())
	var log=FileAccess.open(dir+"/after.csv",FileAccess.WRITE)
	log.store_csv_line(["id","slug","k","channel","x","y","z","above"])
	var files={}
	for slug in places.districts:
		var region=places.districts[slug]
		var subset={}
		for id in points:
			var pt=points[id]
			if region[0].grow(4.).has_point(Vector2(pt.x,pt.z)):subset[id]=pt
		if subset.is_empty():continue
		for k in range(region[1],region[2]):
			var cell=places.cells[k]
			if cell[1] in [1,3]:continue
			var candidates={}
			for id in subset:
				if cell[0].grow(4.).has_point(subset[id]):candidates[id]=subset[id]
			if candidates.is_empty():continue
			atlas.seek(cell[2]+cell[3])
			var records=atlas.get_buffer(16*cell[4]).to_int32_array()
			for part in places.detailed(records,files):
				if part.size()!=2:continue
				var v=part[0][0]
				if not v is PackedVector3Array:continue
				var geo=TriangleMesh.new()
				if not geo.create_from_faces(v):continue
				for id in candidates:
					var p=candidates[id]
					var broad=false
					for idx in 25:
						var rad=0.0 if idx==0 else .14*(1+int((idx-1)/8))
						var offset=Vector3.RIGHT.rotated(Vector3.UP,TAU*idx/8.)*rad
						var t:Vector3=p+offset
						if geo.intersect_segment(t+Vector3.UP*.13,t+Vector3.UP*4.6).is_empty():continue
						broad=true
						break
					if not broad:continue
					var at=touching(geo,id,p)
					if at!=null:log.store_csv_line([id,slug,str(k),str(cell[1]),str(at.x),str(at.y),str(at.z),str(at.y-p.y)])
		print(slug," ",log.get_position())
		log.flush()
	log.close()
	files.clear()
	game.queue_free()
	for i in 5:await process_frame
	quit()
