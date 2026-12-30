extends SceneTree

func _initialize():
	call_deferred("run")

func run():
	var kit=preload("res://terrain/crossings/main.gd").new()
	root.add_child(kit)
	var lamp_meshes=[]
	for k in kit.STREET_LIGHTS:lamp_meshes.append(kit.model(k))
	var count=0
	var sections=0
	for key in kit.index.pages:
		var window=kit.index.pages[key]
		kit.pages.seek(int(window[0]))
		var data=JSON.parse_string(kit.pages.get_buffer(int(window[1])).get_string_from_utf8())
		var n=0
		for k in kit.STREET_LIGHTS:n+=data.get(k,[]).size()
		if n==0:continue
		count+=n
		sections+=1
		var control:Dictionary={}
		for enabled in [false,true]:
			kit.world_owns_lamps=enabled
			var actual=0
			var others:Dictionary={}
			for far in [false,true]:
				var node=kit.read_page(key,far)
				for batch in node.get_children():
					if not batch is MultiMeshInstance3D:continue
					var mm=batch.multimesh
					if mm.mesh in lamp_meshes:actual+=mm.instance_count
					else:others[mm.mesh]=mm.instance_count
				node.free()
			if enabled:
				assert(actual==0 and control==others,key)
			else:
				assert(actual==n,key)
				control=others
	assert(count==446)
	print("Crossings pages ",sections," model instances ",count," remaining legacy instances 0")
	kit.free()
	var lamp=preload("res://terrain/places/world_lamps.gd").new()
	root.add_child(lamp)
	lamp.install()
	var found=0
	for cell in lamp.geometry.cells.values():
		for record in cell:
			if record[0][6]!="outland":continue
			assert(record[2] and not int(record[0][10]) in [13694,13933])
			found+=1
	assert(found==416)
	print("Outland complete lamps ",found)
	lamp.queue_free()
	await process_frame
	quit()
