extends RefCounted
## Original poles, boxes, visors and dark lenses are baked into the traffic
## batch. The original lit faces were already excluded by the world atlas.
var index := {}

func _init():
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://terrain/places/signal_moves.json"))
	for path in data.cuts:
		var page := {}
		for key in data.cuts[path]:
			page[int(key)] = data.cuts[path][key]
		index[path] = page

func apply(path: String, offset: int, geometry: Array) -> void:
	var batch = index[path].get(offset)
	if batch == null:
		return
	if geometry[0].size() != int(batch[0])*36:
		push_error("Rebuild signal_moves.py for %s / %s" % [path,offset])
		return
	for c in 3:
		var stride := 48 if c==2 else 36
		var bytes: PackedByteArray = geometry[c]
		var kept := PackedByteArray()
		var start := 0
		for span in batch[1]:
			var at := int(span[0])*stride
			if start<at:
				kept.append_array(bytes.slice(start,at))
			start = at + int(span[1])*stride
		if start<bytes.size():
			kept.append_array(bytes.slice(start))
		geometry[c] = kept
