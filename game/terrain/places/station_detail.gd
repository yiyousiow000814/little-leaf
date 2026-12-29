extends RefCounted
## Station frontage, keyed by the owner and exact source archive row.
## The original moving door bank and shop layouts are independent.
var index: Dictionary = {}
var snapshot: PackedByteArray
var base: int


func _init():
	# Keep offsets and geometry from one generation, even during a rebake.
	snapshot = FileAccess.get_file_as_bytes("res://terrain/places/station_detail.bin")
	base = 4 + snapshot.decode_u32(0)
	index = JSON.parse_string(snapshot.slice(4,base).get_string_from_utf8())


func owns(source: String, offset: int) -> bool:
	return index.has(source) and index[source].has(str(offset))


func kind(source: String, offset: int) -> String:
	if not owns(source,offset):return ""
	return index[source][str(offset)][0]


# The timber deck of the adjacent shop meets the plinth in the same
# vertical plane. Recess only its first 125 mm slab, before any vertex cuts.
static func fit_deck(source: String, offset: int, geometry: Array):
	if source != "town/leaf/houses01.bin" or offset != 2590975:return
	var v: PackedVector3Array = geometry[0].to_vector3_array()
	if v.size() != 398*3 or absf(v[6].y-v[0].y-.125)>.0001:return
	var center := (v[0]+v[2])*.5
	for i in 36:
		var delta := center-v[i]
		delta.y=0
		v[i]+=delta.normalized()*.022
	geometry[0]=v.to_byte_array()


# The 400 mm deep front and rear plaster reveals share the top plane
# of the stone base. Seat the finish just above it, below the room floor.
static func _seat_thresholds(v: PackedVector3Array):
	if v.is_empty():return
	var level := v[0].y
	for p in v:level=minf(level,p.y)
	for k in range(0,v.size(),3):
		if v[k].y!=level or v[k+1].y!=level or v[k+2].y!=level:continue
		var a:=v[k].distance_to(v[k+1])
		var b:=v[k+1].distance_to(v[k+2])
		var c:=v[k+2].distance_to(v[k])
		if absf(minf(a,minf(b,c))-.4)>.002:continue
		var width:=a+b+c-minf(a,minf(b,c))-maxf(a,maxf(b,c))
		if absf(width-.9)>.002 and absf(width-1.05)>.002:continue
		for j in 3:v[k+j].y+=.0025


# facades5.window put the 270 mm sill top on the plaster return, with
# 150 mm of overlap behind the wall face. Match the top and its attached
# 90 mm fascia as a pair. Seat the board just under the reveal, leaving
# the fixed exterior moulding and the vertex order of the paint bank intact.
static func _seat_sills(geometry: Array):
	var v: PackedVector3Array = geometry[0].to_vector3_array()
	_seat_thresholds(v)
	for k in range(0,v.size()-11,3):
		if v[k] != v[k+10] or v[k+2] != v[k+7]:continue
		if v[k+1] != v[k+5] or v[k] != v[k+3] or v[k+2] != v[k+11]:continue
		if v[k].y != v[k+1].y or v[k].y != v[k+2].y or v[k].y != v[k+4].y:continue
		if absf(v[k].y - v[k+6].y - .09) > .0001:continue
		# linings.fit has already shortened the buried part upstairs;
		# the outdoors overhang is still 120 mm on all twelve façades.
		var depth := v[k+1].distance_to(v[k+2])
		if depth < .135 or depth > .272:continue
		# Leave a short buried overlap to close the joint on rotated shells.
		var inset = (v[k+1]-v[k+2]).normalized()*.13
		v[k+1] = v[k+2]+inset
		v[k+5] = v[k+1]
		v[k+4] = v[k]+inset
		for j in [0,1,2,3,4,5,7,10,11]:v[k+j].y-=.004
	geometry[0]=v.to_byte_array()


func patch(source: String, offset: int, geometry: Array) -> Array:
	if not owns(source,offset):return geometry
	var row = index[source][str(offset)]
	if row[0]=="Walls":_seat_sills(geometry)
	if row[2] < 0:return geometry
	var cursor=base+int(row[2])
	# Replace the placeholder plaques and stiff cloth hems with their
	# dimensioned versions. The replace list is in source vertex coordinates,
	# so opening a door or trimming a jamb cannot shift a triangle number.
	var cuts: int = snapshot.decode_u32(cursor)
	cursor+=4
	if cuts:
		var remove := {}
		for center in snapshot.slice(cursor,cursor+cuts*12).to_vector3_array():
			remove[center] = true
		var points: PackedVector3Array = geometry[0].to_vector3_array()
		var keep := [PackedByteArray(), PackedByteArray(), PackedByteArray()]
		var start := 0
		for i in range(0,points.size(),3):
			var center = (points[i]+points[i+1])+points[i+2]
			if not remove.has(center):continue
			for j in 3:
				var stride = 16 if j==2 else 12
				if start<i:keep[j].append_array(geometry[j].slice(start*stride,i*stride))
			start=i+3
		for j in 3:
			var stride = 16 if j==2 else 12
			if start<points.size():keep[j].append_array(geometry[j].slice(start*stride))
		cursor+=cuts*12
		geometry = keep
	for j in 3:
		var size := snapshot.decode_u32(cursor)
		var length := snapshot.decode_u32(cursor+4)
		var compressed := snapshot.slice(cursor+8,cursor+8+length)
		cursor+=8+length
		if size>0:geometry[j].append_array(compressed.decompress(size,FileAccess.COMPRESSION_DEFLATE))
	return geometry
