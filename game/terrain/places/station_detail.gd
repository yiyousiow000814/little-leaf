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


# The owner key survives moving a complete shop. No camera-dependent tags.
static var paint_schedule:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://terrain/places/station_paint.json"))

func _finish(row,geometry:Array):
	var schedule=paint_schedule.get(str(int(row[1])))
	if not schedule:return
	var v:PackedVector3Array=geometry[0].to_vector3_array()
	var c:PackedColorArray=geometry[2].to_color_array()
	var ivory=Color(schedule.wall)
	ivory.a=.12
	var paint=Color(schedule.paint).to_rgba32()
	var anchor=Vector2(schedule.origin[0],schedule.origin[1])
	var inward=Vector2(schedule.inside[0],schedule.inside[1])
	var z=float(schedule.ground)
	var cloth=[]
	for tone in schedule.cloth:cloth.append(Color(tone).to_rgba32())
	for i in range(0,v.size(),3):
		var p=(v[i]+v[i+1]+v[i+2])/3.
		var rgba=c[i].to_rgba32()
		if row[0]=="Walls":
			if p.y>z+3.2:continue
			# facades5.wall spans the opening with 400 mm returns. The
			# small coloured frames never run the full reveal depth.
			var reveal=false
			for j in 3:
				var delta=v[i+j]-v[i+(j+1)%3]
				if absf(delta.y)<.001 and absf(delta.length()-.4)<.002:reveal=true
			if rgba==0xe8ddc5ff or reveal:
				for j in 3:c[i+j]=ivory
			elif rgba==paint:
				# Dark rebate visible only in the five-millimetre gap.
				for j in 3:c[i+j].a=.28
		else:
			if p.y>z+3.14:continue
			var depth=(Vector2(p.x,p.z)-anchor).dot(inward)
			if rgba in cloth and depth<-.045 and p.y-z>2.15:
				for j in 3:c[i+j].a=.66
			elif rgba==paint and absf(depth+.0295)<.002:
				for j in 3:c[i+j].a=.45
	geometry[2]=c.to_byte_array()


# Move only the corrected fixture tent triangles to a two-sided material.
# These three append ranges are baked ahead of the market fruit.
const CLOTH={10535530:243,12109950:79,12416434:359}
func tent(source:String,offset:int,geometry:Array,forest:Dictionary,slot:int):
	if source!="town/leaf/fixtures00.bin" or not CLOTH.has(offset):return
	var count:int=CLOTH[offset]*3
	var cursor=base+int(index[source][str(offset)][2])
	cursor+=4+snapshot.decode_u32(cursor)*12
	var market=geometry[0].size()/12-snapshot.decode_u32(cursor)/12
	var ink:PackedColorArray=geometry[2].slice(market*16,(market+count)*16).to_color_array()
	var points:PackedVector3Array=geometry[0].slice(market*12,(market+count)*12).to_vector3_array()
	# The two adjacent fixture awnings were centred on the old street
	# markers. Set their struts on the solid piers beyond the new windows.
	# A canopy can be split across cells, so move complete triangles.
	for k in range(0,count,3):
		var center=(points[k]+points[k+1]+points[k+2])/3.
		for key in ["17449","17450"]:
			var schedule=paint_schedule[key]
			var anchor=Vector2(schedule.origin[0],schedule.origin[1])
			if anchor.distance_squared_to(Vector2(center.x,center.z))>10.:continue
			var inward=Vector3(schedule.inside[0],0,schedule.inside[1])
			var right=inward.cross(Vector3.UP)
			for j in range(k,k+3):
				points[j]+=right*(.192 if key=="17449" else -.382)
				var depth=(points[j]-Vector3(anchor.x,0,anchor.y)).dot(inward)
				# Keep the upper brace clear of the draped cloth along the pitch.
				if roundi(ink[j].r*255.)==55 and points[j].y-schedule.ground>2.23:
					points[j].y-=.046
				if depth>-.2:
					points[j]+=inward*(.041 if key=="17449" else .075)
			break
	for i in ink.size():
		var red=roundi(ink[i].r*255.)
		if red in [55,81]:continue
		var tone=Color("7674a8") if red in [102,106] else Color("afa7d4") if red in [120,125] else ink[i]
		tone.a=.66
		ink[i]=tone
	if not forest.has(slot):forest[slot]=[PackedByteArray(),PackedByteArray(),PackedByteArray()]
	for j in 3:
		var stride=16 if j==2 else 12
		var src:PackedByteArray=geometry[j]
		var lo=market*stride
		var hi=(market+count)*stride
		forest[slot][j].append_array(ink.to_byte_array() if j==2 else points.to_byte_array() if j==0 else src.slice(lo,hi))
		geometry[j]=src.slice(0,lo)+src.slice(hi)


# Recut only visual chair rails, after _seat_flights. Keep all survey
# row indices, including those in the collision table, unchanged.
static func wainscot(id:String,rows:PackedFloat32Array)->PackedFloat32Array:
	var plan=paint_schedule.get(id)
	if not plan or plan.dado.is_empty():return rows
	var adjusted=PackedFloat32Array()
	var dye=PackedFloat32Array()
	var last=0
	for k in range(0,rows.size()-20,20):
		if absf(rows[k+7]-.46325)>.0001 or absf(rows[k+5]-.9265)>.0001:continue
		if absf(rows[k+25]-.047)>.0001 or absf(rows[k+27]-.95)>.0001:continue
		dye=rows.slice(k+12,k+20)
		adjusted.append_array(rows.slice(last,k))
		last=k+40
	if dye.is_empty():return rows
	adjusted.append_array(rows.slice(last))
	for part in plan.dado:
		var along=part[0]=="S" or part[0]=="N"
		var pos=part[1]
		var span=part[3]-part[2]
		var mid=(part[2]+part[3])*.5
		for cap in [false,true]:
			var h=.047 if cap else part[4]-.0235
			var depth=.031 if cap else .026
			var z=part[4] if cap else h*.5
			var width=span if along or not cap else span-.005
			if along:adjusted.append_array(PackedFloat32Array([width,0,0,mid,0,h,0,z,0,0,depth,-pos]))
			else:adjusted.append_array(PackedFloat32Array([0,0,depth,pos,0,h,0,z,-width,0,0,-mid]))
			dye[3]=(14. if cap else 15.)/255.
			adjusted.append_array(dye)
	return adjusted


func patch(source: String, offset: int, geometry: Array) -> Array:
	if not owns(source,offset):return geometry
	var row = index[source][str(offset)]
	if row[0]=="Walls":
		_seat_sills(geometry)
		_finish(row,geometry)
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
	if row[0]=="Timber":_finish(row,geometry)
	return geometry
