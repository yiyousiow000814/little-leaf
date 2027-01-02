extends RefCounted
## Use the same opaque slabs as the interior renderer. A district may also
## contain open yards, atriums or narrow wings between its facade bounds.
## Never clip the rain to the outer bounding rectangle of a whole building.

static func panels(data: PackedByteArray) -> Array[AABB]:
	var end := 4 + data.decode_u32(0)
	var count := int(JSON.parse_string(data.slice(4,end).get_string_from_utf8())[0][0])
	var slabs: Array[AABB] = []
	# interior_bake.flat emits opaque ceiling boards in the box batch.
	# Their 53 mm section distinguishes them from floors, beams and furniture.
	for i in count:
		var k := end + 80 * i
		if not is_equal_approx(data.decode_float(k+20), .053):continue
		if data.decode_float(k+8)!=0. or data.decode_float(k+32)!=0.:continue
		var size := Vector2(data.decode_float(k), data.decode_float(k+40))
		var top := data.decode_float(k+28) + .053 * .5
		if size.x <= 0. or size.y <= 0. or top < 2.:continue
		var center := Vector2(data.decode_float(k+12), data.decode_float(k+44))
		var start := center - size * .5
		var slab := AABB(Vector3(start.x,0,start.y), Vector3(size.x,top,size.y))
		var redundant := false
		for j in range(slabs.size()-1, -1, -1):
			if slabs[j].grow(.001).encloses(slab):
				redundant = true
				break
			if slab.grow(.001).encloses(slabs[j]):
				slabs.remove_at(j)
		if not redundant:slabs.append(slab)
	return slabs

static func register(district, drops):
	# No extra file reads in dry weather. During rain read each current
	# payload once on entry, including overrides from stair/entry fixes.
	for plan in district.index:
		var house: Node3D = district.occupants.get(plan[0])
		if house == null or house.has_meta(&"ceiling_cover"):continue
		house.set_meta(&"ceiling_cover",true)
		for slab in panels(district._payload(plan)):
			var anchor := Node3D.new()
			var mid := slab.get_center()
			anchor.position = Vector3(mid.x,0,mid.z)
			house.add_child(anchor)
			drops.shelter(anchor, Vector2(slab.size.x,slab.size.z), slab.end.y)
