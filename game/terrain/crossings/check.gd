extends SceneTree

func _initialize():
	call_deferred("test")

func test():
	var kit=load("res://terrain/crossings/main.gd").new()
	root.add_child(kit)
	assert(kit.index.crossings.size()==62)
	var gated:=0
	var bells:=0
	for name in kit.index.barriers:
		var gate=kit.index.barriers[name]
		var id=int(gate[0])
		var entry=kit.index.crossings[id]
		kit.focus(Vector3(entry[3],entry[8],entry[4]))
		assert(kit.arms.has(id))
		var pair=kit.arms[id]
		if pair.is_empty():
			bells+=1
			continue
		assert(pair.size()==2)
		gated+=1
		kit.set_train_approaching(id,true)
		kit._process(5.999)
		assert(pair[0][0].rotation.z>1.48)
		assert(pair[0][1][0].visible!=pair[0][1][1].visible)
		kit._process(1.5)
		assert(pair[0][0].rotation.z>.51 and pair[0][0].rotation.z<1.1)
		kit._process(1.7)
		assert(is_zero_approx(pair[1][0].rotation.z))
		kit.set_train_approaching(id,false)
		kit._process(3.2)
		assert(pair[1][0].rotation.z>1.48)
		await process_frame
	for k in kit.index.meshes:
		var species: String = k.trim_suffix("_1").trim_suffix("_2")
		var cards: bool = species in kit.WOODY and species not in ["palm","banana","bamboo_t"]
		var shape: ArrayMesh = kit.model(k)
		assert(shape.get_surface_count()==(2 if cards else 1), k)
		if cards:
			assert(shape.surface_get_arrays(1)[Mesh.ARRAY_CUSTOM0]!=null,k)
			assert(shape.surface_get_material(1).shader.resource_path=="res://look/leaf.gdshader",k)
	kit.focus(Vector3(27430.,39.,13320.))
	assert(kit.rotors.size()==13)
	var wheel=kit.rotors.keys().front()
	var old=wheel.transform
	kit._process(.5)
	assert(wheel.position.is_equal_approx(old.origin) and not wheel.basis.is_equal_approx(old.basis))
	kit.focus(Vector3.ZERO)
	assert(kit.rotors.is_empty())
	await process_frame
	assert(kit.arms.is_empty())
	print("CROSSINGS OK ",gated," gates, ",bells," bells, ",kit.index.meshes.size()," templates, ",kit.index.pages.size()," pages.")
	quit()
