extends RefCounted
## The original coastal archives baked a second, triangular skin over the
## lime. Remove it after the indexed door cuts, including fragments assigned
## to a leaf. The plaster itself keeps the trowel finish from surface_life.
const CHIP = 0xc4ae88

static func remove_chips(data:Array) -> int:
	if data.is_empty() or data[0].is_empty():
		return 0
	var colors:PackedColorArray = data[2].to_color_array()
	var keep = [PackedByteArray(),PackedByteArray(),PackedByteArray()]
	var start := 0
	var removed := 0
	for i in range(0,colors.size(),3):
		if colors[i].to_rgba32() >> 8 != CHIP:
			continue
		if colors[i+1] != colors[i] or colors[i+2] != colors[i]:
			continue
		if start < i:
			for c in 3:
				var stride := 16 if c==2 else 12
				keep[c].append_array(data[c].slice(start*stride,i*stride))
		start = i+3
		removed += 1
	if removed:
		for c in 3:
			var stride := 16 if c==2 else 12
			keep[c].append_array(data[c].slice(start*stride))
			data[c] = keep[c]
	return removed
