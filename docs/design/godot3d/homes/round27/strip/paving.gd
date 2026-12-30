extends SceneTree
# Dump the blocks drawn under the 27 storefronts in the same coordinate frame as street.gd.
func _initialize():
	var folder=OS.get_cmdline_user_args()[0]
	var d=JSON.parse_string(FileAccess.get_file_as_string("res://town/station/street.json"))
	for p in d["人行道"]:
		var r=p["往右"]
		var i=p["往屋里"]
		var o=p["原点"]
		var t=Transform3D(Basis(Vector3(r[0],0,r[1]).normalized(),Vector3.UP,-Vector3(i[0],0,i[1]).normalized()),Vector3(o[0],o[1],o[2]))
		for prefix in ["paving_","joint_","pavingfar_"]:
			var k=prefix+p["名"]
			var path="res://town/station/meshes/"+k+".res"
			if not ResourceLoader.exists(path):continue
			var mesh=load(path)
			var output=FileAccess.open(folder.path_join(k+".bin"),FileAccess.WRITE)
			for index in mesh.get_surface_count():
				var arrays=mesh.surface_get_arrays(index)
				var pts=t*arrays[Mesh.ARRAY_VERTEX]
				var cs=arrays[Mesh.ARRAY_COLOR]
				var ids=arrays[Mesh.ARRAY_INDEX]
				var count=pts.size() if ids==null else ids.size()
				var block=PackedFloat32Array()
				block.resize(count*6)
				for j in count:
					var n=j if ids==null else ids[j]
					var pos=pts[n]
					var c=cs[n]
					block[j*6]=pos.x
					block[j*6+1]=pos.y
					block[j*6+2]=pos.z
					block[j*6+3]=c.r
					block[j*6+4]=c.g
					block[j*6+5]=c.b
				output.store_buffer(block.to_byte_array())
			output.close()
	quit()
