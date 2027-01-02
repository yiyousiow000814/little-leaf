extends SceneTree
## Run with Godot --path game --script ../tools/country/mai_turf.gd.
## Only the original exterior grass surfaces may receive instances.
func _initialize():
	run.call_deferred()

func run():
	var yard=load("res://maiqiu_houses/yard/yard_11090.tscn").instantiate()
	preload("res://terrain/places/mai_stone.gd").fit_verge(yard)
	root.add_child(yard)
	var source:MultiMeshInstance3D=yard.get_node("grass")
	var rng:=RandomNumberGenerator.new()
	rng.seed=11090
	var roots:=PackedVector3Array()
	for part in yard.get_node("pieces").find_children("*","MeshInstance3D",true,false):
		for surface in part.mesh.get_surface_count():
			var paint=part.mesh.surface_get_material(surface)
			if paint==null or paint.resource_name!="外面_草":continue
			var arrays=part.mesh.surface_get_arrays(surface)
			var points:PackedVector3Array=source.global_transform.affine_inverse()*part.global_transform*arrays[Mesh.ARRAY_VERTEX]
			var indices:PackedInt32Array=arrays[Mesh.ARRAY_INDEX]
			for j in range(0,indices.size(),3):
				var a:=points[indices[j]]
				var b:=points[indices[j+1]]-a
				var c:=points[indices[j+2]]-a
				var cross_product:=b.cross(c)
				if absf(cross_product.normalized().y)<.72:continue
				var count:=floori(absf(cross_product.y)*78.+rng.randf())
				for k in count:
					var p:=a+b.lerp(c,rng.randf())*sqrt(rng.randf())
					roots.append(p-Vector3.UP*.009)
	var original:=source.multimesh
	var result:=MultiMesh.new()
	result.transform_format=MultiMesh.TRANSFORM_3D
	result.use_colors=true
	result.mesh=original.mesh
	result.instance_count=roots.size()
	for j in roots.size():
		var i:=rng.randi_range(0,original.instance_count-1)
		var tr:=original.get_instance_transform(i)
		tr.origin=roots[j]
		result.set_instance_transform(j,tr)
		result.set_instance_color(j,original.get_instance_color(i))
	print("Original grass ",original.instance_count," / on exterior turf ",roots.size())
	if roots.size()<1000 or original.get_instance_transform(0)==Transform3D.IDENTITY:
		quit(1)
		return
	var err:=ResourceSaver.save(result,"res://terrain/places/mai_turf.res",ResourceSaver.FLAG_COMPRESS)
	yard.queue_free()
	quit(err)
