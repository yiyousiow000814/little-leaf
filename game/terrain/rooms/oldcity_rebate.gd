extends RefCounted
## The pharmacy keeps the full door and the stone threshold. Tuck the
## redundant lower timber rebate beneath that sill to remove its thin lip.
static func fit(geometry: Array) -> void:
	var vertices: PackedVector3Array = geometry[0].to_vector3_array()
	var origin := Vector3(10125.081, 73.9, 10346.3998)
	var across := Vector3(-.0176, 0., .9998)
	var outward := across.cross(Vector3.UP)
	for j in vertices.size():
		var delta := vertices[j] - origin
		if delta.y <= 0. or delta.y > .0312: continue
		if absf(delta.dot(across)) > .621: continue
		if absf(delta.dot(outward) + .105) > .033: continue
		# The fixed step is at +17 mm. Keep this face 4 mm below,
		# distinct from the floor and clear of the opening door.
		vertices[j].y = origin.y + delta.y * .42
	geometry[0] = vertices.to_byte_array()
