extends SceneTree

func block(f: FileAccess) -> PackedByteArray:
	var raw := f.get_32()
	return f.get_buffer(f.get_32()).decompress(raw,FileAccess.COMPRESSION_DEFLATE)

func eye_levels(vertices: PackedVector3Array):
	var dir: String = get_script().resource_path.get_base_dir()
	var poses: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(dir.path_join("poses.json")))
	for name in poses:
		var view: Array=poses[name]
		var origin:=Vector3(view[0],view[1],view[2])
		var near: float=INF
		for i in range(0,vertices.size(),3):
			var hit=Geometry3D.ray_intersects_triangle(origin,Vector3.DOWN,vertices[i],vertices[i+1],vertices[i+2])
			if hit!=null: near=minf(near,origin.y-hit.y)
		print(name," eye ",near)
		assert(absf(near-1.7)<.001)

func _init():
	var lane = preload("res://terrain/hand/lane.gd").new()
	var materials := []
	var mai = preload("res://terrain/hand/lane.gd").new()
	mai.reserve(materials)
	var lu = preload("res://terrain/hand/lane.gd").new()
	lu.reserve(materials,materials[mai.slot])
	lane.bind_surface(materials,"lane21.bin",preload("res://terrain/hand/bridge_lane.gdshader"),{
		"aggregate":materials[mai.slot].get_shader_parameter("aggregate"),
		"chips":materials[lu.slot].get_shader_parameter("chips")})
	var streets = preload("res://terrain/places/street_fix.gd").new()
	assert(lane.pages.keys()==["wheat/qiaotou/village.bin"])
	assert(lane.slot!=mai.slot)
	var total := 0
	for source in lane.pages:
		var file := FileAccess.open("res://"+source,FileAccess.READ)
		for key in lane.pages[source]:
			file.seek(key)
			var original := [block(file),block(file),block(file)]
			assert(key in [2421085,2799965,3562761])
			original=streets.patch(source,key,original)
			var rest := original.duplicate(true)
			var meshes := []
			mai.take(source,key,rest,meshes)
			lu.take(source,key,rest,meshes)
			assert(meshes.is_empty())
			lane.take(source,key,rest,meshes)
			var panel: Array = meshes[0][0]
			var ids: PackedInt32Array = lane.pages[source][key][1]
			total+=ids.size()
			assert(meshes.size()==1)
			if key==2799965:eye_levels(panel[Mesh.ARRAY_VERTEX])
			assert(panel[Mesh.ARRAY_TEX_UV].size()==ids.size()*3)
			assert(panel[Mesh.ARRAY_TEX_UV2].size()==ids.size()*3)
			for i in ids.size()*3:
				var uv: Vector2=panel[Mesh.ARRAY_TEX_UV][i]
				var info: Vector2=panel[Mesh.ARRAY_TEX_UV2][i]
				var pos: Vector3=panel[Mesh.ARRAY_VERTEX][i]
				assert(uv.is_finite() and info.is_finite())
				assert(info.y>=0. and info.y<=1.)
				assert(pos.x>7627. and pos.x<7695. and pos.z>4849. and pos.z<4967.)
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
	assert(total==5215)
	print("PASS ",total)
	quit()
