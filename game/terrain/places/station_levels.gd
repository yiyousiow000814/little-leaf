extends RefCounted

## Atlas hulls are independent of the detailed shop surfaces. This index
## addresses only their triangles, in the atlas builder's verified owner order.
static var pages: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://terrain/places/station_levels.json"))

static func distant(at: int, raw: PackedByteArray, plans: Dictionary) -> PackedByteArray:
	var page = pages.get(str(at))
	if page == null:
		return raw
	var points := raw.to_vector3_array()
	if points.size() != int(page[0]):
		push_error("Rebuild station levels after updating the world atlas")
		return raw
	for row in page[1]:
		var plan = plans.get(row[0])
		if plan == null:
			continue
		var delta: float = plan[2]
		var foot: float = plan[0].y - .1
		# Keep the buried plinth in the ground when raising the shop.
		# Match station_skin.west / cut, using only the original hull.
		for i in range(int(row[1]), int(row[2])):
			if delta < 0. or points[i].y >= foot:
				points[i].y += delta
	return points.to_byte_array()
