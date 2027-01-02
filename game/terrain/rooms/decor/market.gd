extends RefCounted

const FIXTURES={"5252":"tackle5252"}

static func packet(file):
	var length=file.get_32()
	return file.get_buffer(file.get_32()).decompress(length,FileAccess.COMPRESSION_DEFLATE)

static func mount(parent,id):
	if not FIXTURES.has(id):return
	var f=FileAccess.open("res://terrain/places/"+FIXTURES[id]+".bin",FileAccess.READ)
	var solid=packet(f).to_vector3_array()
	var arrays=[]
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX]=packet(f).to_vector3_array()
	arrays[Mesh.ARRAY_NORMAL]=packet(f).to_vector3_array()
	arrays[Mesh.ARRAY_COLOR]=packet(f).to_color_array()
	var item=MeshInstance3D.new()
	item.mesh=ArrayMesh.new()
	item.mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
	var finish=StandardMaterial3D.new()
	finish.vertex_color_use_as_albedo=true
	finish.vertex_color_is_srgb=true
	finish.roughness=.78
	item.material_override=finish
	parent.add_child(item)
	var body=StaticBody3D.new()
	body.collision_layer=8
	body.collision_mask=0
	var shape=CollisionShape3D.new()
	shape.shape=ConcavePolygonShape3D.new()
	shape.shape.set_faces(solid)
	shape.shape.backface_collision=true
	body.add_child(shape)
	item.add_child(body)
