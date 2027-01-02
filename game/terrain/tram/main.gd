extends Node3D
## Flush grooves use the street's own walkable surface. No tram cars are spawned.
const PAINT = preload("res://town/shell_paint.gd")
var interlock := preload("res://terrain/tram/interlock.gd").new()
var pages: Array
var active := {}
var file: FileAccess
var first: int
var last := Vector3(0., -10000., 0.)
var metals: Array

func _ready() -> void:
	file = FileAccess.open("res://terrain/tram/rails.bin", FileAccess.READ)
	pages = JSON.parse_string(file.get_buffer(file.get_32()).get_string_from_utf8())
	first = file.get_position()
	metals = [PAINT.make(Color(.62,.61,.59), .91), PAINT.make(Color(.62,.64,.67), .53)]

func block() -> PackedByteArray:
	var size := file.get_32()
	return file.get_buffer(file.get_32()).decompress(size, FileAccess.COMPRESSION_DEFLATE)

func load_tile(row: Array) -> MeshInstance3D:
	file.seek(first + int(row[2]))
	var mesh := ArrayMesh.new()
	for surface in int(row[3]):
		var data := []
		data.resize(Mesh.ARRAY_MAX)
		var vertices := block().to_vector3_array()
		data[Mesh.ARRAY_VERTEX] = vertices
		data[Mesh.ARRAY_INDEX] = block().to_int32_array()
		var rgba := file.get_buffer(4)
		var c := Color.from_rgba8(rgba[0], rgba[1], rgba[2], rgba[3])
		var colors := PackedColorArray()
		colors.resize(vertices.size())
		colors.fill(c)
		data[Mesh.ARRAY_COLOR] = colors
		var normals := PackedVector3Array()
		normals.resize(vertices.size())
		normals.fill(Vector3.UP)
		data[Mesh.ARRAY_NORMAL] = normals
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, data)
		mesh.surface_set_material(surface, metals[int(c.r > .5)])
	var node := MeshInstance3D.new()
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.mesh = mesh
	add_child(node)
	return node

func focus(eye: Vector3) -> void:
	if eye.distance_squared_to(last) < 16.:
		return
	last = eye
	for i in pages.size():
		var row: Array = pages[i]
		var distance := Vector3(row[0], 10., row[1]).distance_squared_to(eye)
		if active.has(i):
			if distance > 248.*248.:
				active[i].queue_free()
				active.erase(i)
		elif distance < 220.*220.:
			active[i] = load_tile(row)
