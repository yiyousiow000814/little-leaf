extends RefCounted
# Cut only the obsolete shopfront. Remaining joinery includes the working door.
const CUTS={
 546656:[[158,302],[1310,1330],[1425,1427],[1428,1431],[1437,1438]],
 560785:[[24,48]],563179:[[30,32],[33,35],[39,40]],
 564751:[[0,80],[96,120],[560,580],[1312,1640]],
 92253:[[0,64],[96,110],[1406,1418],[1436,1448]]
}
const SURFACES={563179:0,91350:0,581360:1,581866:1,105428:1,
 563864:2,581649:2,91801:2,105590:2}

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

static func clear_pavement(geo):
	var v=geo[0].to_vector3_array()
	for i in range(0,v.size(),3):
		if Vector2(v[i].x-10094.715,v[i].z-8615.471).length_squared()<.00001:
			for j in 3:
				var stride=16 if j==2 else 12
				geo[j]=geo[j].slice(0,i*stride)+geo[j].slice((i+965*3)*stride)
			return
