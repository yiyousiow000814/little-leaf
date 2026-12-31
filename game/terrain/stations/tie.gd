extends RefCounted
# Reuse one complete tie (including both metal shoes, colours and authored UVs)
# from the station track. Work in the local track frame at each station.
static func sample(source,k,origin):
	var anchor=[Vector3(9324.91,64.,7055.62),Vector3(3988.,75.7,7778.62),Vector3(.002,19.3,.932)][k]
	var mesh=ArrayMesh.new()
	for i in source.get_surface_count():
		var a=source.surface_get_arrays(i)
		var v=a[Mesh.ARRAY_VERTEX]
		var ids=a[Mesh.ARRAY_INDEX]
		var st=SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		st.set_material(source.surface_get_material(i))
		var inv=Basis(Vector3.UP,-Trim.Joint.ANGLE if k==2 else 0.)
		var offset=origin-(Vector3(6142.09,0,10788.1) if k==2 else Vector3.ZERO)
		var count=0
		for n in range(0,ids.size(),3):
			var local=inv*(v[ids[n]]+offset)-anchor
			if absf(local.z)>.25 or absf(local.x)>1.6:continue
			var b=inv*(v[ids[n+1]]+offset)-anchor
			var c=inv*(v[ids[n+2]]+offset)-anchor
			if maxf(absf(b.z),absf(c.z))>.25 or maxf(absf(b.x),absf(c.x))>1.6:continue
			for j in 3:
				var id=ids[n+j]
				st.set_normal(inv*a[Mesh.ARRAY_NORMAL][id])
				st.set_color(a[Mesh.ARRAY_COLOR][id])
				if a[Mesh.ARRAY_TEX_UV]!=null:st.set_uv(a[Mesh.ARRAY_TEX_UV][id])
				st.add_vertex([local,b,c][j])
			count+=1
		if count:st.commit(mesh)
	if mesh.get_surface_count()!=2:
		push_error("Station timber or fasteners missing at "+str(anchor))
		return null
	return mesh

const Trim=preload("res://terrain/stations/trim.gd")
static func batch(parent,mesh,frames):
	var multi=MultiMesh.new()
	multi.transform_format=MultiMesh.TRANSFORM_3D
	multi.mesh=mesh
	multi.instance_count=frames.size()
	for i in frames.size():multi.set_instance_transform(i,frames[i])
	var part=MultiMeshInstance3D.new()
	part.multimesh=multi
	parent.add_child(part)
