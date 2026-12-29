extends SceneTree

const Traces = preload("res://town/traces.gd")

func _initialize():
	run.call_deferred()

func run():
	var traces = Traces.new()
	var areas = 0
	var count = 0
	var handles = 0
	var shifts = 0
	for f in DirAccess.get_files_at(Traces.DIR):
		if not f.ends_with(".json") or f == "marks.json":
			continue
		var slug = f.get_basename()
		traces._load_district(slug)
		if slug == "leaf":
			var records = JSON.parse_string(FileAccess.get_file_as_string(Traces.DIR+f))
			var omitted := 0
			var local := 0
			for id in records:
				if id in preload("res://terrain/rooms/decor/station.gd").STREET:
					omitted += records[id].size()
					local += 1
					assert(not traces.plans.has(id))
				else:
					assert(traces.plans[id] == records[id])
			assert(local == 12 and omitted == 33)
			print("Station Street: 12 shop IDs, 33 optional cues disabled")
		areas += 1
		for id in traces.plans:
			var house = Node3D.new()
			root.add_child(house)
			traces.place(house,slug,id)
			var doors = []
			var n = 0
			var adjustments = {}
			for shift in traces.mounts.get(slug,{}).get(id,[]):
				var index = int(shift[0])
				assert(traces.plans[id][index][0]==shift[1])
				assert(not adjustments.has(index))
				adjustments[index] = shift
				shifts += 1
			for i in traces.plans[id].size():
				var item = traces.plans[id][i]
				var k = item[0]
				if k.begins_with("Z/grip"):
					while doors.size()<=int(item[1]):
						var leaf = Node3D.new()
						house.add_child(leaf)
						doors.append(leaf)
					handles += 1
				else:
					var node = house.get_child(n)
					assert(node.mesh==traces.cache[k])
					var expected = Vector3(item[1],item[2],item[3])
					if adjustments.has(i):
						var correction = adjustments[i]
						expected += Vector3(-sin(item[4])*correction[2],correction[3],-cos(item[4])*correction[2])
						if correction.size()==6:
							expected += Vector3(correction[4],0,correction[5])
					assert(expected.distance_to(node.position)<.0001)
					n += 1
				count += 1
			traces.on_leaves(doors,slug,id)
			for d in doors:
				if d.get_child_count():
					var mark = d.get_child(0)
					var a = mark.global_position
					d.rotate_y(PI*.5)
					assert(a.distance_to(mark.global_position)>.3)
			house.free()
	assert(traces.cache.size()==traces.spans.size())
	print("Trace check: ",areas," areas, ",count," local details, ",handles," moving grips, ",shifts," adjustments, ",traces.cache.size()," meshes")
	quit()
