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
	var out=FileAccess.open(dir+"/roads.dat",FileAccess.WRITE)
	var log=FileAccess.open(dir+"/roads.csv",FileAccess.WRITE)
	var files={}
	for slug in places.districts:
		var region=places.districts[slug]
		for k in range(region[1],region[2]):
			var cell=places.cells[k]
			if cell[1]!=1:continue
			atlas.seek(cell[2]+cell[3])
			var records=atlas.get_buffer(16*cell[4]).to_int32_array()
			for part in places.detailed(records,files):
				if part.size()!=2:continue
				var v=part[0][0]
				if not v is PackedVector3Array:continue
				log.store_csv_line([slug,str(k),str(out.get_position()),str(v.size())])
				out.store_buffer(v.to_byte_array())
		print(slug," ",out.get_position())
		log.flush()
	var street=preload("res://town/station/street.gd").new()
	game.add_child(street)
	street.build([-1])
	preload("res://town/station/pavement.gd").solid(street)
	for node in street.get_children():
		if not node.has_node("WalkingPlane"):continue
		var col=node.get_node("WalkingPlane").get_child(0)
		var v=col.global_transform*col.shape.get_faces()
		log.store_csv_line(["station",str(node.name),str(out.get_position()),str(v.size())])
		out.store_buffer(v.to_byte_array())
	log.close()
	out.close()
	files.clear()
	game.queue_free()
	for i in 5:await process_frame
	quit()
