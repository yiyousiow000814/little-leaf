extends RefCounted
## Finish the original facades5.jamb() trim on the place-stream worker.
## This runs before the door bank splits moving panels from fixed geometry.
## Each return used to lie exactly on the plaster, from depth 0 to 140 mm.
const LEFT := [1,2,5,6,7,8,9,10,11,30,33,34]
const RIGHT := [12,15,16,18,19,20,21,22,23,31,32,35]
const HEAD := [1,4,5,7,10,11,13,16,17,19,22,23,24,26,27,30,31,32,33,34,35]
var catalog := {}

func _init():
	var fp := FileAccess.open("res://terrain/places/jambs.bin", FileAccess.READ)
	var size := fp.get_32()
	var data := fp.get_buffer(fp.get_length()-4).decompress(size,FileAccess.COMPRESSION_DEFLATE)
	catalog = JSON.parse_string(data.get_string_from_utf8())

func fit(path: String, offset: int, geometry: Array, edges: Array) -> Array:
	var raw: PackedByteArray = geometry[0]
	if not catalog.has(path):return geometry
	var record = catalog[path].get(str(offset))
	if not record:return geometry
	if int(record[0])!=raw.size():
		push_error("Refresh tools/country/jambs.py after updating "+path)
		return geometry
	var v := raw.to_vector3_array()
	var strip := PackedVector3Array()
	var normals := PackedVector3Array()
	var paint := PackedColorArray()
	var c: PackedColorArray = geometry[2].to_color_array()
	for i in range(1,record.size()):
		var k := int(record[i])
		# Only change the inner edge. Preserve original paint, footprint,
		# outer contour and the contact between the three pieces of trim.
		var tall := v[k+1].y-v[k].y>1.8
		var along := (v[k+12]-v[k+2]).normalized()*(.019 if tall else .012)
		var drop := .04 if tall else .012
		for j in LEFT:v[k+j]+=along
		for j in RIGHT:v[k+j]-=along
		for j in HEAD:v[k+j].y-=drop
		# A cut section needs a back edge. Without this small rebated lip,
		# the severed tips of the original glass bars show through the head.
		var inner := (v[k+8]-v[k+6]).normalized()
		var corner := along.normalized()*.003+along
		var lift := Vector3.UP*(drop+.003)
		for edge in [[v[k+8],v[k+7],-corner],[v[k+19],v[k+20],corner],
				[v[k+34]-corner,v[k+35]+corner,lift]]:
			var base: Vector3 = edge[0]
			var end: Vector3 = edge[1]
			var lip: Vector3 = edge[2]
			for pt in [base,end,end+lip,base,end+lip,base+lip]:
				strip.append(pt)
				normals.append(inner)
				paint.append(c[k+6])
	# Keep the original triangle counts for all downstream cut banks.
	edges.append_array([strip.to_byte_array(),normals.to_byte_array(),paint.to_byte_array()])
	geometry[0]=v.to_byte_array()
	return geometry
