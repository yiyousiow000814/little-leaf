extends RefCounted
## Exact PR740 source ramp for gate 63 only. No stock terrain or road cuts.
const DATA := "res://terrain/places/mai_gate63_ramp.json"
const SOURCE_SHA256 := "ecb453a987c87d0123637d65f8df7e8fe506ef56cfd0531480425bd73c84299e"
const SURFACE := preload("res://terrain/places/mai_surface.gdshader")
const ORIGIN := Vector3(7060.,0.,8500.)
const TRIANGLES := 142
const COLOR := Color("#c48a6a")
func _fail(message:String) -> Node3D:
	push_error("Maiqiu gate63 exact ramp: "+message)
	return null
func build(material:Material) -> Node3D:
	# Caller supplies the exact existing Foot junction material instance,
	# which carries the stock Maiqiu daylight and surface treatment.
	if not material is ShaderMaterial or material.shader!=SURFACE:
		return _fail("old dirt-road material mismatch")
	var kind=material.get_shader_parameter("kind")
	# Existing places material only assigns this shader; null means its
	# declared default kind=0, not a different material. Never mutate it.
	if kind!=null and (not kind is int or kind!=0):return _fail("old dirt-road kind mismatch")
	if not FileAccess.file_exists(DATA) or FileAccess.get_sha256(DATA)!=SOURCE_SHA256:
		return _fail("author data hash mismatch")
	var source=JSON.parse_string(FileAccess.get_file_as_string(DATA))
	if not source is Dictionary or source.get("颜色_sRGB")!="#c48a6a":
		return _fail("author colour/schema mismatch")
	var rows=source.get("三角面")
	if not rows is Array or rows.size()!=TRIANGLES:
		return _fail("author face count mismatch")
	var vertices:=PackedVector3Array()
	var normals:=PackedVector3Array()
	var colors:=PackedColorArray()
	for tri in rows:
		if not tri is Array or tri.size()!=3:return _fail("invalid face")
		var local:=PackedVector3Array()
		for point in tri:
			if not point is Array or point.size()!=3:return _fail("invalid vertex")
			for axis in point:
				if not is_finite(float(axis)):return _fail("non-finite vertex")
			if float(point[0])<7060. or float(point[0])>7066. or float(point[1])<57. or float(point[1])>58. or float(point[2])<8499. or float(point[2])>8505.:
				return _fail("source out of bounds")
			# Subtract the integer world origin before the native float32
			# conversion, keeping the exact survey vertices at their position.
			local.append(Vector3(float(point[0])-ORIGIN.x,float(point[1]),float(point[2])-ORIGIN.z))
		var normal:Vector3=(local[1]-local[0]).cross(local[2]-local[0])
		if normal.length_squared()<=1e-14:return _fail("degenerate source face")
		normal=normal.normalized()
		# The design supplies CCW top faces. Existing Maiqiu shader is
		# double-sided and handles normals. Retain the original source order
		# and give the exact same triangle array to collision.
		for vertex in local:
			vertices.append(vertex)
			normals.append(normal)
			colors.append(COLOR)
	if vertices.size()!=TRIANGLES*3:return _fail("incomplete geometry")
	var arrays:=[]
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX]=vertices
	arrays[Mesh.ARRAY_NORMAL]=normals
	arrays[Mesh.ARRAY_COLOR]=colors
	var mesh:=ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
	mesh.surface_set_material(0,material)
	var root:=Node3D.new()
	root.name="MaiqiuGate63Ramp"
	root.position=ORIGIN
	var visual:=MeshInstance3D.new()
	visual.name="AuthoredRamp"
	visual.mesh=mesh
	root.add_child(visual)
	var body:=StaticBody3D.new()
	body.name="AuthoredRampCollision"
	body.collision_layer=8
	body.collision_mask=0
	var collision:=CollisionShape3D.new()
	collision.name="ExactSourceFaces"
	var shape:=ConcavePolygonShape3D.new()
	shape.backface_collision=true
	shape.set_faces(vertices)
	collision.shape=shape
	body.add_child(collision)
	root.add_child(body)
	return root
