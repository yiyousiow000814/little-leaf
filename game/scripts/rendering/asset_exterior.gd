extends RefCounted
## An opted-in exterior still owns exactly one world transform and painter slot.
## A failed selection leaves the caller's original sprite intact. Only a trusted
## offline plan for the same atlas can request linear, non-mipmapped pieces.

static func select(enabled: bool, original: Sprite2D, plan: Dictionary, digest: String) -> Node2D:
	if not enabled or digest.length() != 64 or plan.get("sha256") != digest:
		return original
	if not original.region_enabled or original.centered or original.texture == null:
		return original
	var region := original.region_rect
	var bounds := Rect2(Vector2.ZERO, region.size)
	if region.size != Vector2(plan.get("width", 0), plan.get("height", 0)):
		return original
	var parts = plan.get("parts")
	if not parts is Array or parts.is_empty() or parts.size() > 64:
		return original
	var cuts: Array[Rect2] = []
	for values in parts:
		if not values is Array or values.size() != 4:
			return original
		for value in values:
			if not (value is int or value is float) or not is_finite(value) or value != floor(value):
				return original
		var cut := Rect2(values[0], values[1], values[2], values[3])
		if not cut.has_area() or not bounds.encloses(cut):
			return original
		for previous in cuts:
			if previous.intersects(cut):
				return original
		cuts.append(cut)

	var group := Node2D.new()
	group.transform = original.transform
	for cut in cuts:
		var part := Sprite2D.new()
		part.texture = original.texture
		part.material = original.material
		part.centered = false
		part.region_enabled = true
		part.region_filter_clip_enabled = original.region_filter_clip_enabled
		part.region_rect = Rect2(region.position + cut.position, cut.size)
		part.offset = cut.position
		group.add_child(part)
	return group
