extends RefCounted
## The meadow rail and its instanced post can be owned by different pages.
## Apply the same grade delta to both, including the shared 85/86 end.

static var _rows := {}

static func offsets() -> Dictionary:
	if _rows.is_empty():
		_rows = JSON.parse_string(FileAccess.get_file_as_string("res://terrain/depots/feet.json"))
	return _rows


static func fence(data: Array) -> void:
	var vertices: PackedVector3Array = data[1].to_vector3_array()
	var bases: PackedFloat32Array = data[7].to_float32_array()
	for row in offsets().posts:
		var anchor := Vector2(row[0],row[1])
		for i in range(0, bases.size(), 16):
			if Vector2(bases[i+3],bases[i+11]).distance_to(anchor) < .005:
				bases[i+7] += row[2]
		for i in vertices.size():
			var p := vertices[i]
			if Vector2(p.x,p.z).distance_to(anchor) < .042:
				vertices[i].y += row[2]
	data[1] = vertices.to_byte_array()
	data[7] = bases.to_byte_array()


static func equipment(data: Dictionary) -> void:
	for entry in offsets().equipment:
		var anchor := Vector2(entry[1],entry[2])
		for row in data.get(entry[0],[]):
			if Vector2(row[0],row[2]).distance_to(anchor) < .004:
				row[1] = entry[3]
				if entry[0]=="car":
					# The parking shoulder is now level.
					row[5] = 0.
					row[6] = 0.
				break
