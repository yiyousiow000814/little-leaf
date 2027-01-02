extends RefCounted
## Loop subdivision of the closest, untextured copper and paper surfaces.
## The tiny kettle handle is a separate closed shell. Weld the split
## normal seams before subdivision to avoid hairline cracks at the joins.

static func refine(src, single=false, levels=2):
	var verts=PackedVector3Array()
	var colors=PackedColorArray()
	var ids={}
	var triangles=PackedInt32Array()
	for src_id in src[Mesh.ARRAY_INDEX]:
		var v=src[Mesh.ARRAY_VERTEX][src_id]
		if not ids.has(v):
			ids[v]=verts.size()
			verts.append(v)
			colors.append(src[Mesh.ARRAY_COLOR][src_id])
		triangles.append(ids[v])
	for level in levels:
		var edges={}
		var neighbors=[]
		var bounds=[]
		for i in verts.size():
			neighbors.append([])
			bounds.append([])
		var result=PackedInt32Array()
		var next=verts.duplicate()
		for i in range(0,triangles.size(),3):
			var face=triangles.slice(i,i+3)
			var mid=[]
			for j in 3:
				var a=face[j]
				var b=face[(j+1)%3]
				var opp=face[(j+2)%3]
				var edge=Vector2i(mini(a,b),maxi(a,b))
				if not edges.has(edge):
					neighbors[a].append(b)
					neighbors[b].append(a)
					edges[edge]=[next.size(),opp]
					next.append((verts[a]+verts[b])*.5)
					colors.append(colors[a].lerp(colors[b],.5))
				else:
					var pair=edges[edge]
					next[pair[0]]=(verts[a]+verts[b])*.375+(verts[opp]+verts[pair[1]])*.125
					pair[1]=-1
				mid.append(edges[edge][0])
			for j in 3:result.append_array(PackedInt32Array([face[j],mid[j],mid[j-1]]))
			result.append_array(PackedInt32Array(mid))
		for edge in edges:
			if edges[edge][1]>=0:
				bounds[edge.x].append(edge.y)
				bounds[edge.y].append(edge.x)
		for i in verts.size():
			var ring=neighbors[i]
			if bounds[i].size()==2:
				next[i]=verts[i]*.75+(verts[bounds[i][0]]+verts[bounds[i][1]])*.125
			elif ring.size()>=3:
				var weight=.1875 if ring.size()==3 else .375/ring.size()
				for j in ring:next[i]+=(verts[j]-verts[i])*weight
		verts=next
		triangles=result
	# Match the original silhouette bounds, including the lamp suspension
	# point and the kettle base on the table.
	var before={}
	var after={}
	for i in verts.size():
		var v=verts[i]
		var tag=Vector2i.ZERO if single else Vector2i(floori(v.x/4.29) if v.y>.5 and v.y<1. else 0,int(v.y>1.))
		after[tag]=after.get(tag,AABB(v,Vector3.ZERO)).expand(v)
	for v in ids:
		var tag=Vector2i.ZERO if single else Vector2i(floori(v.x/4.29) if v.y>.5 and v.y<1. else 0,int(v.y>1.))
		before[tag]=before.get(tag,AABB(v,Vector3.ZERO)).expand(v)
	for i in verts.size():
		var v=verts[i]
		var tag=Vector2i.ZERO if single else Vector2i(floori(v.x/4.29) if v.y>.5 and v.y<1. else 0,int(v.y>1.))
		var box=after[tag]
		verts[i]=before[tag].position+(v-box.position)*before[tag].size/box.size.max(Vector3.ONE*.000001)
	var normals=PackedVector3Array()
	normals.resize(verts.size())
	for i in range(0,triangles.size(),3):
		var a=verts[triangles[i]]
		var normal=(verts[triangles[i+2]]-a).cross(verts[triangles[i+1]]-a)
		for j in 3:normals[triangles[i+j]]+=normal
	for i in normals.size():normals[i]=normals[i].normalized()
	var res=[]
	res.resize(Mesh.ARRAY_MAX)
	res[Mesh.ARRAY_VERTEX]=verts
	res[Mesh.ARRAY_NORMAL]=normals
	res[Mesh.ARRAY_COLOR]=colors
	res[Mesh.ARRAY_INDEX]=triangles
	return res
