extends RefCounted
## Baked ornaments only. Furniture and traversal keep their existing collision.
const PATH = "res://terrain/elder/furnish_marks"
var spans := {}
var bank: FileAccess
var paint: StandardMaterial3D

func place(house: Node3D,id: String):
	if spans.is_empty():
		spans = JSON.parse_string(FileAccess.get_file_as_string(PATH+".json"))
		bank = FileAccess.open(PATH+".bin",FileAccess.READ)
	if not spans.has(id):
		return
	var group := MeshInstance3D.new()
	group.name = "Keepsakes"
	var mesh := ArrayMesh.new()
	if not paint:
		paint = StandardMaterial3D.new()
		paint.vertex_color_use_as_albedo = true
		paint.vertex_color_is_srgb = true
		paint.roughness = .81
		paint.cull_mode = BaseMaterial3D.CULL_DISABLED
	for row in spans[id]:
		bank.seek(int(row[1]))
		var raw := bank.get_buffer(int(row[2])).decompress(int(row[3]),FileAccess.COMPRESSION_DEFLATE)
		var n := 3*int(row[4])
		assert(raw.size()==40*n)
		var fields := []
		fields.resize(Mesh.ARRAY_MAX)
		fields[Mesh.ARRAY_VERTEX] = raw.slice(0,12*n).to_vector3_array()
		fields[Mesh.ARRAY_NORMAL] = raw.slice(12*n,24*n).to_vector3_array()
		fields[Mesh.ARRAY_COLOR] = raw.slice(24*n).to_color_array()
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,fields)
		mesh.surface_set_material(mesh.get_surface_count()-1,paint)
	group.mesh = mesh
	house.add_child(group)
