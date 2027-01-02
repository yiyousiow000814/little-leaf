extends RefCounted
## Retain only complete triangles outside the rebuilt backyard walls. The
## worker runs before both rendering and walking surfaces are constructed.
var strips: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://terrain/terraces/fence.json"))

func patch(path: String, offset: int, geometry: Array) -> Array:
	if not strips.has(path):
		return geometry
	var record = strips[path].get(str(offset))
	if not record:
		return geometry
	if geometry[0].size()!=int(record[0])*36:
		push_error("Refresh terraces.py for " + path)
		return geometry
	var spans: Array = record[1]
	for i in 3:
		var stride = 48 if i==2 else 36
		var keep := PackedByteArray()
		for j in range(0, spans.size(), 2):
			keep.append_array(geometry[i].slice(int(spans[j])*stride,int(spans[j+1])*stride))
		geometry[i] = keep
	return geometry
