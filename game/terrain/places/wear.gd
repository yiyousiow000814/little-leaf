extends RefCounted
## Changes tied to surveyed shed IDs and specific lamp assemblies, from #740
## e91446e8. The export records each ID's exact source offsets and face spans.
## All replacements use the archive frame; district transforms still own them.
const FILE := "res://terrain/places/wear.bin"
var changes := {}
var bulbs := {}
var border := {}
var sealed:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://terrain/places/sealed.json"))
var buffer := PackedByteArray()

func _init():
	var fp := FileAccess.open(FILE, FileAccess.READ)
	var header := fp.get_32()
	var size := fp.get_32()
	var data: Array = JSON.parse_string(fp.get_buffer(header).get_string_from_utf8())
	for file in data[0]:
		var sections := {}
		for span in data[0][file]:
			sections[int(span[0])] = span
		changes[file] = sections
	bulbs = data[1]
	border = data[2]
	buffer = fp.get_buffer(fp.get_length()-fp.get_position()).decompress(size,FileAccess.COMPRESSION_DEFLATE)
	assert(buffer.size() == size)

# The combined world owns exactly one copy of each surveyed shed. Leave
# all other material blocks (even in the same city tile) untouched.
func city_copy(path: String, offset: int) -> bool:
	if sealed.has(path) and sealed[path].has(str(offset)):return true
	if not border.has(path):return false
	var row = border[path].get(str(offset))
	return row != null and row[1] == row[3]

func patch(path: String, offset: int, raw: Array) -> Array:
	# The filter yard path turns west here. Its last two guide rail
	# sections crossed the landing inside the open gate (not the wall).
	if path=="town/maple/fixtures00.bin" and offset==7316097:
		var rail: PackedByteArray=raw[0]
		if rail.size()!=4389*36 or rail.slice(1974*36,1974*36+12).to_vector3_array()[0].distance_to(Vector3(24311.662,40.234264,6119.434))>.005:
			push_error("Recheck the filter yard landing rail")
			return raw
		for k in 3:
			var stride:=48 if k==2 else 36
			raw[k]=raw[k].slice(0,1974*stride)+raw[k].slice(2142*stride)
		return raw
	# The two shared bus shelters on the Nori / Cherry seam are baked
	# twice, 4–5 cm apart. Keep Nori's cm survey and leave Cherry's
	# standalone preview intact. Only the final two 546-face spans overlap.
	if path=="town/cherry/town_traffic00.bin" and offset==483118:
		var places: PackedByteArray=raw[0]
		if places.size()!=1830*36 or not places.slice(738*36,738*36+12).to_vector3_array()[0].is_equal_approx(Vector3(20751.15234,16.802292,13445.65039)):
			push_error("Recheck the shared Nori shelters after the traffic bake")
			return raw
		for k in 3:
			raw[k]=raw[k].slice(0,738*(48 if k==2 else 36))
		return raw
	if border.has(path) and border[path].has(str(offset)):
		var span: Array = border[path][str(offset)]
		if raw[0].size() != int(span[1])*36:
			push_error("Rebuild border fixtures for "+path)
			return raw
		for k in 3:
			var stride := 48 if k == 2 else 36
			var channel: PackedByteArray = raw[k]
			raw[k] = channel.slice(0,int(span[2])*stride)+channel.slice(int(span[2]+span[3])*stride)
		return raw
	if not changes.has(path) or not changes[path].has(offset):
		return raw
	var row: Array = changes[path][offset]
	var first := int(row[2])
	var end := first + int(row[3])
	var start := int(row[4])
	var triangles := int(row[5])
	var pos: PackedByteArray = raw[0]
	var at: Array = row[6]
	if pos.size() != int(row[1])*36 or pos.slice(first*36,first*36+12).to_vector3_array()[0] != Vector3(at[0],at[1],at[2]):
		push_error("Rebuild tools/country/wear.py for "+path+" / "+str(row[7]))
		return raw
	for k in 3:
		var stride := 48 if k == 2 else 36
		var stop := start + stride * triangles
		var channel: PackedByteArray = raw[k]
		var next := channel.slice(0,first*stride)
		next.append_array(buffer.slice(start,stop))
		next.append_array(channel.slice(end*stride))
		raw[k] = next
		start = stop
	return raw

func preview(path: String, offset: int, vertices: PackedVector3Array, normals: PackedVector3Array, paint: PackedColorArray) -> Array:
	var file := path.trim_prefix("res://")
	if not changes.has(file) or not changes[file].has(offset):
		return []
	var parts := patch(file,offset,[vertices.to_byte_array(),normals.to_byte_array(),paint.to_byte_array()])
	return [parts[0].to_vector3_array(),parts[1].to_vector3_array(),parts[2].to_color_array()]

func place_lamp(slug: String, index: int, old: Array) -> Vector3:
	if bulbs.has(slug) and index == int(bulbs[slug][0]):
		var at: Array = bulbs[slug][1]
		return Vector3(at[0],at[1],at[2])
	return Vector3(old[0],old[2],old[1])
