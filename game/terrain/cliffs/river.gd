extends RefCounted
## This single legacy water patch was fitted to both sides of a steep
## ravine. Retain the upper river. The lower channel flows over the new lip.
static func inlet(blocks:Array):
	var p=blocks[0].to_vector3_array()
	var kept=[PackedByteArray(),PackedByteArray(),PackedByteArray()]
	var stride=[12,12,16]
	for i in range(0,p.size(),3):
		if minf(p[i].y,minf(p[i+1].y,p[i+2].y))<35.1:continue
		for j in 3:
			kept[j].append_array(blocks[j].slice(i*stride[j],(i+3)*stride[j]))
	for j in 3:blocks[j]=kept[j]
