extends RefCounted
## Tight bounds of every high-detail triangle, in its piece's coordinate system.
## The source bounds include the empty air between long, diverging boughs.
var lo:PackedVector3Array
var hi:PackedVector3Array

func read(f:FileAccess, piece:Dictionary, leaves):
	var n:=f.get_32()
	lo=f.get_buffer(12*n).to_vector3_array()
	hi=f.get_buffer(12*n).to_vector3_array()
	# Keep the original leaf distance test independent of bare branch bounds.
	for group in piece.b.get("簇",{}).values():
		var cells=leaves.entries[int(group[0])]
		lo.append_array(cells.lo)
		hi.append_array(cells.hi)

func near(eye:Vector3, reach:float)->bool:
	# Margin covers branch wind and the sub-metre camera movement between checks.
	var r2:=reach*reach
	for i in lo.size():
		if eye.distance_squared_to(eye.clamp(lo[i],hi[i]))<r2:return true
	return lo.is_empty()
