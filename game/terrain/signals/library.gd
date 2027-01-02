extends RefCounted
## Each block contains one style and one level of detail. The surface labels
## are the ones in the approved GLBs, including the channels used by pose().
const FILE := "res://terrain/signals/models.bin"
var _index: Dictionary
var _start: int
var _loaded: Dictionary

func _init() -> void:
	var file := FileAccess.open(FILE, FileAccess.READ)
	var count := file.get_32()
	_index = JSON.parse_string(file.get_buffer(count).get_string_from_utf8())
	_start = file.get_position()

func mesh(style: String, far: bool) -> ArrayMesh:
	var key := style + ("/far" if far else "/near")
	if _loaded.has(key):
		return _loaded[key]
	var entry: Array = _index[key]
	var f := FileAccess.open(FILE, FileAccess.READ)
	f.seek(_start + int(entry[0]))
	var data := f.get_buffer(int(entry[1])).decompress(int(entry[2]), FileAccess.COMPRESSION_DEFLATE)
	var pos := 0
	var model := ArrayMesh.new()
	for surface in entry[3]:
		var arrays := []
		arrays.resize(Mesh.ARRAY_MAX)
		var n := int(surface[1])
		var count := int(surface[2])
		arrays[Mesh.ARRAY_VERTEX] = data.slice(pos, pos+12*n).to_vector3_array()
		pos += 12*n
		arrays[Mesh.ARRAY_NORMAL] = data.slice(pos, pos+12*n).to_vector3_array()
		pos += 12*n
		arrays[Mesh.ARRAY_COLOR] = data.slice(pos, pos+16*n).to_color_array()
		pos += 16*n
		arrays[Mesh.ARRAY_INDEX] = data.slice(pos, pos+12*count).to_int32_array()
		pos += 12*count
		model.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
		model.surface_set_name(model.get_surface_count()-1, surface[0])
	assert(pos == data.size())
	_loaded[key] = model
	return model
