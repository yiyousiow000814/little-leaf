extends RefCounted

# The old tile pad protruded toward the end of the adjacent siding. Leave the
# track and its ties in place. Footpath uses the same mesh as the renderer.
static func fit(key:String, surface:Array):
	var v:PackedVector3Array = surface[Mesh.ARRAY_VERTEX]
	if key=="1972":
		# Keep the three structural aprons, remove only the disconnected tiles.
		if v.size()!=375:
			push_error("Recheck Forest yard apron layout")
			return
		# The third block is the personnel entry. Its old 1.17 m
		# landing overlapped the low siding outside the south wall.
		var south:=Vector3(-.3363,0.,.9417).normalized()
		var forest:=Vector3(4990.3,103.9,7776.6)
		for i in range(72,108):
			var depth:float=(v[i]-forest).dot(south)
			if depth>.39:v[i]-=south*(depth-.389)
		surface[Mesh.ARRAY_VERTEX]=v
		for attr in [Mesh.ARRAY_VERTEX,Mesh.ARRAY_NORMAL,Mesh.ARRAY_COLOR]:
			surface[attr] = surface[attr].slice(0,108)
		return
	if v.size()!=789:
		push_error("Recheck Leaf yard apron layout")
		return
	var axis:=Vector3(-.9024,0.,.431).normalized()
	var origin:=Vector3(8311.31,54.1,8354.65)
	for i in v.size():
		var u:float=(v[i]-origin).dot(axis)
		# Fit the existing tessellation to u=21..34.15. The unoccupied
		# interval beyond the rail end exceeds 9.80 m (half a coach).
		v[i]+=axis*((34.15-u)*(21.-11.603)/(34.15-11.603))
	surface[Mesh.ARRAY_VERTEX]=v
