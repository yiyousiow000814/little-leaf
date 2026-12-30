extends SceneTree

## Compare both production roof paths, the atlas silhouette and the room origin.
const Hull=preload("res://terrain/places/station_levels.gd")
const Place=preload("res://terrain/places/main.gd")

func _initialize():
	var skin=preload("res://terrain/places/station_skin.gd").new()
	var finishes=preload("res://terrain/places/station_finish.gd").new()
	var detail=preload("res://terrain/places/station_detail.gd").new()
	var jambs=preload("res://terrain/places/jambs.gd").new()
	var grade=preload("res://terrain/terraces/grade.gd").new()
	var entries=preload("res://terrain/places/entries.gd").new()
	var outside=preload("res://terrain/places/entries.gd").new()
	outside.load_bank("res://terrain/places/station_outside.bin")
	var atlas:=FileAccess.open(Place.ATLAS,FileAccess.READ)
	var shell:=FileAccess.open("res://"+skin.SOURCE,FileAccess.READ)
	var rooms:=FileAccess.open("res://town/interior_data/leaf.bin",FileAccess.READ)
	var anchors:={}
	for r in JSON.parse_string(rooms.get_buffer(rooms.get_32()).get_string_from_utf8()):
		if skin.plans.has(r[0]):anchors[r[0]]=r[2]
	var scheduled:={}
	for row in JSON.parse_string(FileAccess.get_file_as_string("res://town/station/street.json"))["房子"]:
		scheduled[str(int(row["编号"]))]=row["地板海拔"]
	var covers:={}
	for id in skin.WEST:
		covers[id]=[[skin.WEST[id][3],3],[skin.WEST[id][1],1]]
	var table:=FileAccess.open("res://terrain/places/station_detail.bin",FileAccess.READ)
	var archive=JSON.parse_string(table.get_buffer(table.get_32()).get_string_from_utf8())[skin.SOURCE]
	for key in archive:
		if skin.owners.has(int(key)):
			var code=skin.owners[int(key)]
			var position=int(key)
			# station_detail uses the same source identity for each roof.
			var row=archive[key]
			if row[0] in ["Roofs","Stone"]:
				if not covers.has(code):covers[code]=[]
				covers[code].append([position,3 if row[0]=="Roofs" else 1])
	var lines:=PackedStringArray(["id,floor,near_roof,near_stone,near_peak,far_peak,peak_difference,shift,far_vertices"])
	for key in Hull.pages:
		var pos:=int(key)
		atlas.seek(pos)
		var raw:PackedByteArray=Place.block(atlas)
		var far_view:=Hull.distant(pos,raw,skin.plans).to_vector3_array()
		var untouched:=raw.to_vector3_array()
		for span in Hull.pages[key][1]:
			var id:String=span[0]
			assert(covers[id].size()==2)
			var peak:={}
			for record in covers[id]:
				var slot:int=record[1]
				var address:int=record[0]
				shell.seek(address)
				var geometry=[Place.block(shell),Place.block(shell),Place.block(shell)]
				var edges:=[]
				detail.fit_deck(skin.SOURCE,address,geometry)
				geometry=jambs.fit(skin.SOURCE,address,geometry,edges)
				preload("res://terrain/rooms/decor/linings.gd").fit(skin.SOURCE,address,geometry,edges)
				geometry=entries.patch(skin.SOURCE,address,geometry,{},slot)
				geometry=grade.patch(skin.SOURCE,address,geometry)
				var near_view:PackedVector3Array
				if id in skin.WEST:
					skin.west(skin.SOURCE,address,geometry,edges)
					near_view=geometry[0].to_vector3_array()
				else:
					if outside.banks.has(skin.SOURCE) and outside.banks[skin.SOURCE][3].has(address):
						geometry=outside.patch(skin.SOURCE,address,geometry,{},slot)
					geometry=detail.patch(skin.SOURCE,address,geometry)
					if not edges.is_empty():
						for channel in 3:geometry[channel].append_array(edges[channel])
						edges=[]
					var batch:=[]
					for i in 7:batch.append(PackedByteArray())
					var handled=skin.cut(batch,skin.SOURCE,address,geometry,edges,slot,finishes)
					assert(handled)
					near_view=batch[0].to_vector3_array()
				var top:=-INF
				for p in near_view:top=maxf(top,p.y)
				peak[slot]=top
			var near_top:=maxf(peak[1],peak[3])
			var far_top:=-INF
			var old_top:=-INF
			for i in range(int(span[1]),int(span[2])):
				far_top=maxf(far_top,far_view[i].y)
				old_top=maxf(old_top,untouched[i].y)
				untouched[i]=far_view[i]
			assert(absf(anchors[id]-scheduled[id])<.00001)
			assert(absf(far_top-old_top-skin.plans[id][2])<.00001)
			assert(absf(near_top-far_top)<.00001)
			lines.append("%s,%.4f,%.5f,%.5f,%.5f,%.5f,%.6f,%.4f,%d"%[id,anchors[id],peak[3],peak[1],near_top,far_top,absf(near_top-far_top),far_top-old_top,span[2]-span[1]])
		assert(untouched==far_view)
	assert(lines.size()==28)
	var result:=FileAccess.open(OS.get_environment("CAFE_OUT").path_join("peaks.csv"),FileAccess.WRITE)
	result.store_string("\n".join(lines)+"\n")
	result.close()
	print("Checked ",lines.size()-1," roof pairs and room origins")
	quit()
