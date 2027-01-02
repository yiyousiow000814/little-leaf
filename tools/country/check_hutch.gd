extends SceneTree
## Check the bamboo stove panel and the snow cabinet triangle sets in
## its local space. Centre rays use the same 72-degree lens as wall_motion.
func read_model(key: String) -> Array:
	var bank := preload("res://town/furnish.gd").new()
	bank._load_plan("bamboo" if key == "小铁炉_B@眠" else "snow")
	var entry: Array = bank.models[key]
	var variant := int(entry[7]) if entry.size()>7 else 0
	var path := "meshes%d.bin"%variant if variant else "meshes.bin"
	var payload := bank._read(FileAccess.open(bank.DIR+path,FileAccess.READ),entry)
	var a := []
	a.resize(Mesh.ARRAY_MAX)
	var n := payload.decode_u32(4)
	var m := payload.decode_u32(8)
	a[Mesh.ARRAY_VERTEX] = payload.slice(12,12+12*n).to_vector3_array()
	a[Mesh.ARRAY_NORMAL] = payload.slice(12+12*n,12+24*n).to_vector3_array()
	a[Mesh.ARRAY_TEX_UV2] = payload.slice(12+32*n,12+40*n).to_vector2_array()
	a[Mesh.ARRAY_INDEX] = payload.slice(12+40*n,12+40*n+4*m).to_int32_array()
	return a

func facets(data:Array,eye:Vector3,view:Vector3,u:int,v:int) -> Array:
	var basis := Basis.looking_at(view)
	var xy := Vector2(u+.5-960.,540.-v-.5)*tan(deg_to_rad(36.))/540.
	var ray := basis*Vector3(xy.x,xy.y,-1.)
	# 8138: local centre of the opening relative to the house front.
	var object := Transform3D(Basis(Vector3.UP,PI),Vector3(4.51,0.,-.5)).affine_inverse()
	var pos := object*eye
	var result := []
	var xyz:PackedVector3Array = data[Mesh.ARRAY_VERTEX]
	var indices:PackedInt32Array = data[Mesh.ARRAY_INDEX]
	for k in range(0,indices.size(),3):
		var hit=Geometry3D.ray_intersects_triangle(pos,object.basis*ray,xyz[indices[k]],xyz[indices[k+1]],xyz[indices[k+2]])
		if hit!=null:result.append([pos.distance_to(hit),k/3])
	result.sort_custom(func(a,b): return a[0]<b[0])
	assert(not result.is_empty())
	var same := []
	for pair in result:
		if pair[0]-result[0][0]<.00001:same.append(pair[1])
	same.sort()
	return same

func _initialize():
	for key in ["碗盘架_A@雪","碗盘架_B@雪"]:
		var raw:=read_model(key)
		var fit:=raw.duplicate()
		fit[Mesh.ARRAY_VERTEX]=raw[Mesh.ARRAY_VERTEX].duplicate()
		preload("res://town/furnish_detail.gd").fit_hutch(fit)
		var count:=0
		var initial:=AABB()
		var final:=AABB()
		for j in raw[Mesh.ARRAY_VERTEX].size():
			var a:Vector3=raw[Mesh.ARRAY_VERTEX][j]
			var b:Vector3=fit[Mesh.ARRAY_VERTEX][j]
			initial=initial.expand(a)
			final=final.expand(b)
			if a!=b:
				assert(j>=3892 and j<3988 and absf(a.y-b.y)<.0041)
				count+=1
		print(initial, " => ", final, " changed ", count)
		assert(initial.is_equal_approx(final) and count==96)
		assert(raw[Mesh.ARRAY_INDEX]==fit[Mesh.ARRAY_INDEX])
		for sample in [[Vector3(1.38,1.53,-1.72),Vector3(.84,0.,1.),660,530,[25,3782]],
						[Vector3(2.70,1.53,5.10),Vector3(-.22,.16,-1.),1330,669,[34,3768,3792]]]:
			var before:=facets(raw,sample[0],sample[1],sample[2],sample[3])
			var after:=facets(fit,sample[0],sample[1],sample[2],sample[3])
			print(key," ",sample[2],",",sample[3]," ",before," -> ",after," moved ",count)
			assert(before==sample[4] and after==[sample[4][0]])
	var stove := read_model("小铁炉_B@眠")
	var detail = preload("res://town/furnish_detail.gd")
	detail.prepare(stove,false)
	var at:=186*4
	print("Before ",stove[Mesh.ARRAY_CUSTOM0].slice(at,at+4)," material ",stove[Mesh.ARRAY_TEX_UV2][170])
	detail.fit_firebox(stove)
	print("After ",stove[Mesh.ARRAY_CUSTOM0].slice(at,at+4)," material ",stove[Mesh.ARRAY_TEX_UV2][170])
	for i in range(170,194):
		if i>=186 and i<190:
			assert(stove[Mesh.ARRAY_TEX_UV2][i].x==615.)
			assert(is_equal_approx(stove[Mesh.ARRAY_CUSTOM0][4*i+2],.31))
			assert(is_equal_approx(stove[Mesh.ARRAY_CUSTOM0][4*i+3],.22))
		else:
			assert(stove[Mesh.ARRAY_TEX_UV2][i].x==3967.)
	quit()
