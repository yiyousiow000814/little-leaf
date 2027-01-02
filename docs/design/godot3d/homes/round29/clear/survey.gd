extends SceneTree
var points := {}
var log: FileAccess
var dump: FileAccess
func _initialize():
	call_deferred("go")

func save_part(name_key,v,ids):
	if v.is_empty():return
	log.store_csv_line([str(name_key),str(dump.get_position()),str(v.size())," ".join(ids)])
	dump.store_buffer(v.to_byte_array())

func overlaps(bb:AABB):
	var ids=[]
	for id in points:
		var pos=points[id]
		if not bb.grow(2.).intersects(AABB(pos-Vector3(.01,.2,.01),Vector3(.02,8.3,.02))):continue
		ids.append(id)
	return ids

func go():
	var dir=OS.get_cmdline_user_args()[0]
	var game=preload("res://terrain/world.tscn").instantiate()
	game.manual=true
	root.add_child(game)
	game.set_process(false)
	var places=game.get_node("places")
	var atlas=FileAccess.open(places.ATLAS,FileAccess.READ)
	var f=FileAccess.open(dir+"/targets.csv",FileAccess.READ)
	f.get_csv_line()
	while f.get_position()<f.get_length():
		var r=f.get_csv_line()
		if r.size()>=4:points[r[0]]=Vector3(float(r[1]),float(r[2]),float(r[3]))
	points["original_10362"]=Vector3(8646.2,57.4956,7113.7)
	log=FileAccess.open(dir+"/sections.csv",FileAccess.WRITE)
	dump=FileAccess.open(dir+"/sections.bin",FileAccess.WRITE)
	# Use the live mesh and test-only street preview exactly as loaded.

	var files={}
	for slug in ["leaf","star"]:
		var region=places.districts[slug]
		for k in range(region[1],region[2]):
			var cell=places.cells[k]
			if cell[1]==1:continue
			if cell[1]==3:
				if overlaps(cell[0].grow(8.)).is_empty():continue
				atlas.seek(cell[2])
				var groups=JSON.parse_string(places.block(atlas).get_string_from_utf8())
				places.westbay.grove(cell[2],groups)
				var bucket=Node3D.new()
				places.grove(bucket,groups,0.,k)
				for stand in bucket.get_children():
					var mesh=places.tree_model(stand.get_meta("kind"),stand.get_meta("variant"),false,false)
					for j in stand.multimesh.instance_count:
						var frame=stand.multimesh.get_instance_transform(j)
						var ids=overlaps(frame*mesh.get_aabb())
						if ids.is_empty():continue
						for s in mesh.get_surface_count():
							var a=mesh.surface_get_arrays(s)
							# Ignore leaf billboards. The shader expands these for the view angle.
							if a[Mesh.ARRAY_CUSTOM0]!=null:continue
							var v=a[Mesh.ARRAY_VERTEX]
							if a[Mesh.ARRAY_INDEX]!=null:
								var out=PackedVector3Array()
								for ix in a[Mesh.ARRAY_INDEX]:out.append(v[ix])
								v=out
							save_part("grove/%s/%d/%d"%[stand.get_meta("kind"),k,j],frame*v,ids)
				bucket.free()
				continue
			var candidates=overlaps(cell[0])
			if candidates.is_empty():continue
			atlas.seek(cell[2]+cell[3])
			var records=atlas.get_buffer(16*cell[4]).to_int32_array()
			for part in places.detailed(records,files):
				if part.size()!=2:continue
				var v=part[0][0]
				if v is PackedVector3Array:save_part(slug+"/"+str(k)+"/"+str(cell[1]),v,candidates)
		print(slug," ",dump.get_position())
	var station=game.get_node("station")
	station._stream(Vector3(8945.,61.,7105.))
	for m in station.find_children("*","MeshInstance3D",true,false):
		if not m.mesh or str(m.name).begins_with("pavingfar_"):continue
		var candidates=overlaps(m.global_transform*m.get_aabb())
		if not candidates.is_empty():
			save_part(str(m.get_parent().name)+"/"+str(m.name),m.global_transform*m.mesh.get_faces(),candidates)
	print("Targets ",points.size()," bytes ",dump.get_position())
	dump.close()
	log.close()
	files.clear()
	game.queue_free()
	for i in 5:await process_frame
	quit()
