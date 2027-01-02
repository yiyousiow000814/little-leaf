extends SceneTree
# 两个接不上的地方：库房的木柱离梁差 20 厘米，茶亭二楼的梁离大梁差 15 厘米。只把头伸长，别的不动
func fix(f: String, move: Callable) -> void:
	var m: ArrayMesh = load(f); var o := ArrayMesh.new(); o.resource_name = m.resource_name
	for i in m.get_surface_count():
		var s := m.surface_get_arrays(i); var lod := {}
		for l in RenderingServer.mesh_get_surface(m.get_rid(), i).get("lods", []):
			var b: PackedByteArray = l["index_data"]; var ix := PackedInt32Array()
			for k in b.size() / 2: ix.append(b.decode_u16(k * 2))
			lod[l["edge_length"]] = ix
		for k in s[0].size(): s[0][k] = move.call(s[0][k])
		o.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, s, [], lod, m.surface_get_format(i) & Mesh.ARRAY_FLAG_COMPRESS_ATTRIBUTES); o.surface_set_material(i, m.surface_get_material(i)); o.surface_set_name(i, m.surface_get_name(i))
	print(f.get_file(), m.get_aabb(), o.get_aabb()); ResourceSaver.save(o, f, ResourceSaver.FLAG_COMPRESS)
func _init() -> void:
	for f in DirAccess.get_files_at("res://rooms/shared/mesh"):
		if f.begins_with("木柱_库房") and f.ends_with(".res"): fix("res://rooms/shared/mesh/" + f, func(v): return v + Vector3(0, .20 if v.y > 1.0 else 0.0, 0))
	fix("res://rooms/qiaotou_2012/mesh/梁_4_55.res", func(v): return v + Vector3(signf(v.x) * .16 if absf(v.x) > 2.2 else 0.0, 0, 0))
	quit()
