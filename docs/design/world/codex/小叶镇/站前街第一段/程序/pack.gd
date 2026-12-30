extends SceneTree
# 把 .raw 做成 Godot 的网格：去重、压缩、自动做远处的简化版
func _initialize():
	var a=OS.get_cmdline_user_args();var k=int(a[0]);var n=int(a[1]);var i=0;var L=DirAccess.get_files_at("/tmp/k/pack");var rep=[]
	for f in L:
		if not f.ends_with(".raw"):continue
		i+=1
		if i%n!=k:continue
		var fa=FileAccess.open("/tmp/k/pack/"+f,FileAccess.READ);var m=fa.get_32();var r=[];r.resize(Mesh.ARRAY_MAX)
		r[0]=fa.get_buffer(m*12).to_vector3_array();r[1]=fa.get_buffer(m*12).to_vector3_array();r[Mesh.ARRAY_TEX_UV]=fa.get_buffer(m*8).to_vector2_array();r[Mesh.ARRAY_COLOR]=fa.get_buffer(m*16).to_color_array();r[Mesh.ARRAY_TEX_UV2]=fa.get_buffer(m*8).to_vector2_array()
		var st=SurfaceTool.new();st.create_from_arrays(r);st.index();var q=st.commit_to_arrays()
		var im=ImporterMesh.new();im.add_surface(Mesh.PRIMITIVE_TRIANGLES,q,[],{},null,f.get_basename(),0)
		var small=m<3000 or f.contains("paving") or f.contains("glass") or f.contains("steam") or f.ends_with("leaf.raw")
		if not small:im.generate_lods(40.,60.,[])
		var lod=[]
		for z in im.get_surface_lod_count(0):lod.append(im.get_surface_lod_indices(0,z).size()/3)
		var ld={}
		for z in im.get_surface_lod_count(0):ld[im.get_surface_lod_size(0,z)]=im.get_surface_lod_indices(0,z)
		var am=ArrayMesh.new();am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,im.get_surface_arrays(0),[],ld,Mesh.ARRAY_FLAG_COMPRESS_ATTRIBUTES if not f.contains("paving") and not f.contains("joint") else 0)
		am.resource_name=f.get_basename();var o="/tmp/pk/station/meshes/"+f.get_basename()+".res";ResourceSaver.save(am,o,ResourceSaver.FLAG_COMPRESS)
		print("网格 ",f.get_basename()," 三角 ",m/3," 顶点 ",(q[0] as PackedVector3Array).size()," 远处 ",lod," KB ",FileAccess.get_file_as_bytes(o).size()/1024)
	quit()
