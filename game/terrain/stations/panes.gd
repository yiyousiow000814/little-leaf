extends RefCounted
## Imported panes have positions and normals but no UV. Work out the frame
## extents from each connected island, so fanlights and sidelights remain
## separate and panes don't slide with the camera or the station origin.
static func bind(node:MeshInstance3D):
	var src=node.mesh
	var result=ArrayMesh.new()
	for surface in src.get_surface_count():
		var arrays=src.surface_get_arrays(surface)
		var mat=src.surface_get_material(surface)
		if mat and mat.resource_name=="glass":
			arrays[Mesh.ARRAY_TEX_UV]=coordinates(arrays)
		result.add_surface_from_arrays(src.surface_get_primitive_type(surface),arrays)
		result.surface_set_material(surface,mat)
	node.mesh=result

static func coordinates(arrays):
	var points=arrays[Mesh.ARRAY_VERTEX]
	var normals=arrays[Mesh.ARRAY_NORMAL]
	var triangles=arrays[Mesh.ARRAY_INDEX]
	var links=[]
	var uv=PackedVector2Array()
	uv.resize(points.size())
	for i in points.size():links.append([])
	for i in range(0,triangles.size() if triangles!=null else points.size(),3):
		for j in 3:
			var a=i+j
			var b=i+(j+1)%3
			if triangles!=null:
				a=triangles[a]
				b=triangles[b]
			links[a].append(b)
	var visited=PackedByteArray()
	visited.resize(points.size())
	for i in points.size():
		if visited[i]:continue
		var side=Vector3.UP.cross(normals[i]).normalized()
		var island=[i]
		visited[i]=1
		var lo=Vector2.INF
		var hi=-Vector2.INF
		var cursor=0
		while cursor<island.size():
			var k=island[cursor]
			cursor+=1
			uv[k]=Vector2(points[k].dot(side),points[k].y)
			lo=lo.min(uv[k])
			hi=hi.max(uv[k])
			for other in links[k]:
				if visited[other]:continue
				visited[other]=1
				island.append(other)
		for k in island:uv[k]=(uv[k]-lo)/(hi-lo).max(Vector2(.001,.001))
	return uv
