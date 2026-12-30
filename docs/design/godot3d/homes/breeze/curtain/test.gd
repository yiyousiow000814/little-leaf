extends SceneTree

func _initialize():
	call_deferred("go")

func go():
	var street=preload("res://town/station/street.gd").new()
	root.add_child(street)
	street.build()
	var windows:Dictionary=street.curtains.windows
	print("windows ",windows.size())
	assert(windows.size()==96)
	assert(not street.curtain("17645",0,false))
	var curtain:MeshInstance3D=windows["17655/0"]
	var arrays=curtain.mesh.surface_get_arrays(0)
	var count:int=street.mesh("window_curtain").surface_get_array_len(0)
	var inner := 1.
	var panel_count:=0
	var ring_count:=0
	var sum:=0
	var rings:Dictionary={}
	var top:Dictionary={}
	for i in arrays[Mesh.ARRAY_VERTEX].size():
		var v:Vector3=arrays[Mesh.ARRAY_VERTEX][i]
		var uv:Vector2=arrays[Mesh.ARRAY_TEX_UV2][i]
		var flag:Vector2=arrays[Mesh.ARRAY_TEX_UV][i]
		if i<count:
			inner=minf(inner,absf(v.x+uv.y))
			panel_count+=1
			assert(flag.x>=0.)
			if absf(v.x+uv.y)<.0005:sum+=1
			if v.y>1.499:
				assert(uv.x<.0001)
				top[uv.y]=v
			assert(v.z-.07>-.4)
		else:
			assert(uv.x==0.)
			assert(flag.x<0.)
			if uv.y!=0.:
				ring_count+=1
				rings[uv.y]=v
	assert(rings.size()==14)
	for shift in rings:
		var contact:=false
		for cloth_shift in top:
			if absf(shift-cloth_shift)<.0001 and absf(top[cloth_shift].z+.285)<.005:
				contact=true
		assert(contact)
	print("ring contacts ",rings.size())
	print("fabric ",panel_count," seam ",inner," contact points ",sum," ring vertices ",ring_count," origin ",curtain.global_position)
	assert(sum==24 and ring_count>0)
	assert(street.curtain("17655",0,true))
	assert(street.shared.size()>0 and not street.shared.has("panel:17655/0"))
	assert(street.curtain("17655",0,false))
	assert(street.window_open("17655",0,true))
	for i in 31:await process_frame
	var m:ShaderMaterial=curtain.material_override
	var mid:float=m.get_shader_parameter("gathered")
	print("half ",mid," vent ",m.get_shader_parameter("vent"))
	assert(mid>.42 and mid<.58 and m.get_shader_parameter("vent")==1.)
	assert(windows["17655/1"].material_override==street.shared["cloth"])
	for i in 33:await process_frame
	assert(m.get_shader_parameter("gathered")==0.)
	assert(street.curtain("17655",0,true))
	assert(street.window_open("17655",0,false))
	for i in 64:await process_frame
	assert(curtain.material_override==street.shared["cloth"])
	print("PASS")
	quit()
