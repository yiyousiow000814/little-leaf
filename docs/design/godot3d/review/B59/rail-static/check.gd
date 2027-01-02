extends SceneTree
func _initialize():
	for name in ["track_w5","track_w4"]:
		var path="res://terrain/stations/sea/mesh/"+name+".res"
		var mesh=load(path)
		if mesh==null:
			print("MISSING ",path)
			quit(1)
			return
		print(name," SURFACES ",mesh.get_surface_count()," AABB ",mesh.get_aabb())
		for n in mesh.get_surface_count():
			var a=mesh.surface_get_arrays(n)
			var m=mesh.surface_get_material(n)
			var v:PackedVector3Array=a[Mesh.ARRAY_VERTEX]
			var idx:PackedInt32Array=a[Mesh.ARRAY_INDEX]
			var file=FileAccess.open("res://"+name+"_"+str(n)+".bin",FileAccess.WRITE)
			file.store_32(v.size())
			file.store_32(idx.size())
			file.store_buffer(v.to_byte_array())
			file.store_buffer(idx.to_byte_array())
			file.close()
			print("SURFACE ",n," MAT ",m.resource_name if m else "", " VERT ",v.size()," IND ",idx.size())
	quit()
