extends RefCounted
## Sparse changes to the *shared* visual + physics mesh. Points are in world
## coordinates and the full vertex order and paint are retained.
var _index: Dictionary
var _data: PackedByteArray
var _start: int

func _init():
	_data = FileAccess.get_file_as_bytes("res://terrain/places/street_fix.bin")
	if _data.size() < 4:
		return
	_start = 4 + _data.decode_u32(0)
	_index = JSON.parse_string(_data.slice(4, _start).get_string_from_utf8())

func patch(path: String, offset: int, geometry: Array) -> Array:
	if not _index.has(path):
		return geometry
	var record = _index[path].get(str(offset))
	if not record:
		return geometry
	var points: PackedByteArray = geometry[0]
	if points.size() != int(record[2]):
		push_error("Rebuild street_fix.bin for " + path)
		return geometry
	var xyz := points.to_vector3_array()
	var normals: PackedVector3Array = geometry[1].to_vector3_array()
	var pos := _start + int(record[0])
	var n := int(record[1])
	var replacements := _data.slice(pos+n*4, pos+n*40).to_vector3_array()
	for i in n:
		var j := _data.decode_u32(pos+4*i)*3
		var a := replacements[i*3]
		var b := replacements[i*3+1]
		var c := replacements[i*3+2]
		var normal := (c-a).cross(b-a).normalized()
		if normal.dot(normals[j]) < 0.:
			normal = -normal
		xyz[j] = a
		xyz[j+1] = b
		xyz[j+2] = c
		if normal.length_squared() > .99:
			normals[j] = normal
			normals[j+1] = normal
			normals[j+2] = normal
	geometry[0] = xyz.to_byte_array()
	geometry[1] = normals.to_byte_array()
	return geometry
