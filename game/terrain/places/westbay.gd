extends RefCounted
## The highway is a separate deck. Never use its height to set a West Bay
## dwelling, a gate pivot or the roots of a tree. All offsets are in metres.

var table: Dictionary
var file: FileAccess
var start: int

func _init():
	file = FileAccess.open("res://terrain/places/westbay.bin", FileAccess.READ)
	table = JSON.parse_string(file.get_buffer(file.get_32()).get_string_from_utf8())
	start = file.get_position()

func props(source: String, offset: int, data: Array):
	var parts: Dictionary = table.parts.get(source.get_file(), {})
	var key := str(offset)
	if not parts.has(key):return
	file.seek(start+int(parts[key]))
	var size := file.get_32()
	var values := file.get_buffer(file.get_32()).decompress(size,FileAccess.COMPRESSION_DEFLATE).to_float32_array()
	var points: PackedVector3Array = data[0].to_vector3_array()
	if points.size()!=values.size():
		push_error("Rebuild West Bay surfaces for "+source)
		return
	for j in points.size():
		points[j].y += values[j]
	data[0] = points.to_byte_array()

func shell(offset: int, data: Array, edges: Array):
	var height := float(table.shell.get(str(offset),0.))
	if height==0.:return
	var transform := Transform3D(Basis.IDENTITY,Vector3.UP*height)
	for batch in [data,edges]:
		if batch.is_empty():continue
		var points: PackedVector3Array = batch[0].to_vector3_array()
		batch[0] = (transform*points).to_byte_array()

func door(gate: Array) -> Array:
	var copy := gate.duplicate()
	copy[2] += float(table.shifts.get(str(gate[0]),0.))
	return copy

func distant(at: int, data: PackedByteArray) -> PackedByteArray:
	var key := str(at)
	if not table.far.has(key):return data
	var points := data.to_vector3_array()
	for row in table.far[key]:
		for i in range(int(row[0]),int(row[1])):
			points[i].y += float(row[2])
	return points.to_byte_array()

func grove(at: int, groups: Dictionary):
	var key := str(at)
	if not table.trees.has(key):return
	for kind in table.trees[key]:
		var values: Array = table.trees[key][kind]
		for i in values.size():
			groups[kind][i][1] += values[i]
