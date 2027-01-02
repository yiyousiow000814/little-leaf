extends SceneTree
# Read the original close meshes and preserve the per-surface vertex IDs.
func _initialize():
	var root_path := "res://town/elder_near/"
	var info: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(root_path+"near.json"))
	var folder=OS.get_cmdline_user_args()[0]
	var dump=FileAccess.open(folder+"/source.bin",FileAccess.WRITE)
	var log=FileAccess.open(folder+"/source.csv",FileAccess.WRITE)
	for chunk in info["块"]:
		if chunk["名"].begins_with("qiao"):continue
		var name_key=chunk["网格"][0]
		var mesh: ArrayMesh=load(root_path+"meshes/"+name_key+".res")
		for s in mesh.get_surface_count():
			if mesh.surface_get_name(s)!="ElderBough":continue
			var arr=mesh.surface_get_arrays(s)
			var v:PackedVector3Array=arr[Mesh.ARRAY_VERTEX]
			var idx:PackedInt32Array=arr[Mesh.ARRAY_INDEX]
			log.store_csv_line([name_key,str(dump.get_position()),str(v.size()),str(idx.size())])
			dump.store_buffer(v.to_byte_array())
			dump.store_buffer(idx.to_byte_array())
	print("Vertex and index bytes ",dump.get_position())
	log.close()
	dump.close()
	quit()
