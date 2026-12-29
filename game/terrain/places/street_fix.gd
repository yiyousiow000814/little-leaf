extends RefCounted
## Sparse changes to the *shared* visual + physics mesh. Points are in world
## coordinates and the full vertex order and paint are retained.
var _index: Dictionary
var _data: PackedByteArray

func _init(tactile_only := false):
	for filename in (["tactile_fix", "crane_fix"] if tactile_only else ["street_fix", "tactile_fix", "crane_fix"]):
		var blob := FileAccess.get_file_as_bytes("res://terrain/places/" + filename + ".bin")
		if blob.size() < 4:
			continue
		var start := 4 + blob.decode_u32(0)
		var index: Dictionary = JSON.parse_string(blob.slice(4, start).get_string_from_utf8())
		for path in index:
			if not _index.has(path):
				_index[path] = {}
			for offset in index[path]:
				var record: Array = index[path][offset]
				record[0] += _data.size()
				assert(not _index[path].has(offset))
				_index[path][offset] = record
		_data.append_array(blob.slice(start))

func mark(path: String, offset: int, v: PackedVector3Array, n: PackedVector3Array) -> Array:
	var file := path.trim_prefix("res://")
	if not _index.has(file) or not _index[file].has(str(offset)):
		return []
	var geo := patch(file, offset, [v.to_byte_array(), n.to_byte_array()])
	return [geo[0].to_vector3_array(), geo[1].to_vector3_array()]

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
	var pos := int(record[0])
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
