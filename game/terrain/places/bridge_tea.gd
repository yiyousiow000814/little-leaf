extends RefCounted
# Remove the lower facade set only. Preserve upstairs sashes, quoins,
# entry jamb and the original threshold and its moving hardware.
const CUTS={
	84107:[[14,230],[2084,2094]],
	102059:[[0,36],[324,330]],
	105461:[[14,24]],
	106205:[[532,562],[792,822],[1062,1152]]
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

static func utility(geo):
	var v=geo[0].to_vector3_array()
	# Pole and crossarm are rigid. Preserve the three catenaries' sag,
	# leaving the other end fixed at the next support.
	var wires=62227*3
	for i in range(61942*3,62659*3):
		var p=v[i]
		var weight=1.
		if i>=wires:
			var k=(i-wires)%432
			# Twelve segments of twelve triangles, each with a cap.
			var j=floori(k/36.)
			var seg=roundi((v[i-k].x-p.x)/1.609)
			weight=clampf(seg,j,j+1)/12.
		v[i]=p+Vector3(.252,.05,-12.692)*weight
	geo[0]=v.to_byte_array()
