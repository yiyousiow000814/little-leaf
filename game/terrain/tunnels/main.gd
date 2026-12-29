extends "res://terrain/stream_quality.gd"
## Outer railway and road tunnel shells. Coordinates are absolute metres.
const BASE := "res://terrain/tunnels/"
const ACTIVATE := 680.0
const KEEP := 820.0
var blocks: Array = []
var active := {}
var stone := ShaderMaterial.new()
var source: FileAccess


func _ready() -> void:
	blocks = JSON.parse_string(FileAccess.get_file_as_string(BASE + "blocks.json"))
	source = FileAccess.open(BASE + "stone.bin", FileAccess.READ)
	assert(source != null)
	stone.shader = preload("res://terrain/tunnels/lining.gdshader")


func _stream(eye: Vector3) -> void:
	if source == null:
		return
	var keep_sq := pow(KEEP * horizon_scale, 2)
	var activate_sq := pow(ACTIVATE * horizon_scale, 2)
	for i in blocks.size():
		var b: Array = blocks[i]
		var foot := eye.clamp(Vector3(b[3], b[4], b[5]), Vector3(b[6], b[7], b[8]))
		var range_sq := eye.distance_squared_to(foot)
		if active.has(i):
			if range_sq > keep_sq:
				active[i].queue_free()
				active.erase(i)
		elif range_sq < activate_sq:
			active[i] = _instance(b)


func _instance(b: Array) -> MeshInstance3D:
	source.seek(int(b[0]))
	var n := int(b[2])
	var raw := source.get_buffer(int(b[1])).decompress(n * 40, FileAccess.COMPRESSION_DEFLATE)
	assert(raw.size() == n * 40)
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = raw.slice(0, n * 12).to_vector3_array()
	arrays[Mesh.ARRAY_NORMAL] = raw.slice(n * 12, n * 24).to_vector3_array()
	arrays[Mesh.ARRAY_COLOR] = raw.slice(n * 24).to_color_array()
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	var shell := MeshInstance3D.new()
	shell.mesh = mesh
	shell.material_override = stone
	add_child(shell)
	return shell
