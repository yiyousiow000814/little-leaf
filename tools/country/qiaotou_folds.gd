extends SceneTree
func _initialize():
	var source=preload("res://terrain/rooms/decor/mai.gd").new("qiaotou")
	var table:Dictionary={}
	var data:=PackedByteArray()
	for plan in source.manifest.plans.values():
		for p in plan.rails:
			var key:=Vector3(p[4],p[5]-.015,float(p[8]))
			if table.has(key):continue
			var a=source._pleats(p[4],p[5]-.015,p[8]).surface_get_arrays(0)
			var raw:=var_to_bytes(a)
			var compressed:=raw.compress(FileAccess.COMPRESSION_DEFLATE)
			table[key]=[data.size(),compressed.size(),raw.size()]
			data.append_array(compressed)
	var out=FileAccess.open("res://terrain/rooms/decor/qiaotou_folds.bin",FileAccess.WRITE)
	out.store_var(table)
	out.store_buffer(data)
	out.close()
	print(table.size()," variations ",data.size()," bytes")
	quit()
