extends SceneTree
## Offline only. Use the same patches, removals and door pivots as the near renderer.
func _initialize():
	call_deferred("dump")

func emit(fp, item, transform: Transform3D):
	var data = item[0]
	var positions: PackedVector3Array = data[Mesh.ARRAY_VERTEX]
	if positions.is_empty():return
	if transform != Transform3D.IDENTITY:positions = transform * positions
	fp.store_32(item[1])
	fp.store_32(positions.size())
	fp.store_buffer(positions.to_byte_array())
	fp.store_buffer(data[Mesh.ARRAY_COLOR].to_byte_array())

func dump():
	var dir = OS.get_environment("SKYLINE_RAW")
	assert(dir.is_absolute_path())
	var world = preload("res://terrain/world.tscn").instantiate()
	world.manual = true
	root.add_child(world)
	var places = world.get_node("places")
	# Do not share mutable patch caches with the scene's streaming thread.
	places.lock.lock()
	places.finished = true
	places.lock.unlock()
	places.wake.post()
	places.reader.wait_to_finish()
	var atlas = FileAccess.open(places.ATLAS, FileAccess.READ)
	var files = {}
	for name_key in places.districts:
		if name_key == "shell" or name_key in preload("res://terrain/entries/main.gd").VILLAGES:continue
		var region = places.districts[name_key]
		var fp = FileAccess.open(dir.path_join(name_key+".raw"),FileAccess.WRITE)
		for k in range(region[1],region[2]):
			var cell = places.cells[k]
			if cell[1] != 0 or not cell[3]:continue
			atlas.seek(cell[2] + cell[3])
			var rows = atlas.get_buffer(16 * cell[4]).to_int32_array()
			fp.store_32(cell[2])
			for item in places.detailed(rows,files):
				match item.size():
					2:emit(fp,item,Transform3D.IDENTITY)
					3:
						for panel in item[1]:emit(fp,panel,places.entries.hinge_frame(item[0]))
					4:emit(fp,item,Transform3D(Basis.IDENTITY,item[3]))
					5: # Hand-built homes stay live.
						fp.store_32(0xffffffff)
						fp.store_32(0)
					1:pass # Branch tips are streamed separately.
			fp.store_32(0)
			fp.store_32(0)
		fp.close()
		print("DONE ",name_key)
		files.clear()
	world.queue_free()
	for i in 4:await process_frame
	quit()
