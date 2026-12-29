extends SceneTree
## godot --headless --path game --script res://terrain/rooms/check.gd
func _initialize():
	run.call_deferred()

func run():
	var data = JSON.parse_string(FileAccess.get_file_as_string("res://terrain/rooms/samples.json"))
	var rooms = load("res://terrain/rooms/main.gd").new()
	root.add_child(rooms)
	var camera := Camera3D.new()
	root.add_child(camera)
	assert(data.size() == 56 and rooms.zones.size()==56)
	assert(not rooms.zones.has("cape") and not rooms.zones.has("shell"))
	var total := 0
	var inspected := {}
	for row in data:
		var key: String = row[0]
		var id: String = row[1]
		var door := Vector3(row[2],row[3],row[4])
		var right := Vector3(row[5],0,row[6]).normalized()
		var inward := Vector3(right.z,0,-right.x)
		# One coarse stream event near the district. Cross the threshold
		# exclusively through the live camera, without a second focus call.
		camera.global_position = door-inward*37.+Vector3.UP*1.52
		rooms.focus(camera.global_position)
		assert(rooms.is_processing())
		camera.global_position = door+inward*1.2+Vector3.UP*1.52
		for i in 6:
			await process_frame
		assert(rooms.active.has(key),key)
		var district = rooms.active[key]
		assert(district.district == key and district.occupants.has(id),key+"/"+id)
		var house: Node3D = district.occupants[id]
		var home_id := house.get_instance_id()
		assert(house.global_position.distance_to(door)<.004)
		assert(house.global_basis.x.dot(right)>.99999)
		assert((-house.global_basis.z).dot(inward)>.99999)
		assert(house.get_child_count()>0 and district.furniture.region==key)
		assert(district.occupants.size()<=4)
		assert(district.index.size()<=district.plans.size())
		# Every footprint corner has a local candidate. Four corners plus
		# facade centre test signed orientation in both map coordinates.
		for i in district.plans.size():
			var p = district.plans[i]
			if float(i) in rooms.zones[key][10]:
				assert(key=="crane" and p[0]=="13732")
				continue
			for uv in [Vector2(p[15],p[16]), Vector2(p[15],p[18]), Vector2(p[17],p[16]), Vector2(p[17],p[18])]:
				var x: float = p[1]+uv.x*p[4]+uv.y*p[5]
				var z: float = p[3]+uv.x*p[5]-uv.y*p[4]
				var cell := Vector2i(floori(x/rooms.step),floori(z/rooms.step))
				var record = rooms.cells[key][cell]
				assert(float(i) in record[4])
		total += district.plans.size()-rooms.zones[key][10].size()
		inspected[key] = true
		# Explicitly leave the footprint while remaining in stream range.
		camera.global_position = door+Vector3.UP*350.
		await process_frame
		await process_frame
		assert(not is_instance_id_valid(home_id))
		rooms.focus(Vector3(-4000.,3000.,-4000.))
		await process_frame
		assert(rooms.active.is_empty() and rooms.cells.is_empty())
		assert(not rooms.is_processing() and rooms.get_child_count()==0)
		print("Verified ",key,"/",id)
	# Change districts without leaving through an empty area. House numbers
	# repeat across districts, and must never point at the previous dwelling.
	var seen_ids := {}
	var pair := []
	for row in data:
		if seen_ids.has(row[1]):
			pair = [seen_ids[row[1]],row]
			break
		seen_ids[row[1]] = row
	assert(pair.size()==2)
	var previous := 0
	for row in pair:
		camera.global_position = Vector3(row[2]+row[6],row[3]+1.52,row[4]-row[5])
		rooms.focus(camera.global_position)
		for i in 5:
			await process_frame
		if previous:
			assert(not is_instance_id_valid(previous))
		var house: Node3D = rooms.active[row[0]].occupants[row[1]]
		assert(house.global_position.distance_to(Vector3(row[2],row[3],row[4])) < .004)
		previous = house.get_instance_id()
	# Survey 13732 is indexed in two overlapping map extracts. Both
	# district grids are active here, but only one barn may be instantiated.
	camera.global_position = Vector3(26395.11,29.02,12510.70)
	rooms.focus(camera.global_position)
	for i in 6:
		await process_frame
	assert(rooms.cells.has("cedar") and rooms.cells.has("crane"))
	assert(rooms.active["cedar"].occupants.has("13732"))
	assert(not rooms.active.has("crane") or not rooms.active["crane"].occupants.has("13732"))
	previous = rooms.active["cedar"].occupants["13732"].get_instance_id()
	print("Verified ",inspected.size()," districts, ",total," footprints, unload and camera approach")
	rooms.queue_free()
	camera.queue_free()
	await process_frame
	assert(not is_instance_id_valid(previous))
	quit()
