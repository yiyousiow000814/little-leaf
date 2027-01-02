extends Node3D
## QA-only seated Oat bear. Not attached to street cars.
var _head: MeshInstance3D
var _inside := false

func _ready() -> void:
	var f := FileAccess.open("res://terrain/leafcar/occupant/seated.bin", FileAccess.READ)
	var coat := ShaderMaterial.new()
	coat.shader = preload("res://terrain/leafcar/occupant/clothes.gdshader")
	_part(f, coat, "Seated")
	_head = _part(f, coat, "Head")
	_head.visible = not _inside
	f.close()

func first_person(enabled: bool) -> void:
	_inside = enabled
	if _head:
		_head.visible = not enabled

func _part(f: FileAccess, coat: ShaderMaterial, label: String) -> MeshInstance3D:
	var n := f.get_32()
	var indices := f.get_32()
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = f.get_buffer(n*12).to_vector3_array()
	arrays[Mesh.ARRAY_NORMAL] = f.get_buffer(n*12).to_vector3_array()
	arrays[Mesh.ARRAY_COLOR] = f.get_buffer(n*16).to_color_array()
	arrays[Mesh.ARRAY_INDEX] = f.get_buffer(indices*4).to_int32_array()
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	var node := MeshInstance3D.new()
	node.name = label
	node.mesh = mesh
	node.material_override = coat
	add_child(node)
	return node

func look_out():
	var pivot:=Vector3(.34,1.18,.168)
	_head.rotation.y=-.96
	_head.position=pivot-_head.basis*pivot+Vector3(0.,0.,-.085)
