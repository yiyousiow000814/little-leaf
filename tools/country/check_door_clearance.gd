extends SceneTree
## B31. Load the affected pages through the live lamp/vehicle pipeline.
func _initialize():call_deferred("dump")

func dump():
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
	var pick=places.cars_fix.clearances.duplicate(true)
	var ids:={}
	var poles:={}
	var pages:=0
	for cell in places.cells:
		if cell[1]==3:continue
		atlas.seek(cell[2]+cell[3])
		var rows=atlas.get_buffer(16*cell[4]).to_int32_array()
		for j in range(0,rows.size(),4):
			var path=places.paths[rows[j]][0]
			var offset:=str(rows[j+1])
			if not pick.has(path) or not pick[path].has(offset):continue
			for span in pick[path][offset][1]:
				ids[span[6]]=true
				if span[2]>0 or span[6]=="2726":
					poles[span[6]]=poles.get(span[6],0)+int(span[1]-span[0]-span[2])
			places.detailed(rows.slice(j,j+4),files)
			pages+=1
			pick[path].erase(offset)
			if pick[path].is_empty():pick.erase(path)
	print("B31 pages ",pages," addresses ",ids.size()," poles ",poles.size()," missing ",pick.keys())
	var ok=pick.is_empty() and ids.size()==168 and poles.size()==21
	for id in poles:
		if poles[id]!=(165 if id=="11285" else (32 if id=="2726" else 46)):ok=false
	world.queue_free()
	for i in 4:await process_frame
	quit(0 if ok else 1)
