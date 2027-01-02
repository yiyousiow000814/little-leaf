extends SceneTree
## Export the already realigned traffic, after all indexed cuts.
var fp: FileAccess
func _initialize():call_deferred("dump")

func record(path, offset, geometry):
	if geometry[0].is_empty():return
	fp.store_pascal_string(path)
	fp.store_32(offset)
	fp.store_32(geometry[0].size())
	fp.store_buffer(geometry[0])

func dump():
	var dir=OS.get_environment("SKYLINE_RAW")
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
	places.record_lamps=record
	for slug in places.districts:
		if slug in preload("res://terrain/entries/main.gd").VILLAGES or slug=="sylvan":continue
		fp=FileAccess.open(dir.path_join(slug+".poles"),FileAccess.WRITE)
		var region = places.districts[slug]
		for k in range(region[1],region[2]):
			var cell = places.cells[k]
			if cell[1] != 2:continue
			atlas.seek(cell[2] + cell[3])
			var rows = atlas.get_buffer(16 * cell[4]).to_int32_array()
			places.detailed(rows,files)
		fp.close()
		files.clear()
		print("DONE ",slug)
	places.record_lamps=Callable()
	world.queue_free()
	for i in 4:await process_frame
	quit()
