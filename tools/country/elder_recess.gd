extends SceneTree
## Bake the supplied close meshes offline. No vertex processing while streaming.
func _initialize():
	var folder = OS.get_cmdline_user_args()[0]
	var names = DirAccess.get_files_at(folder)
	for key in names:
		if not key.ends_with(".cut"):continue
		var path = "res://town/elder_near/meshes/"+key.get_basename()+".res"
		var source:ArrayMesh = load(path)
		var result = ArrayMesh.new()
		var f = FileAccess.open(folder+"/"+key,FileAccess.READ)
		var n = f.get_32()
		var m = f.get_32()
		var count = f.get_32()
		var old = f.get_32()
		var add = f.get_32()
		var pairs = f.get_buffer(8*count).to_int32_array()
		var ids = f.get_buffer(4*old).to_int32_array()
		var patch = f.get_buffer(12*add).to_int32_array()
		var points = f.get_buffer(12*(n+count)).to_vector3_array()
		assert(f.get_position()==f.get_length())
		f.close()
		var done=false
		for s in source.get_surface_count():
			var arr=source.surface_get_arrays(s)
			var part=source.surface_get_name(s)
			if part=="ElderBough":
				assert(not done and arr[Mesh.ARRAY_VERTEX].size()==n and arr[Mesh.ARRAY_INDEX].size()==3*m)
				done=true
				var before:PackedVector3Array=arr[Mesh.ARRAY_VERTEX]
				var ix:PackedInt32Array=arr[Mesh.ARRAY_INDEX]
				var merged=PackedInt32Array()
				var head=0
				for face in ids:
					if face>head:merged.append_array(ix.slice(3*head,3*face))
					head=face+1
				if head<m:merged.append_array(ix.slice(3*head))
				merged.append_array(patch)
				for j in n:
					if before[j].distance_squared_to(points[j])<.0000005:points[j]=before[j]
				for attr in [Mesh.ARRAY_COLOR,Mesh.ARRAY_TEX_UV,Mesh.ARRAY_TEX_UV2,Mesh.ARRAY_NORMAL]:
					var data=arr[attr]
					if data==null:continue
					data.resize(n+count)
					for j in count:data[n+j]=data[pairs[2*j]].lerp(data[pairs[2*j+1]],.5)
					arr[attr]=data
				if arr[Mesh.ARRAY_TANGENT]!=null:
					var tangent:PackedFloat32Array=arr[Mesh.ARRAY_TANGENT]
					tangent.resize(4*(n+count))
					for j in count:
						for k in 4:tangent[(n+j)*4+k]=tangent[4*pairs[2*j]+k]
					arr[Mesh.ARRAY_TANGENT]=tangent
				var normals:PackedVector3Array=arr[Mesh.ARRAY_NORMAL]
				var smooth=PackedVector3Array()
				smooth.resize(n+count)
				for i in range(0,patch.size(),3):
					var a=patch[i]
					var b=patch[i+1]
					var c=patch[i+2]
					var normal=(points[c]-points[a]).cross(points[b]-points[a]).normalized()
					if normal.dot(normals[a])<0:normal=-normal
					smooth[a]+=normal
					smooth[b]+=normal
					smooth[c]+=normal
				for j in n+count:
					if smooth[j].length_squared()<.00001:continue
					if j<n and before[j]==points[j]:continue
					normals[j]=normals[j].lerp(smooth[j].normalized(),.8).normalized()
				arr[Mesh.ARRAY_NORMAL]=normals
				arr[Mesh.ARRAY_VERTEX]=points
				arr[Mesh.ARRAY_INDEX]=merged
			result.add_surface_from_arrays(source.surface_get_primitive_type(s),arr)
			result.surface_set_name(s,part)
			result.surface_set_material(s,source.surface_get_material(s))
		assert(done)
		var error=ResourceSaver.save(result,folder+"/"+key.get_basename()+".res",ResourceSaver.FLAG_COMPRESS)
		assert(error==OK)
		print(key, " +",count)
	quit()
