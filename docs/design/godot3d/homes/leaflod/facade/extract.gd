extends SceneTree
# The source stores u16.xyz, two tangent bytes, four normal bytes and
# twelve bytes of attributes. Keep every surviving corner's original frame.
func _initialize():
	var target=OS.get_environment("FACADE_OUT")
	assert(not target.is_empty())
	var data=JSON.parse_string(FileAccess.get_file_as_string("res://town/station/street.json"))
	for h in data["房子"]:
		var id=str(int(h["编号"]))
		var m=load("res://town/station/meshes/"+id+"_front.res")
		var s=RenderingServer.mesh_get_surface(m.get_rid(),0)
		assert(s.vertex_count*12==s.vertex_data.size() and s.vertex_count*12==s.attribute_data.size())
		assert((s.format & Mesh.ARRAY_FLAG_COMPRESS_ATTRIBUTES)!=0)
		var f=FileAccess.open(target+"/"+id+".raw",FileAccess.WRITE)
		f.store_32(s.vertex_count)
		f.store_32(s.index_count)
		var b:AABB=s.aabb
		f.store_buffer(PackedVector3Array([b.position,b.size]).to_byte_array())
		f.store_64(s.format)
		f.store_buffer(PackedVector4Array([s.uv_scale]).to_byte_array())
		f.store_buffer(s.vertex_data)
		f.store_buffer(s.attribute_data)
		f.store_buffer(s.index_data)
		f.close()
	quit()
