extends SceneTree
# .raw 做成 Godot 网格:一块一个文件,每种材质一个面,名字就是材质
func _initialize():
	var a=OS.get_cmdline_user_args();var k=int(a[0]);var n=int(a[1]);var i=0;var kb=0
	for f in DirAccess.get_files_at("/tmp/zj/pack"):
		if not f.ends_with(".raw"):continue
		i+=1
		if i%n!=k:continue
		var fa=FileAccess.open("/tmp/zj/pack/"+f,FileAccess.READ);var am=ArrayMesh.new()
		for s in fa.get_32():
			var key=fa.get_buffer(fa.get_32()).get_string_from_utf8();var m=fa.get_32();var t=fa.get_32();var r=[];r.resize(Mesh.ARRAY_MAX)
			r[0]=fa.get_buffer(m*12).to_vector3_array();r[1]=fa.get_buffer(m*12).to_vector3_array();r[Mesh.ARRAY_COLOR]=fa.get_buffer(m*16).to_color_array();r[Mesh.ARRAY_TEX_UV]=fa.get_buffer(m*8).to_vector2_array();r[Mesh.ARRAY_INDEX]=fa.get_buffer(t*4).to_int32_array()
			am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,r,[],{},Mesh.ARRAY_FLAG_COMPRESS_ATTRIBUTES);am.surface_set_name(am.get_surface_count()-1,key)
		var o="/tmp/zj/out5/meshes/"+f.get_basename()+".res";ResourceSaver.save(am,o,ResourceSaver.FLAG_COMPRESS);kb+=FileAccess.get_file_as_bytes(o).size()/1024
	print("KB ",kb);quit()
