extends RefCounted
## The four tokonoma pots share one fixed twig surface, while each set
## of leaves has its own pivot. Work in cabin metres for both surfaces.
static func fit(p:Vector3)->Vector3:
	var x=roundf((p.x+.22)/4.29)*4.29-.22
	# Keep the canopy inside the 31 cm recess and the roots in the soil.
	p.x=x+(p.x-x)*.54
	p.z=.13+(p.z-.13)*.69
	p.y-=.023*(1.-smoothstep(.585,.641,p.y))
	return p

static func refine(src,local:Vector3,moving:bool,alcove:bool):
	var v=src[Mesh.ARRAY_VERTEX]
	if not moving:
		if not alcove:return src
		for i in v.size():v[i]=fit(v[i]+local)-local
		src[Mesh.ARRAY_VERTEX]=v
		return src
	var ids=src[Mesh.ARRAY_INDEX]
	if ids.size()%6!=0:return src
	var surface=SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	var colors=src[Mesh.ARRAY_COLOR]
	# Every pair of triangles shares the stem-to-tip diagonal. Preserve
	# that connection and fold a tapered blade around the midrib.
	for i in range(0,ids.size(),6):
		var foot=ids[i]
		if foot!=ids[i+3]:return src
		var root=fit(v[foot]+local)-local if alcove else v[foot]
		var end=fit(v[ids[i+1]]+local)-local if alcove else v[ids[i+1]]
		var width=v[ids[i+2]]-v[ids[i+4]]
		# The GLTF loader reverses winding. Identify the shared tip
		# independently of which winding the importer picked.
		if ids[i+2]==ids[i+4]:
			end=fit(v[ids[i+2]]+local)-local if alcove else v[ids[i+2]]
			width=v[ids[i+1]]-v[ids[i+5]]
		elif ids[i+1]!=ids[i+5]:return src
		var length=(end-root).length()
		var axis=(end-root).normalized()
		var side=(width-axis*axis.dot(width)).normalized()
		var up=axis.cross(side)
		if up.y<0.:up=-up
		var tone=colors[foot]
		var first=int(i/6.)*17
		for j in 7:
			var t=float(j)/6.
			var arch=sin(t*PI)
			var offset=length*(.18*arch-.125*t*t)
			var center=root.lerp(end,t)+Vector3.UP*offset
			var breadth=length*.35*pow(max(0.,arch),.76)*(1.13-.32*t)
			for k in range(-1,2):
				if (j==0 or j==6) and k!=0:continue
				var leaf=Color(tone.r,lerpf(.31,.95,t),tone.b,1.)
				surface.set_color(leaf)
				surface.set_uv2(Vector2(.43*t,0.))
				surface.set_normal((up+side*k*.35+axis*(.2*t-.12)).normalized())
				surface.add_vertex(center+side*k*breadth-up*absf(k)*breadth*.24)
		for a in [0,1,2,0,2,3,13,16,14,14,16,15]:surface.add_index(first+a)
		for j in range(1,13,3):
			for k in 2:
				for a in [0,3,1,1,3,4]:surface.add_index(first+j+k+a)
	return surface.commit_to_arrays()
