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
