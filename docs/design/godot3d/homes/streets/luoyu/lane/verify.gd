extends SceneTree

func block(f: FileAccess) -> PackedByteArray:
	var raw := f.get_32()
	return f.get_buffer(f.get_32()).decompress(raw,FileAccess.COMPRESSION_DEFLATE)

func _init():
	var lane = preload("res://terrain/hand/lane.gd").new()
	var materials := []
	var mai = preload("res://terrain/hand/lane.gd").new()
	mai.reserve(materials)
	lane.reserve(materials,materials[mai.slot])
	assert(lane.pages.keys()==["wheat/luoyu/village.bin"])
	assert(lane.slot!=mai.slot)
	var total := 0
	for source in lane.pages:
		var file := FileAccess.open("res://"+source,FileAccess.READ)
		for key in lane.pages[source]:
			file.seek(key)
			var original := [block(file),block(file),block(file)]
			assert(key in [2777932,3128365,3664013,4539853])
			var rest := original.duplicate(true)
			var meshes := []
			mai.take(source,key,rest,meshes)
			assert(meshes.is_empty())
			lane.take(source,key,rest,meshes)
			var panel: Array = meshes[0][0]
			var ids: PackedInt32Array = lane.pages[source][key][1]
			total+=ids.size()
			assert(meshes.size()==1)
			assert(panel[Mesh.ARRAY_TEX_UV].size()==ids.size()*3)
			assert(panel[Mesh.ARRAY_TEX_UV2].size()==ids.size()*3)
			for i in ids.size()*3:
				var uv: Vector2=panel[Mesh.ARRAY_TEX_UV][i]
				var info: Vector2=panel[Mesh.ARRAY_TEX_UV2][i]
				var pos: Vector3=panel[Mesh.ARRAY_VERTEX][i]
				assert(uv.is_finite() and info.is_finite())
				assert(info.y>=0. and info.y<=1.)
				assert(pos.x>6479. and pos.x<6580. and pos.z>7045. and pos.z<7129.)
				if key==2777932:
					assert(info.x==4.)
					assert(pos.x>6540. and pos.x<6557. and pos.z<7118.)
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
	assert(total==5222)
	print("PASS ",total)
	quit()
