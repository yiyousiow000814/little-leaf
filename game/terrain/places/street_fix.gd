extends RefCounted
## Sparse changes to the *shared* visual + physics mesh. Points are in world
## coordinates. Grade-only changes keep vertex order. Cut-back landings
## keep the old runs and append replacement positions, normals and paint.
var _index: Dictionary
var _data: PackedByteArray

var _landings := {}
var _bank: PackedByteArray
var _walks := {}
var _stones: PackedByteArray

func _init(tactile_only := false, grade_only := ""):
	var cuts := "res://terrain/places/" + ("reveals" if grade_only.is_empty() else "station_edges") + ".bin"
	if not tactile_only and FileAccess.file_exists(cuts):
		var fp := FileAccess.open(cuts, FileAccess.READ)
		_landings = JSON.parse_string(fp.get_buffer(fp.get_32()).get_string_from_utf8())
		_bank = fp.get_buffer(fp.get_length() - fp.get_position())

	if grade_only == "station_lane":
		# Final trim is authored against the already-corrected landing mesh.
		var src := FileAccess.open("res://terrain/places/station_paving.bin", FileAccess.READ)
		_walks = JSON.parse_string(src.get_buffer(src.get_32()).get_string_from_utf8())
		_stones = src.get_buffer(src.get_length() - src.get_position())

	var banks := ["tactile_fix", "crane_fix"] if tactile_only else ["street_fix", "tactile_fix", "crane_fix", "motorway_fit"]
	for filename in ([grade_only] if not grade_only.is_empty() else banks):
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
	geometry = base_patch(path, offset, geometry)
	if _landings.has(path):
		geometry = _trim(path, geometry, _landings[path].get(str(offset)), _bank)
	if _walks.has(path):
		geometry = _trim(path, geometry, _walks[path].get(str(offset)), _stones)
	return geometry

static func _trim(path:String, geometry:Array, slot, bank:PackedByteArray) -> Array:
	if not slot:
		return geometry
	if int(slot[0]) * 36 != geometry[0].size():
		push_error("Rebuild street overlays for " + path)
		return geometry
	var cursor := int(slot[1])
	for channel in 3:
		var width := 48 if channel == 2 else 36
		var block := PackedByteArray()
		for run in slot[3]:
			block.append_array(geometry[channel].slice(int(run[0])*width, int(run[1])*width))
		var tail := cursor + int(slot[2]) * width
		block.append_array(bank.slice(cursor, tail))
		cursor = tail
		geometry[channel] = block
	return geometry

func covers(path:String, offset:int)->bool:
	return _index.has(path) and _index[path].has(str(offset))

func base_patch(path: String, offset: int, geometry: Array) -> Array:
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
