extends RefCounted
## Apply full-object translations identically to collision and display.
var _index: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://terrain/places/cars_fix.json"))

func patch(path: String, offset: int, geometry: Array) -> Array:
	if not _index.has(path):
		return geometry
	var record = _index[path].get(str(offset))
	if not record:
		return geometry
	var points: PackedByteArray = geometry[0]
	if points.size() != int(record[0]):
		push_error("Rebuild cars_fix.json for " + path)
		return geometry
	var xyz := points.to_vector3_array()
	for move in record[1]:
		var delta := Vector3(move[2], move[4], move[3])
		for i in range(int(move[0])*3, int(move[1])*3):
			xyz[i] += delta
	geometry[0] = xyz.to_byte_array()
	return geometry
