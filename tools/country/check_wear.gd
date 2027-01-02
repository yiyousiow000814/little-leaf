extends SceneTree
func _initialize():
	check.call_deferred()

func check():
	var subject=preload("res://terrain/places/wear.gd").new()
	var layer=preload("res://terrain/places/main.gd").new()
	root.add_child(layer)
	var refs={}
	var atlas=FileAccess.open(layer.ATLAS,FileAccess.READ)
	for cell in layer.cells:
		if cell[1]==3:continue
		atlas.seek(cell[2]+cell[3])
		var batch=atlas.get_buffer(16*cell[4]).to_int32_array()
		for i in range(0,batch.size(),4):
			var path=layer.paths[batch[i]][0]
			if subject.changes.has(path) or subject.border.has(path):
				refs[path+"#"+str(batch[i+1])]=batch.slice(i,i+4)
	var seen={}
	var matched=0
	var total=0
	for path in subject.changes:
		var source=FileAccess.open("res://"+path,FileAccess.READ)
		var idx=-1
		for j in layer.paths.size():
			if layer.paths[j][0]==path:idx=j
		assert(idx>=0)
		for at in subject.changes[path]:
			var row=subject.changes[path][at]
			source.seek(at)
			var raw=[layer.block(source),layer.block(source),layer.block(source)]
			var old=raw.duplicate()
			var got=subject.patch(path,at,raw)
			assert(got[0]!=old[0])
			var frames=int(row[1]-row[3]+row[5])
			assert(got[0].size()==36*frames and got[1].size()==36*frames and got[2].size()==48*frames)
			for k in 3:
				var step=36 if k!=2 else 48
				var start=int(row[2])*step
				assert(old[k].slice(0,start)==got[k].slice(0,start))
				assert(old[k].slice(start+int(row[3])*step)==got[k].slice(start+int(row[5])*step))
			var saved=subject.preview("res://"+path,at,old[0].to_vector3_array(),old[1].to_vector3_array(),old[2].to_color_array())
			assert(saved[0]==got[0].to_vector3_array())
			assert(saved[1]==got[1].to_vector3_array())
			assert(saved[2]==got[2].to_color_array())
			var r=refs[path+"#"+str(at)]
			var meshes=layer.detailed(PackedInt32Array(r),{})
			assert(meshes.size()==1)
			var game_v=meshes[0][0][Mesh.ARRAY_VERTEX]
			var v0=int(row[2])*3
			var j=game_v.find(saved[0][v0])
			assert(j>=0 and game_v.slice(j,j+int(row[5])*3)==saved[0].slice(v0,v0+int(row[5])*3),path)
			if path.contains("traffic"):
				var catalog=layer.village_wear.changes
				layer.village_wear.changes={}
				var without=layer.detailed(PackedInt32Array(r),{})[0][0][Mesh.ARRAY_VERTEX]
				layer.village_wear.changes=catalog
				assert(without.slice(0,j)==game_v.slice(0,j),path)
				assert(without.slice(j+int(row[3])*3)==game_v.slice(j+int(row[5])*3),path)
			seen[row[7]]=true
			matched+=1
			total+=int(row[5])
	assert(matched==108 and seen.size()==43)
	var dropped=0
	for path in subject.border:
		for at in subject.border[path]:
			var span=subject.border[path][at]
			var record=refs[path+"#"+at]
			var backup=layer.village_wear.border
			layer.village_wear.border={}
			var before=layer.detailed(record,{})[0][0][Mesh.ARRAY_VERTEX]
			layer.village_wear.border=backup
			var updated=layer.detailed(record,{})
			if span[1]==span[3]:
				assert(updated.size()==0)
			else:
				var new=updated[0][0][Mesh.ARRAY_VERTEX]
				assert(new==before.slice(0,int(span[2])*3)+before.slice(int(span[2]+span[3])*3),path)
			dropped+=1
	assert(dropped==30)
	print("Border corrections ",dropped)
	print("Wear ",seen.size()," individual IDs, ",matched," mesh records, ",total," new triangles")
	assert(load("res://town/district.gd").can_instantiate())
	layer.queue_free()
	await process_frame
	quit()
