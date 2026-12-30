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
		if not bb.grow(1.4).intersects(AABB(pos-Vector3(.01,.2,.01),Vector3(.02,5,.02))):continue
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
	log=FileAccess.open(dir+"/sections.csv",FileAccess.WRITE)
	dump=FileAccess.open(dir+"/sections.bin",FileAccess.WRITE)
	# Use the live mesh and test-only street preview exactly as loaded.

	var files={}
	for slug in ["leaf","star"]:
		var region=places.districts[slug]
		for k in range(region[1],region[2]):
			var cell=places.cells[k]
			if cell[1] in [1,3]:continue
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
