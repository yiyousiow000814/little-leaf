extends SceneTree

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
	var points={}
	var f=FileAccess.open(dir+"/walls.csv",FileAccess.READ)
	f.get_csv_line()
	while f.get_position()<f.get_length():
		var r=f.get_csv_line()
		if r.size()<5:continue
		points[r[0]]=Vector3(float(r[1]),0.,float(r[2]))
	var log=FileAccess.open(dir+"/faces.csv",FileAccess.WRITE)
	var out=FileAccess.open(dir+"/faces.bin",FileAccess.WRITE)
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
			if cell[1] not in [0,2]:continue
			var candidates={}
			for id in subset:
				var p2=subset[id]
				var bb=cell[0]
				if bb.position.x-3.<p2.x and p2.x<bb.end.x+3. and bb.position.z-3.<p2.z and p2.z<bb.end.z+3.:candidates[id]=p2
			if candidates.is_empty():continue
			atlas.seek(cell[2]+cell[3])
			var records=atlas.get_buffer(16*cell[4]).to_int32_array()
			for part in places.detailed(records,files):
				if part.size()!=2:continue
				var v=part[0][0]
				if not v is PackedVector3Array:continue
				log.store_csv_line([str(k),str(cell[1]),str(out.get_position()),str(v.size())," ".join(candidates.keys())])
				out.store_buffer(v.to_byte_array())
		print(slug," ",log.get_position())
		log.flush()
	log.close()
	files.clear()
	game.queue_free()
	for i in 5:await process_frame
	quit()
