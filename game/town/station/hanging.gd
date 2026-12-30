extends RefCounted

# The original shop meshes are compressed and have hand-finished vertex colours
# and LODs. Keep them intact. signs.json labels their two moving index runs:
# lower ring/stem at the outer end, then the inner pair plus the whole board.
# The fixed upper circles and the iron bracket between them stay on the wall.
var signs: Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://town/station/signs.json"))

func facade(node: MeshInstance3D,id: String,shared: Dictionary) -> ConcavePolygonShape3D:
	var mesh:=node.mesh
	var tag: Array=signs.get(id,[])
	if tag.is_empty():
		return mesh.create_trimesh_shape()
	if mesh.surface_get_array_len(0)!=int(tag[0]) or mesh.surface_get_array_index_len(0)!=int(tag[1]):
		push_warning("Station %s front changed. Recheck its iron rings before enabling motion."%id)
		return mesh.create_trimesh_shape()
	var material: ShaderMaterial=node.material_override.duplicate()
	material.set_shader_parameter("hook_x",float(tag[2]))
	material.set_shader_parameter("pendant",Vector4i(tag[3],tag[4],tag[5],tag[6]))
	shared["pendant"+id]=material
	node.material_override=material
	# The original generator uses 12 x 6 quads per ring and 28 triangles
	# per connector. Remove exactly the moving faces from the collision hull.
	const RING:=12*6*6
	const DROP:=RING+28*3
	var board:=int(tag[7])
	var faces:=mesh.get_faces()
	var solid:=ConcavePolygonShape3D.new()
	solid.set_faces(faces.slice(0,board-2*DROP-RING)+faces.slice(board-DROP-RING,board-DROP)+faces.slice(int(tag[8])))
	return solid

static func hem(node: MeshInstance3D) -> void:
	if not node:return
	# Existing grid: 16 rows in tension, then 7 rows of loose edging.
	# UV2.x stores free length relative to the longest scallop. UV2.y
	# retains the height of the bar, shared by all rows including the seam.
	var original:=node.mesh
	var a:=original.surface_get_arrays(0)
	var p: PackedVector3Array=a[Mesh.ARRAY_VERTEX]
	var uv:=PackedVector2Array()
	uv.resize(p.size())
	# All seven free rows are below the common fixed seam. Sorting just
	# the heights avoids relying on exporter-specific vertex order.
	if p.size()%23 or p.size()>=65536:
		push_warning("Check awning grid on %s"%node.name)
		return
	var heights:=PackedFloat32Array()
	for v in p:heights.append(v.y)
	heights.sort()
	var bar:=heights[int(p.size()*7./23.)]
	var drop:=bar-original.get_aabb().position.y
	if drop<.17 or drop>.23:
		push_warning("Check awning bar on %s"%node.name)
		return
	for k in p.size():
		uv[k]=Vector2(clampf((bar-p[k].y)/drop,0.,1.),bar)
	a[Mesh.ARRAY_TEX_UV2]=uv
	var cloth:=ArrayMesh.new()
	# Keep the four simplifications of the authored cloth. Their indices
	# reference the same vertices as the close-up mesh (16-bit here).
	var lods: Dictionary={}
	for level in RenderingServer.mesh_get_surface(original.get_rid(),0).get("lods",[]):
		var raw: PackedByteArray=level.index_data
		var indices:=PackedInt32Array()
		indices.resize(raw.size()>>1)
		for i in indices.size():indices[i]=raw.decode_u16(i*2)
		lods[level.edge_length]=indices
	cloth.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a,[],lods)
	node.mesh=cloth
	node.extra_cull_margin=.06
