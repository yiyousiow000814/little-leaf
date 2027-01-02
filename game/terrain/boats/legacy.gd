extends RefCounted
## Indexed once. Full detail and rural pages both use the map's original anchors.
var batches := {}
var rural: Dictionary

func _init():
	var data: Array = JSON.parse_string(FileAccess.get_file_as_string("res://terrain/boats/legacy.json"))
	for path in data[0]:
		var offsets := {}
		for address in data[0][path]:
			offsets[int(address)] = data[0][path][address]
		batches[path] = offsets
	# Transfer the existing flag, including cloth and finial, to the
	# updated ferry approach. The two sites share the stone quay datum.
	batches.get_or_add("town/oldcity/fixtures00.bin",{})[1164868] = [2717, []]
	# The first 24 iron and 105 timber faces in each berth batch
	# were the old hull anchors and static ropes. The berth hardware remains at the pier.
	var star:Dictionary=batches["town/star/streets00.bin"]
	star[26472865]=[120,[0,24]]
	star[26474248]=[24,[0,24]]
	star[27407203]=[525,[0,105]]
	star[27417901]=[105,[0,105]]
	rural = data[1]

func retire_page(page: String, groups: Dictionary):
	for old in rural.get(page, []):
		var copies: Array = groups.get(old[0], [])
		for point in copies:
			if point[0] == old[1] and point[2] == old[2]:
				copies.erase(point)
				break
		if copies.is_empty():groups.erase(old[0])

func retire(path: String, offset: int, geometry: Array):
	if not batches.has(path) or not batches[path].has(offset):return
	var record: Array = batches[path][offset]
	var n := int(record[0])
	if geometry[0].size() != n * 36:
		push_error("Rebuild boat_sites.py for %s / %d: expected %d, got %d" % [path,offset,n,geometry[0].size()/36])
		return
	if path == "town/oldcity/fixtures00.bin" and offset == 1164868:
		var points: PackedVector3Array = geometry[0].to_vector3_array()
		for i in range(830*3,971*3):
			points[i] += Vector3(3.,0.,-14.)
		geometry[0]=points.to_byte_array()
		return
	var cuts: Array = record[1]
	for channel in 3:
		var width := 48 if channel == 2 else 36
		var keep := PackedByteArray()
		var first := 0
		for i in range(0, cuts.size(), 2):
			var end := int(cuts[i]) * width
			if first < end:keep.append_array(geometry[channel].slice(first, end))
			first = int(cuts[i+1]) * width
		if first < n * width:keep.append_array(geometry[channel].slice(first))
		geometry[channel] = keep
