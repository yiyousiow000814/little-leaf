extends RefCounted
## #740 3a768287. 小叶镇/地图/小物件.geojson and 共用/火车加宽/月台边.json.
## Apply before slicing the old platform. Walking collision uses these same vertices.
static func align(raw: Array) -> void:
	var vertices: PackedVector3Array = raw[0].to_vector3_array()
	if vertices.size() != 4451 * 3:
		push_error("Recheck small-leaf lift frame ranges after rebaking the station")
		return
	_shaft(vertices, 3711, 66.37, 65.08, Vector3.ZERO)
	# The island platform falls towards its western track. Door centre is
	# 65.401 on the paving, west jamb is lower again. Bed below both ends.
	_shaft(vertices, 3807, 66.06, 65.401, Vector3(-1.66, 0., -.01), .065)
	raw[0] = vertices.to_byte_array()


static func _shaft(v: PackedVector3Array, start: int, old: float, deck: float, delta: Vector3, depth := .008) -> void:
	# Eight boxes: shaft, four jambs, cap, door and centre seam. Keep the
	# bridge landing and cap fixed vertically. Sink bottom faces into the
	# pavement slightly to avoid a second horizontal surface at floor level.
	for i in range(96 * 3):
		var at := start * 3 + i
		var point := v[at] + delta
		if absf(point.y - old) < .001:
			point.y = deck - depth
		elif i >= 72 * 3:
			point.y += deck - old
		v[at] = point
