extends SceneTree

func block(f: FileAccess) -> PackedByteArray:
	var raw := f.get_32()
	return f.get_buffer(f.get_32()).decompress(raw,FileAccess.COMPRESSION_DEFLATE)

func _init():
	var lane = preload("res://terrain/hand/lane.gd").new()
	lane.reserve([])
	var total := 0
	for source in lane.pages:
		var file := FileAccess.open("res://"+source,FileAccess.READ)
		for key in lane.pages[source]:
			file.seek(key)
			var original := [block(file),block(file),block(file)]
			if source=="terrain/places/junctions.bin":
				preload("res://terrain/places/mai_verges.gd").aprons(original)
			var rest := original.duplicate(true)
			var meshes := []
			lane.take(source,key,rest,meshes)
			var panel: Array = meshes[0][0]
			var ids: PackedInt32Array = lane.pages[source][key][1]
			total+=ids.size()
			assert(meshes.size()==1)
			assert(panel[Mesh.ARRAY_TEX_UV].size()==ids.size()*3)
			assert(panel[Mesh.ARRAY_TEX_UV2].size()==ids.size()*3)
			for channel in 3:
				var stride := 48 if channel==2 else 36
				var selected: PackedByteArray = panel[Mesh.ARRAY_COLOR if channel==2 else channel].to_byte_array()
				var restored := PackedByteArray()
				var cursor := 0
				for i in ids.size():
					var stop := (ids[i]-i)*stride
					assert(stop>=cursor)
					restored.append_array(rest[channel].slice(cursor,stop))
					restored.append_array(selected.slice(i*stride,(i+1)*stride))
					cursor=stop
				restored.append_array(rest[channel].slice(cursor))
				assert(original[channel]==restored)
			print(source,"/",key,"  ",ids.size()," triangles, lossless")
	assert(total==4653)
	print("PASS ",total)
	quit()
