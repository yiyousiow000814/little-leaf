extends RefCounted

# Tiny household details share geometry. The only transforms here are local to
# the house, so placement survives a change to the street plan.
const DIR = "res://town/traces/"
var bank: FileAccess
var spans: Dictionary
var plans: Dictionary
var cache: Dictionary
var material: StandardMaterial3D
var area = ""

func _mesh(kind: String) -> ArrayMesh:
	if cache.has(kind):
		return cache[kind]
	var span = spans[kind]
	bank.seek(int(span[0]))
	var raw = bank.get_buffer(int(span[1])).decompress(int(span[2]), FileAccess.COMPRESSION_DEFLATE)
	var arrays = []
	arrays.resize(Mesh.ARRAY_MAX)
	var n = int(span[3])
	arrays[Mesh.ARRAY_VERTEX] = raw.slice(0,12*n).to_vector3_array()
	arrays[Mesh.ARRAY_NORMAL] = raw.slice(12*n,24*n).to_vector3_array()
	arrays[Mesh.ARRAY_COLOR] = raw.slice(24*n).to_color_array()
	var part = ArrayMesh.new()
	part.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
	part.surface_set_material(0,material)
	cache[kind] = part
	return part

func place(parent: Node3D, district: String, id: String):
	if bank == null:
		bank = FileAccess.open(DIR+"marks.bin", FileAccess.READ)
		spans = JSON.parse_string(FileAccess.get_file_as_string(DIR+"marks.json"))
		material = StandardMaterial3D.new()
		material.vertex_color_use_as_albedo = true
		material.vertex_color_is_srgb = true
		material.roughness = .79
		material.cull_mode = BaseMaterial3D.CULL_DISABLED
	if area != district:
		plans = JSON.parse_string(FileAccess.get_file_as_string(DIR+district+".json"))
		area = district
	for row in plans.get(id, []):
		var part = MeshInstance3D.new()
		part.mesh = _mesh(row[0])
		part.position = Vector3(row[1],row[2],row[3])
		part.rotation.y = row[4]
		part.visibility_range_end = 16.
		part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		parent.add_child(part)
