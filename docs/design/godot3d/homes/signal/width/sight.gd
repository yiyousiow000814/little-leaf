extends SceneTree

# Dump the same detailed town meshes, crown cards and posts used by the game.
var log
var raw
var sites
func near(p:Vector3,slug:String,distance:float)->bool:
	for row in sites:
		if p.distance_squared_to(Vector3(row[0],row[1],row[2]))<=distance*distance:return true
	return false

func save(slug,key:String,v:PackedVector3Array,card=null):
	if not v.size():return
	log.store_csv_line([slug,key,str(raw.get_position()),str(v.size()),str(int(card!=null))])
	raw.store_buffer(v.to_byte_array())
	if card!=null:raw.store_buffer(card.to_byte_array())

func _initialize():call_deferred("run")

func run():
	var dir=OS.get_cmdline_user_args()[0]
	var places=preload("res://terrain/places/main.gd").new()
	places.set_process(false)
	root.add_child(places)
	sites=JSON.parse_string(FileAccess.get_file_as_string("res://terrain/places/signal_moves.json")).sites
	var atlas=FileAccess.open(places.ATLAS,FileAccess.READ)
	log=FileAccess.open(dir+"/sight.csv",FileAccess.WRITE)
	raw=FileAccess.open(dir+"/sight.bin",FileAccess.WRITE)
	var files={}
	for slug in ["star","crane","cloud","oasis"]:
		var region=places.districts[slug]
		for k in range(region[1],region[2]):
			var cell=places.cells[k]
			var box:AABB=cell[0]
			if not near(box.get_center(),slug,24.+box.size.length()*.5):continue
			if cell[1]==3:
				atlas.seek(cell[2])
				var packet=JSON.parse_string(places.block(atlas).get_string_from_utf8())
				places.wild_stems.prune(packet,places.districts,k)
				for kind in packet:
					var trees=packet[kind]
					if trees.is_empty():continue
					var variant=posmod(hash(Vector2(trees[0][0],trees[0][2])),4)
					for row in trees:
						var origin=Vector3(row[0],row[1],row[2])
						if not near(origin,slug,20.+row[3]):continue
						var t=Transform3D(Basis(Vector3.UP,row[5]).scaled(Vector3(row[3],row[4],row[3])),origin)
						var mesh=places.tree_model(kind,variant,false)
						for j in mesh.get_surface_count():
							var arr=mesh.surface_get_arrays(j)
							var v:PackedVector3Array=t*arr[Mesh.ARRAY_VERTEX]
							var c=arr[Mesh.ARRAY_CUSTOM0]
							if c!=null:
								for u in range(0,c.size(),4):
									c[u]*=row[3]
									c[u+1]*=row[3]
							if arr[Mesh.ARRAY_INDEX]!=null:
								assert(c==null)
								var expanded=PackedVector3Array()
								for idx in arr[Mesh.ARRAY_INDEX]:expanded.append(v[idx])
								v=expanded
							save(slug,"tree.%s.%s.%s"%[kind,row[0],row[2]],v,c)
				continue
			if not near(box.get_center(),slug,16.+box.size.length()*.5):continue
			atlas.seek(cell[2]+cell[3])
			var records=atlas.get_buffer(16*cell[4]).to_int32_array()
			for i in range(0,records.size(),4):
				var path=places.paths[records[i]][0]
				if not ("/houses" in path or "/town_traffic" in path or "/fixtures" in path or "/yards" in path or "/streets" in path):continue
				for part in places.detailed(records.slice(i,i+4),files):
					if part.size()!=2:continue
					save(slug,path,part[0][Mesh.ARRAY_VERTEX])
		print(slug," sight bytes ",raw.get_position())
	var lamps=preload("res://terrain/places/world_lamps.gd").new()
	root.add_child(lamps)
	lamps.install()
	for cell in lamps.geometry.cells:
		for record in lamps.geometry.cells[cell]:
			var row=record[0]
			var origin=Vector3(row[0],row[1],row[2])
			if not near(origin,"",20.):continue
			var key=record[1]
			var basis=Basis(Vector3.UP,-row[4]).scaled(Vector3.ONE*row[5])
			for j in 2:
				if not j and not record[2]:continue
				var part=lamps.geometry.templates[key][j]
				if not part:continue
				var at=origin if j==0 else Vector3(row[7],row[8],row[9])
				if not j and not record[4].is_empty():at=Vector3(record[4][0],record[4][1],record[4][2])
				save(row[6],"lamp."+str(int(row[10])),Transform3D(basis,at)*part.get_faces())
	log.close()
	raw.close()
	places.queue_free()
	lamps.queue_free()
	quit()
