extends SceneTree
## Check the source surface order, winding, local coordinates and light extras
## against the actual GLBs in #740, independent of the Python bake.
func _initialize():
	run.call_deferred()

func run():
	var dir:String=OS.get_cmdline_user_args()[0]
	var m:=preload("res://terrain/petals/models.gd").new()
	var host:=Node3D.new()
	root.add_child(host)
	var worst:=0.
	print("DisplayServer=",DisplayServer.get_name()," custom data readback=",DisplayServer.get_name()!="headless")
	var names:=[m.LEAF_HIGH,m.LEAF_LOW,m.STAR_HIGH,m.STAR_LOW]
	assert(m._fixtures.size()==4 and m._sources.size()==4 and m._quads.size()==2)
	for key in names:
		var is_leaf:bool=key in [m.LEAF_HIGH,m.LEAF_LOW]
		for far_lod in [false,true]:
			var sub: String = "模型/远/" if far_lod else "模型/"
			var path:String=dir+"/"+sub+key+".glb"
			var bytes:=FileAccess.get_file_as_bytes(path)
			var data:Dictionary=JSON.parse_string(bytes.slice(20,20+bytes.decode_u32(12)).get_string_from_utf8())
			var expected:=[]
			for child in data.nodes:
				if child.name.begins_with("light_"):expected.append(child.extras)
			assert(expected==m.lights(key))
			var d:=GLTFDocument.new()
			var state:=GLTFState.new()
			assert(d.append_from_file(path,state)==OK)
			var scene:=d.generate_scene(state)
			var source:Mesh=scene.find_children("*","MeshInstance3D",true,false)[0].mesh
			var model:=m.mesh(key,far_lod)
			assert(source.get_surface_count()==model.get_surface_count())
			var triangles:=0
			for i in model.get_surface_count():
				var label:=model.surface_get_name(i)
				assert(source.surface_get_material(i).resource_name==label)
				var a:Array=state.get_meshes()[0].mesh.get_surface_arrays(i)
				var b:=model.surface_get_arrays(i)
				assert(source.surface_get_arrays(i)[Mesh.ARRAY_COLOR]==b[Mesh.ARRAY_COLOR])
				assert(a[Mesh.ARRAY_VERTEX]==b[Mesh.ARRAY_VERTEX])
				assert(a[Mesh.ARRAY_TEX_UV]==b[Mesh.ARRAY_TEX_UV])
				assert(a[Mesh.ARRAY_INDEX]==b[Mesh.ARRAY_INDEX])
				triangles+=b[Mesh.ARRAY_INDEX].size()/3
				for n in a[Mesh.ARRAY_NORMAL].size():
					var original:Vector3=a[Mesh.ARRAY_NORMAL][n]
					worst=maxf(worst,original.distance_to(b[Mesh.ARRAY_NORMAL][n]))
			scene.free()
			var poses:=[]
			var custom:=[]
			for i in 8:
				var t:=m.pose(Vector3(i*9.,0.,0.),TAU*i/8.)
				assert(t.basis.z.is_equal_approx(Vector3(cos(TAU*i/8.),0.,sin(TAU*i/8.))))
				poses.append(t)
				custom.append(Color(i/8.,1.,0.,1.))
			var group:=m.batch(host,key,poses,custom,far_lod)
			assert(group.multimesh.mesh==model and group.multimesh.instance_count==8)
			assert(group.get_child_count()==int(is_leaf))
			# Swapping the parent mesh must keep the halo and instance data intact.
			var halo=group.get_child(0) if is_leaf else null
			if halo!=null:
				var diameter:=2.75 if key==m.LEAF_HIGH else 2.2
				var size:Vector2=halo.multimesh.mesh.material.get_shader_parameter("size")
				assert(size.is_equal_approx(Vector2.ONE*diameter))
			var old=group.multimesh.mesh
			for replacement in [m.mesh(key,not far_lod),old]:
				group.multimesh.mesh=replacement
				assert(group.multimesh.instance_count==poses.size())
				if halo!=null:
					assert(group.get_child(0)==halo)
					assert(halo.multimesh.instance_count==poses.size())
			# The dummy renderer returns Color.BLACK and IDENTITY for every lookup.
			if DisplayServer.get_name()!="headless":
				for i in poses.size():
					assert(group.multimesh.get_instance_custom_data(i).is_equal_approx(custom[i]))
					if halo!=null:
						assert(halo.multimesh.get_instance_custom_data(i).is_equal_approx(custom[i]))
						var centre:Transform3D=halo.multimesh.get_instance_transform(i)
						assert(centre.origin.is_equal_approx(poses[i].translated_local(Vector3(0.,5.10 if key==m.LEAF_HIGH else 3.75,0.)).origin))
			group.hide()
			for c in group.get_children():assert(not c.is_visible_in_tree())
			group.show()
			for c in group.get_children():assert(c.is_visible_in_tree())
			print(key," far=",far_lod," triangles=",triangles," layers=",group.layers," lights=",expected)
	for day in [0.,.5,1.]:
		m.set_lit(day)
		for mat in m._materials.values():assert(mat.get_shader_parameter("manual_lit")==day)
	for e in [-1080.,0.,600.]:
		m.set_evening(e)
		for mat in m._materials.values():assert(mat.get_shader_parameter("evening")==e)
	print("max_normal_error=",worst)
	assert(worst<.001)
	host.free()
	print("passed")
	quit()
