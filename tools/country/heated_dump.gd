extends SceneTree
## Writes the finished street triangles around every crossing in CENTRES.
## godot --headless --path game -s ../tools/country/heated_dump.gd -- centres.json out.bin
func _initialize():
	run.call_deferred()

func run():
	var args := OS.get_cmdline_user_args()
	var spots = JSON.parse_string(FileAccess.get_file_as_string(args[0]))
	var out := FileAccess.open(args[1],FileAccess.WRITE)
	var world = load("res://terrain/world.tscn").instantiate()
	root.add_child(world)
	world.set_process(false)
	var places = world.get_node("places")
	places.set_process(false)
	# Take over from the street worker: it shares every lookup used below.
	places.lock.lock()
	places.finished = true
	places.work.clear()
	places.lock.unlock()
	places.wake.post()
	places.reader.wait_to_finish()
	places.heated.sources.clear()
	places.heated.beds.clear()
	var index := []
	var body := PackedByteArray()
	var here := []
	places.heated.record = func(source,offset,geometry):
		var xyz: PackedVector3Array = geometry[0].to_vector3_array()
		var normals: PackedVector3Array = geometry[1].to_vector3_array()
		var keep := PackedVector3Array()
		for k in range(0,xyz.size(),3):
			if normals[k].y < -.35:continue
			for s in here:
				if Vector2((xyz[k].x+xyz[k+1].x+xyz[k+2].x)/3.-s[0],(xyz[k].z+xyz[k+1].z+xyz[k+2].z)/3.-s[1]).length() < 11.:
					keep.append_array([xyz[k],xyz[k+1],xyz[k+2]])
					break
		if keep.size():
			index.append([source,offset,body.size(),keep.size()])
			body.append_array(keep.to_byte_array())
	var files := {}
	var atlas := FileAccess.open(places.ATLAS,FileAccess.READ)
	for i in places.cells.size():
		var cell = places.cells[i]
		if cell[1] == 3 or cell[1] == 0:continue
		here.assign(spots.filter(func(s):return cell[0].grow(11.).intersects(AABB(Vector3(s[0],cell[0].position.y,s[1]),Vector3(.01,cell[0].size.y,.01)))))
		if here.is_empty():continue
		atlas.seek(cell[2]+cell[3])
		places.detailed(atlas.get_buffer(16*cell[4]).to_int32_array(),files,places.FULL_BATCH)
	var head := JSON.stringify(index).to_utf8_buffer()
	out.store_32(head.size())
	out.store_buffer(head)
	out.store_buffer(body)
	out.close()
	print("HEATED dump ",spots.size()," crossings, ",index.size()," batches, ",body.size()," bytes")
	quit()
