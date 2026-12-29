extends Node3D

# Bridges are global, not duplicated at the district boundaries.
const DIR = "res://terrain/trainbridges/"
const FINISH = preload("res://terrain/trainbridges/span.gdshader")
const RADIUS = [1550.0, 325.0]
var material := ShaderMaterial.new()
var pages := []
var centers := PackedVector3Array()
var streams := {}
var active := {}

func _ready():
	material.shader = FINISH
	var info = JSON.parse_string(FileAccess.get_file_as_string(DIR + "index.json"))
	pages = info.pages
	for row in pages:
		centers.append(Vector3(row[1][0], row[1][1], row[1][2]))

func read_page(entry):
	var index := int(entry[0])
	if not streams.has(index):
		streams[index] = FileAccess.open(DIR + "train%d.bin" % index, FileAccess.READ)
	var file: FileAccess = streams[index]
	file.seek(int(entry[1]))
	var raw := file.get_buffer(int(entry[3])).decompress(int(entry[2]), FileAccess.COMPRESSION_DEFLATE)
	var count := int(entry[4])*3
	assert(raw.size() == count*28)
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = raw.slice(0,count*12).to_vector3_array()
	arrays[Mesh.ARRAY_COLOR] = raw.slice(count*12).to_color_array()
	var geometry := ArrayMesh.new()
	geometry.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	var body := MeshInstance3D.new()
	body.mesh = geometry
	body.material_override = material
	add_child(body)
	return body

func focus(eye:Vector3):
	for j in pages.size():
		var row: Array = pages[j]
		var gap: float = eye.distance_to(centers[j]) - row[2]
		for layer in 2:
			if row[3+layer] == null:continue
			var id := j*2 + layer
			if active.has(id):
				if gap > RADIUS[layer] + 55.0:
					active[id].queue_free()
					active.erase(id)
			elif gap < RADIUS[layer]:
				active[id] = read_page(row[3 + layer])
