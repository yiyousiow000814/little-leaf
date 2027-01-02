extends RefCounted

# Remove only the three replaced stalls. Parking and lighting edits upstream
# shrink these shared streams, so identify the first post by its foot.
static func retire(key:int,geometry:Array)->bool:
	var props := key == 24343910
	var start := 0
	var count := 1040
	if props:
		count = 4791
		var positions=geometry[0].to_vector3_array()
		start=-1
		for tri in range(33574):
			if positions[tri*3].distance_squared_to(Vector3(10689.998,66.378365,6815.249))<.00001:
				start=tri
				break
		if start<0:
			push_error("Dongcha stall group moved")
			return false
	for j in 3:
		var stride=48 if j==2 else 36
		geometry[j]=geometry[j].slice(0,start*stride)+geometry[j].slice((start+count)*stride)
	return props
