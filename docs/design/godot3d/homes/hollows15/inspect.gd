extends SceneTree
func _initialize():
	call_deferred("inspect")

func inspect():
	var stage=Node3D.new()
	root.add_child(stage)
	var lens=Camera3D.new()
	stage.add_child(lens)
	lens.fov=48
	var light=DirectionalLight3D.new()
	stage.add_child(light)
	light.rotation_degrees=Vector3(-34.,153.,0.)
	light.shadow_enabled=true
	light.directional_shadow_max_distance=26
	var env=Environment.new()
	env.background_mode=Environment.BG_COLOR
	env.background_color=Color("a1bcbc")
	env.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color=Color("fffbeb")
	env.ambient_light_energy=.48
	lens.environment=env
	var mat=StandardMaterial3D.new()
	mat.cull_mode=BaseMaterial3D.CULL_DISABLED
	mat.vertex_color_use_as_albedo=true
	mat.vertex_color_is_srgb=true
	var fp=FileAccess.open("res://terrain/elder/hollows.bin",FileAccess.READ)
	while fp.get_position()<fp.get_length():
		fp.seek(fp.get_position()+24)
		var n=fp.get_32()
		fp.get_32()
		fp.get_32()
		var size=fp.get_32()
		var data=fp.get_buffer(fp.get_32()).decompress(size,FileAccess.COMPRESSION_DEFLATE)
		var arrays=[]
		arrays.resize(Mesh.ARRAY_MAX)
		var pos=data.slice(0,n*12).to_vector3_array()
		var colors=data.slice(n*12,n*28).to_color_array()
		var indices=data.slice(n*28).to_int32_array()
		var st=SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		st.set_smooth_group(-1)
		for i in indices:
			var c=colors[i]
			c.a=1
			st.set_color(c)
			st.add_vertex(pos[i])
		st.generate_normals()
		var view=MeshInstance3D.new()
		view.mesh=st.commit()
		view.material_override=mat
		stage.add_child(view)
	for shot in [[1001,2947.87,434.33,3728.87,.3291,.9443,1.63,7.5],[1009,3019.57,454.1,4040.09,-.1245,-.9922,3.2,11.8],[1211,3080.17,355.21,4020.83,-.4993,-.8664,1.54,6.]]:
		var pos=Vector3(shot[1],shot[2]+shot[6],shot[3])
		var front=Vector3(shot[4],0,shot[5])
		lens.look_at_from_position(pos-front*shot[7]+front.cross(Vector3.UP)*1.6+Vector3.UP*.45,pos)
		for i in 10:await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_jpg(OS.get_environment("CAFE_OUT")+"/"+str(shot[0])+".jpg",.95)
	stage.queue_free()
	await process_frame
	quit()
