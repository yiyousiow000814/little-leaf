extends RefCounted
## Apply full-object translations identically to collision and display.
var _index: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://terrain/places/cars_fix.json"))

func patch(path: String, offset: int, geometry: Array) -> Array:
	if not _index.has(path):
		return geometry
	var record = _index[path].get(str(offset))
	if not record:
		return geometry
	var points: PackedByteArray = geometry[0]
	if points.size() != int(record[0]):
		push_error("Rebuild cars_fix.json for " + path)
		return geometry
	var xyz := points.to_vector3_array()
	# Tilt the whole rigid car from its old road plane to the new one.
	# Shared trim, tires and painted normals keep their relative poses.
	var tilt := Basis.IDENTITY
	var center := Vector3.ZERO
	var normals := PackedVector3Array()
	if record.size() > 2:
		var pose = record[2]
		center = Vector3(pose[0],pose[1],pose[2])
		tilt = Basis(Vector3.BACK,pose[3]) * Basis(Vector3.LEFT,pose[4])
		normals = geometry[1].to_vector3_array()
	for move in record[1]:
		var delta := Vector3(move[2], move[4], move[3])
		for i in range(int(move[0])*3, int(move[1])*3):
			if not normals.is_empty():
				xyz[i] = center + tilt * (xyz[i] - center)
				normals[i] = tilt * normals[i]
			xyz[i] += delta
	if not normals.is_empty():
		geometry[1] = normals.to_byte_array()
	geometry[0] = xyz.to_byte_array()
	return geometry

# B31. These spans are in the live mesh after station, signal and lamp edits.
# Each row records the face interval, roof/bench prefix to remove for pole-only
# stops, translation from the current position, door ID and first survey point.
var clearances:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://terrain/places/door_clearance.json"))

func free_entrance(path:String, offset:int, geometry:Array):
	if not clearances.has(path):return
	var page=clearances[path].get(str(offset))
	if page==null:return
	var points:PackedByteArray=geometry[0]
	if points.size()!=36*int(page[0]):
		push_error("B31 recheck %s / %d"%[path,offset])
		return
	for span in page[1]:
		var at:=36*int(span[0])
		var start:=Vector3(points.decode_float(at),points.decode_float(at+4),points.decode_float(at+8))
		if start.distance_squared_to(Vector3(span[7],span[8],span[9]))>.000025:
			push_error("B31 changed stream at door "+span[6])
			return
	# Descending ranges keep earlier addresses stable. Preserve the original
	# post, enamel plate and markings together on narrow pavements.
	for span in page[1]:
		var first:=int(span[0])
		var drop:=int(span[2])
		for i in range((first+drop)*36,int(span[1])*36,12):
			points.encode_float(i,points.decode_float(i)+span[3])
			points.encode_float(i+4,points.decode_float(i+4)+span[4])
			points.encode_float(i+8,points.decode_float(i+8)+span[5])
		if drop>0:
			points=points.slice(0,first*36)+points.slice((first+drop)*36)
			for channel in [1,2]:
				var stride:=36 if channel==1 else 48
				var data:PackedByteArray=geometry[channel]
				geometry[channel]=data.slice(0,first*stride)+data.slice((first+drop)*stride)
	geometry[0]=points
