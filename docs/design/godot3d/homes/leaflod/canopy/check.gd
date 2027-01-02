extends SceneTree
var bad:=0
func _initialize():
	run.call_deferred()

func check(ok:bool):
	if not ok:bad+=1

# Compare support planes across 26 azimuth/elevation samples per model. This
# is a geometric bound only, not an alpha, wind, light or pixel comparison.
func outline(mesh:Mesh)->PackedFloat32Array:
	var h:=PackedFloat32Array()
	var verts:PackedVector3Array=mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
	for x in [-1,0,1]:
		for y in [-1,0,1]:
			for z in [-1,0,1]:
				if x==0 and y==0 and z==0:continue
				var dir:=Vector3(x,y,z).normalized()
				var top:=-INF
				for v in verts:top=maxf(top,v.dot(dir))
				h.append(top)
	return h

func run():
	var street=preload("res://town/station/street.gd").new()
	root.add_child(street)
	street.plant(func(_x,_z):return 61.)
	var group=street.get_node("CanopyLOD")
	var quality=root.get_node("Quality")
	var trials:=0
	var variants:={}
	var trees:={}
	for item in group.pairs:
		var high:MeshInstance3D=item[0]
		var low:MeshInstance3D=item[1]
		var code=high.mesh.resource_path
		check(low.mesh.resource_path==code.replace(".res","_far.res"))
		check(high.global_transform==low.global_transform)
		check(high.cast_shadow==GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED and high.cast_shadow==low.cast_shadow)
		check(high.get_parent().has_node("tree_pit"))
		trees[high.get_parent()]=true
		if variants.has(code):continue
		var near_edges:=outline(high.mesh)
		var far_edges:=outline(low.mesh)
		var diff:=0.
		for i in near_edges.size():
			diff=maxf(diff,absf(near_edges[i]-far_edges[i]))
		check(diff<.24)
		variants[code]=[high.mesh.surface_get_array_index_len(0)/3,low.mesh.surface_get_array_index_len(0)/3,diff]
	check(group.pairs.size()==46 and trees.size()==23 and variants.size()==6)
	print("trees ",trees.size()," pairs ",group.pairs.size())
	for k in variants:print(k," ",variants[k])
	for preset in ["low","medium","high","best"]:
		quality.use_preset(preset,false)
		var start:float=quality.reach("scenery",group.START)
		var end:float=quality.reach("scenery",group.END)
		for item in group.pairs:
			var high:MeshInstance3D=item[0]
			var low:MeshInstance3D=item[1]
			var eye=high.global_position+Vector3.UP*3.4
			for i in range(0,241):
				var distance:float=lerpf(start-5.,end+5.,float(i)/240.)
				group.focus(eye+Vector3.RIGHT*distance,1.0)
				check(high.visible or low.visible)
				if distance<start-.002:
					check(high.visible and not low.visible and high.material_override==item[2])
				elif distance>end+.002:
					check(not high.visible and low.visible and low.material_override==item[2])
				elif distance>start+.002 and distance<end-.002:
					check(high.visible and low.visible)
					for node in [high,low]:
						var mat:ShaderMaterial=node.material_override
						check(mat.get_shader_parameter("reduced")==(node==low))
						check(mat.get_shader_parameter("limits").is_equal_approx(Vector2(start,end)))
						if node.mesh.resource_path.contains("leaf"):
							check(mat.get_shader_parameter("tex")==item[2].get_shader_parameter("tex"))
				trials+=1
		print(preset," range ",start," ",end," errors ",bad)
	# No camera motion while changing presets. Check both directions.
	var pair=group.pairs[0]
	var fixed=pair[0].global_position+Vector3.UP*3.4+Vector3.RIGHT*42.
	group.focus(fixed,1.)
	for label in ["low","best"]:
		quality.use_preset(label,false)
		var overlap=0
		for k in 40:
			group.focus(fixed,1./60.)
			check(pair[0].visible or pair[1].visible)
			if pair[0].visible and pair[1].visible:overlap+=1
		check(overlap>2)
		print("moving preset to ",label," overlap frames ",overlap)
	print("distance trials ",trials," failures ",bad)
	street.queue_free()
	await process_frame
	quit(1 if bad else 0)
