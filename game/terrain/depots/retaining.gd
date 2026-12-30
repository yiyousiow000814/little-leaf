extends RefCounted
## Append the masonry to the same shell before it is uploaded. Inspection
## walking receives the exact same surfaces in the depot's triangle mesh.
const Cape = preload("res://terrain/cape/main.gd")

static func join(key: String, surfaces: Array):
	var source := FileAccess.open("res://terrain/depots/retaining.bin", FileAccess.READ)
	var offsets: Dictionary = JSON.parse_string(source.get_buffer(source.get_32()).get_string_from_utf8())
	source.seek(source.get_position()+int(offsets[key]))
	var data := []
	data.resize(Mesh.ARRAY_MAX)
	data[Mesh.ARRAY_VERTEX] = Cape.block(source).to_vector3_array()
	data[Mesh.ARRAY_NORMAL] = Cape.block(source).to_vector3_array()
	data[Mesh.ARRAY_COLOR] = Cape.block(source).to_color_array()
	surfaces.append([0,data])
