extends Node3D
## Maple Central. Static meshes are station-local to keep centimetre edges stable.
const BASE := "res://terrain/tunnels/"

static func packet(file:FileAccess) -> PackedByteArray:
	var size := file.get_32()
	return file.get_buffer(file.get_32()).decompress(size,FileAccess.COMPRESSION_DEFLATE)

static func open_hall(offset:int,raw:Array) -> void:
	if offset not in [29855678,29860251,29862408,29951013,29951372,7287851,7881526,20873551]:return
	var stream := FileAccess.open(BASE+"maple_front.bin",FileAccess.READ)
	while stream.get_position()<stream.get_length():
		var source := stream.get_32()
		var size := stream.get_32()
		var next := stream.get_32()
		if source==offset and raw[0].size()==size:
			for i in 3:raw[i]=packet(stream)
			return
		stream.seek(next)

func _ready() -> void:
	name="MapleCentral"
	position=Vector3(24820,0,7196)
	var stream := FileAccess.open(BASE+"maple.bin",FileAccess.READ)
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX]=packet(stream).to_vector3_array()
	arrays[Mesh.ARRAY_NORMAL]=packet(stream).to_vector3_array()
	arrays[Mesh.ARRAY_COLOR]=packet(stream).to_color_array()
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
	var node := MeshInstance3D.new()
	node.mesh=mesh
	var material := ShaderMaterial.new()
	material.shader=preload("res://terrain/tunnels/maple.gdshader")
	node.material_override=material
	add_child(node)
	var shell := ConcavePolygonShape3D.new()
	shell.backface_collision=true
	shell.set_faces(packet(stream).to_vector3_array())
	var shape := CollisionShape3D.new()
	shape.shape=shell
	var body := StaticBody3D.new()
	body.collision_layer=8
	body.collision_mask=0
	body.add_child(shape)
	add_child(body)
