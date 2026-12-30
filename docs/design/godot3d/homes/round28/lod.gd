extends SceneTree

func _initialize():run.call_deferred()

func run():
	var lamps=preload("res://terrain/places/world_lamps.gd").new()
	root.add_child(lamps)
	lamps.install()
	var geometry=lamps.geometry
	var checked:=0
	var styles:Dictionary=lamps.styles
	var transitions:=0
	for cell in geometry.cells:
		var selected=geometry.cells[cell].filter(func(item):return not item[5].is_empty())
		if selected.is_empty():continue
		geometry.create(cell)
		for row in geometry.street_models[cell]:
			var pt:Vector3=row[0]
			var inst:MultiMeshInstance3D=row[1]
			var pose:=inst.multimesh.get_instance_transform(0)
			assert((inst.global_transform*pose).origin.distance_to(pt)<.004)
			var near:Mesh=lamps.models.mesh(row[2],false)
			var far:Mesh=lamps.models.mesh(row[2],true)
			var now:bool=false
			var index:=0
			for distance in [40.,25.1,24.9,25.1,26.,26.9,27.1,26.9,25.1,24.9]:
				geometry.refine(pt+Vector3.RIGHT*distance)
				var expected:bool=index in [2,3,4,5,9]
				assert(inst.multimesh.mesh==(near if expected else far))
				assert(pose==inst.multimesh.get_instance_transform(0))
				if expected!=now:transitions+=1
				now=expected
				index+=1
			checked+=1
	assert(checked==styles.size() and transitions==3*checked)
	geometry.tick(Vector3(-500.,0.,-500.))
	assert(geometry.street_models.is_empty())
	print("Lamp transitions ",transitions," on ",checked," fixtures; unchanged pose; retired all cells")
	lamps.queue_free()
	await process_frame
	quit()
