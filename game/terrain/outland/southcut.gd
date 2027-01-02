extends MeshInstance3D
## Open hillside section, road 2570. The terrain grid supports the toe and heel.
const SITE = Vector3(6364.,60.,10612.)
var parts: Array[ArrayMesh] = []
var close := false
var body: StaticBody3D

func _init():
	position = SITE
	var source := FileAccess.open("res://terrain/outland/southcut.bin",FileAccess.READ)
	var total := source.get_32()
	var low := source.get_32()
	var size := source.get_32()
	var raw := source.get_buffer(source.get_32()).decompress(size,FileAccess.COMPRESSION_DEFLATE)
	assert(raw.size()==total*40)
	for count in [low,total]:
		var arrays := []
		arrays.resize(Mesh.ARRAY_MAX)
		arrays[Mesh.ARRAY_VERTEX] = raw.slice(0,count*12).to_vector3_array()
		arrays[Mesh.ARRAY_NORMAL] = raw.slice(total*12,total*12+count*12).to_vector3_array()
		arrays[Mesh.ARRAY_COLOR] = raw.slice(total*24,total*24+count*16).to_color_array()
		var part := ArrayMesh.new()
		part.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
		parts.append(part)
	mesh=parts[0]
	var finish:=ShaderMaterial.new()
	finish.shader=preload("res://terrain/outland/southcut.gdshader")
	material_override=finish

func focus(distance:float):
	if not body and distance<145.:
		# Never give the controller thousands of individual mortar joints.
		body=StaticBody3D.new()
		var shape:=CollisionShape3D.new()
		var surface:=parts[0].create_trimesh_shape()
		surface.backface_collision=true
		shape.shape=surface
		body.add_child(shape)
		add_child(body)
	elif body and distance>185.:
		body.queue_free()
		body=null
	if close and distance>107.:
		close=false
		mesh=parts[0]
	elif not close and distance<92.:
		close=true
		mesh=parts[1]
