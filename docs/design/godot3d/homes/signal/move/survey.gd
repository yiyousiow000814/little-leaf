extends SceneTree
# Sample each source independently after the actual streaming path.
func _initialize():call_deferred("run")
func run():
	var dir=OS.get_cmdline_user_args()[0]
	var places=preload("res://terrain/places/main.gd").new()
	places.set_process(false)
	places.signal_moves.index.clear() # Retain all other live corrections for this sample.
	root.add_child(places)
	var atlas=FileAccess.open(places.ATLAS,FileAccess.READ)
	var log=FileAccess.open(dir+"/source.csv",FileAccess.WRITE)
	var raw=FileAccess.open(dir+"/source.bin",FileAccess.WRITE)
	var files={}
	for slug in ["star","crane","cloud","oasis"]:
		var region=places.districts[slug]
		for k in range(region[1],region[2]):
			var cell=places.cells[k]
			if cell[1]==3:continue
			atlas.seek(cell[2]+cell[3])
			var records=atlas.get_buffer(16*cell[4]).to_int32_array()
			for i in range(0,records.size(),4):
				var path=places.paths[records[i]][0]
				if not ("/streets" in path or "/town_traffic" in path or "junctions.bin" in path):continue
				for part in places.detailed(records.slice(i,i+4),files):
					if part.size()!=2:continue
					var v=part[0][Mesh.ARRAY_VERTEX]
					log.store_csv_line([slug,path,str(records[i+1]),str(records[i+2]),str(raw.get_position()),str(v.size()/3)])
					raw.store_buffer(v.to_byte_array())
		print(slug," source bytes ",raw.get_position())
	log.close()
	raw.close()
	places.queue_free()
	quit()
