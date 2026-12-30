extends SceneTree

func _initialize():
	call_deferred("check")

# Extract the ordered triangle corners after discarding *only* exact
# zero-area faces already present in the source's integer grid.
func drawn(mesh:Mesh, a:Array, window:Vector4i) -> PackedInt32Array:
	var raw:PackedByteArray=RenderingServer.mesh_get_surface(mesh.get_rid(),0).vertex_data
	var ids:PackedInt32Array=a[Mesh.ARRAY_INDEX]
	var selected:=PackedInt32Array()
	for i in range(0,ids.size(),3):
		var x:=ids[i]
		if not ((x>=window.x and x<window.y) or (x>=window.z and x<window.w)):continue
		var y:=ids[i+1]
		var z:=ids[i+2]
		for j in [y,z]:
			assert((j>=window.x and j<window.y) or (j>=window.z and j<window.w))
		var p:=xyz(raw,x)
		var u:=xyz(raw,y)-p
		var v:=xyz(raw,z)-p
		if u.x*v.y==u.y*v.x and u.x*v.z==u.z*v.x and u.y*v.z==u.z*v.y:continue
		selected.append(x)
		selected.append(y)
		selected.append(z)
	return selected

func xyz(bytes:PackedByteArray,id:int) -> Vector3i:
	return Vector3i(bytes.decode_u16(8*id),bytes.decode_u16(8*id+2),bytes.decode_u16(8*id+4))

func check():
	var street=preload("res://town/station/street.gd").new()
	root.add_child(street)
	street.build()
	var profiles=street.profiles
	var quality=root.get_node("Quality")
	assert(profiles.items.size()==27)
	var n=0
	var l=0
	var steps=0
	var moving=0
	for entry in profiles.items:
		var wall:MeshInstance3D=entry[0]
		var near:Mesh=entry[1]
		var far:Mesh=entry[2]
		n+=near.surface_get_array_index_len(0)
		l+=far.surface_get_array_index_len(0)
		assert(far.get_aabb().is_equal_approx(near.get_aabb()))
		assert(far.surface_get_array_index_len(0)<near.surface_get_array_index_len(0))
		var b=near.get_aabb()
		var volume:Shape3D=wall.get_child(0).get_child(0).shape
		assert(volume is ConcavePolygonShape3D)
		for preset in ["low","medium","high","best"]:
			quality.use_preset(preset,false)
			for d in [0.,22.5,25.,27.5,40.,27.5,25.,22.5,0.]:
				var pos=wall.to_global(Vector3(0.,1.7,b.end.z+quality.reach("scenery",d)))
				profiles.tick(pos,quality)
				assert(wall.mesh==(far if d==40. else near))
				assert(entry[6]==(2 if d==40. else (1 if d>0. else 0)))
				if entry[6]==1:
					var amount=entry[4].get_shader_parameter("fold")
					assert(absf(amount-smoothstep(20.,30.,d))<.001)
				assert(wall.material_override==entry[entry[6]+3])
				assert(wall.cast_shadow==GeometryInstance3D.SHADOW_CASTING_SETTING_ON)
				assert(wall.get_child(0).get_child(0).shape==volume)
				steps+=1
		var source=near.surface_get_arrays(0)
		var arrays=far.surface_get_arrays(0)
		assert(arrays[0].size()>0)
		assert(arrays[12].size()==far.surface_get_array_index_len(0))
		var p:Vector4i=entry[3].get_shader_parameter("pendant")
		var q:Vector4i=entry[5].get_shader_parameter("pendant")
		assert(p==entry[4].get_shader_parameter("pendant"))
		var before=drawn(near,source,p)
		var after=drawn(far,arrays,q)
		assert(before.size()==after.size() and before.size()>0)
		moving+=before.size()
		for index in before.size():
			var x=before[index]
			var y=after[index]
			for kind in [0,1,3,4,5]:assert(source[kind][x]==arrays[kind][y])
			for j in 4:assert(source[2][x*4+j]==arrays[2][y*4+j])
	print("shops=",profiles.items.size()," full=",int(n/3.)," far=",int(l/3.)," states=",steps," moving_triangles=",int(moving/3.))
	quit()
