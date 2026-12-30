extends SceneTree
# Run through bake.py. Produce one stream of the source mesh's exact faces.
func _initialize():
	var f=FileAccess.open(OS.get_environment("BOUGH_RAW"),FileAccess.WRITE)
	var pieces=JSON.parse_string(FileAccess.get_file_as_string("res://town/elder_near/near.json"))["块"]
	for p in pieces:
		var stem:String=p["网格"][0]
		if stem.is_empty():
			f.store_32(0)
			continue
		var m=load("res://town/elder_near/meshes/"+stem+".res")
		f.store_32(m.get_surface_count())
		for i in m.get_surface_count():
			var a=m.surface_get_arrays(i)
			var vertices:PackedVector3Array=a[Mesh.ARRAY_VERTEX]
			f.store_32(vertices.size())
			f.store_buffer(vertices.to_byte_array())
			if a[Mesh.ARRAY_INDEX]==null:
				f.store_32(0)
			else:
				var index:PackedInt32Array=a[Mesh.ARRAY_INDEX]
				f.store_32(index.size())
				f.store_buffer(index.to_byte_array())
	f.close()
	quit()
