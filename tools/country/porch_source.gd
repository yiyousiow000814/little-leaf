extends SceneTree
## Export only the requested owned source records, after authored edits and before batching.
var stream: FileAccess

func _initialize():
	call_deferred("run")

func capture(path: String, offset: int, geo: Array, edges: Array):
	stream.store_pascal_string(path)
	stream.store_32(offset)
	for data in [geo, edges]:
		stream.store_32(data.size())
		for k in data:
			stream.store_32(k.size())
			stream.store_buffer(k)

func run():
	var dir=OS.get_environment("CAFE_OUT")
	var queue=JSON.parse_string(FileAccess.get_file_as_string(dir+"/owners.json"))
	var world=preload("res://terrain/world.tscn").instantiate()
	world.manual=true
	root.add_child(world)
	world.set_process(false)
	var places=world.get_node("places")
	var files={}
	places.record_entries=capture
	for slug in queue:
		var todo=queue[slug]
		var records=PackedInt32Array()
		for i in places.paths.size():
			var source=places.paths[i][0]
			if not todo.has(source):continue
			for offset in todo[source]:
				records.append_array(PackedInt32Array([i,int(offset),0,0]))
		stream=FileAccess.open(dir+"/"+slug+".raw",FileAccess.WRITE)
		for start in range(0,records.size(),128):
			places.detailed(records.slice(start,start+128),files)
		stream.close()
		var room=preload("res://terrain/rooms/main.gd").District.new()
		room.capture_source=true
		room.setup(world,slug)
		stream=FileAccess.open(dir+"/"+slug+".rooms",FileAccess.WRITE)
		for plan in room.index:
			if not todo.ids.has(plan[0]):continue
			var payload=room._payload(plan)
			stream.store_pascal_string(JSON.stringify(plan))
			stream.store_32(payload.size())
			stream.store_buffer(payload)
		stream.close()
		print("Captured ",slug," ",records.size()/4)
	world.queue_free()
	await process_frame
	quit()
