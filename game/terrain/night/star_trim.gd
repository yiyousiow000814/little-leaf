extends RefCounted
## Only replaced shop signs in the west block. The original numbered door
## plaques, entry lamps, awnings, street lights and neighboring signs stay.
# Each old cabinet is 12 box triangles + 4 colour faces at the tail of Walls.
# Earlier triangle offsets used by the door bank must remain unchanged.
const CASES = {
	565480:[1167,16],582986:[1579,16],623230:[1789,16],645551:[2367,32],
	691377:[2543,32],770914:[1729,16],796468:[2501,16],827141:[3851,32],
}

static func cases(offset:int,raw:Array):
	if not CASES.has(offset):return
	var span=CASES[offset]
	if raw[0].size()!=span[0]*36:return
	for i in 3:
		raw[i].resize((span[0]-span[1])*(48 if i==2 else 36))


# Companion art in marks.bin, six vertices per quad.
const PRINTS={
	34:[[46,48]], # the small case replaced on 7275
	22:[[430,432],[433,437],[467,474]],
	47:[[298,302],[313,320],[321,325],[326,328],[340,347]]
}

static func prints(chunk:int,surfaces:Array):
	if not PRINTS.has(chunk):return
	for channel in [Mesh.ARRAY_VERTEX,Mesh.ARRAY_COLOR,Mesh.ARRAY_TEX_UV,Mesh.ARRAY_TEX_UV2]:
		var src=surfaces[channel]
		var sliced=src.slice(0,0)
		var start=0
		for span in PRINTS[chunk]:
			sliced.append_array(src.slice(start,span[0]*6))
			start=span[1]*6
		sliced.append_array(src.slice(start))
		surfaces[channel]=sliced


static func former_light(p:Vector3) -> bool:
	if p.x<25024. or p.x>25085.:return false
	for centre in [Vector3(25084.11,17.858,10576.377),Vector3(25036.11,17.458,10583.474),Vector3(25025.56,17.658,10576.423)]:
		if p.distance_squared_to(centre)<.001:return true
	return false
