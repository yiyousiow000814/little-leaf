extends RefCounted
## Station frontage, keyed by the owner and exact source archive row.
## The original moving door bank and shop layouts are independent.
var index: Dictionary = {}
var stream: FileAccess
var base: int


func _init():
	stream = FileAccess.open("res://terrain/places/station_detail.bin", FileAccess.READ)
	if not stream: return
	index = JSON.parse_string(stream.get_buffer(stream.get_32()).get_string_from_utf8())
	base = stream.get_position()


func owns(source: String, offset: int) -> bool:
	return index.has(source) and index[source].has(str(offset))


func kind(source: String, offset: int) -> String:
	if not owns(source,offset):return ""
	return index[source][str(offset)][0]


func patch(source: String, offset: int, geometry: Array) -> Array:
	if not owns(source,offset):return geometry
	var row = index[source][str(offset)]
	if row[2] < 0:return geometry
	stream.seek(base+int(row[2]))
	# Replace the placeholder plaques and stiff cloth hems with their
	# dimensioned versions. The replace list is in source vertex coordinates,
	# so opening a door or trimming a jamb cannot shift a triangle number.
	var cuts: int = stream.get_32()
	if cuts:
		var remove := {}
		for center in stream.get_buffer(cuts*12).to_vector3_array():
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
		geometry = keep
	for j in 3:
		var size := stream.get_32()
		var compressed := stream.get_buffer(stream.get_32())
		if size>0:geometry[j].append_array(compressed.decompress(size,FileAccess.COMPRESSION_DEFLATE))
	return geometry
