extends RefCounted
# Original Huwei home streams. Keep the joinery, remove the closed
# serving panel and outer facing before fitting the open counter.
const CUTS={
 298081:[[150,222],[1136,1146],[1596,1606],[1706,1708],[1709,1711],[1715,1716]],
 315194:[[24,36]],317205:[[14,24]],318324:[[0,178]]
}
static func open(key,geo):
	if not CUTS.has(key):return
	for j in 3:
		var stride=48 if j==2 else 36
		var keep=PackedByteArray()
		var at=0
		for cut in CUTS[key]:
			keep.append_array(geo[j].slice(at,cut[0]*stride))
			at=cut[1]*stride
		keep.append_array(geo[j].slice(at))
		geo[j]=keep

static func retire_canopy(geo):
	var v=geo[0].to_vector3_array()
	for i in range(0,v.size(),3):
		if Vector2(v[i].x-5886.8013,v[i].z-5858.3877).length_squared()<.00001:
			for j in 3:
				var stride=16 if j==2 else 12
				geo[j]=geo[j].slice(0,i*stride)+geo[j].slice((i+678*3)*stride)
			return
