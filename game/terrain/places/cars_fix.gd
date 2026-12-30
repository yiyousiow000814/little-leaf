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
	# Tilt the whole rigid car from its old road plane to the new one.
	# Shared trim, tires and painted normals keep their relative poses.
	var tilt := Basis.IDENTITY
	var center := Vector3.ZERO
	var normals := PackedVector3Array()
	if record.size() > 2:
		var pose = record[2]
		center = Vector3(pose[0],pose[1],pose[2])
		tilt = Basis(Vector3.BACK,pose[3]) * Basis(Vector3.LEFT,pose[4])
		normals = geometry[1].to_vector3_array()
	for move in record[1]:
		var delta := Vector3(move[2], move[4], move[3])
		for i in range(int(move[0])*3, int(move[1])*3):
			if not normals.is_empty():
				xyz[i] = center + tilt * (xyz[i] - center)
				normals[i] = tilt * normals[i]
			xyz[i] += delta
	if not normals.is_empty():
		geometry[1] = normals.to_byte_array()
	geometry[0] = xyz.to_byte_array()
	return geometry
