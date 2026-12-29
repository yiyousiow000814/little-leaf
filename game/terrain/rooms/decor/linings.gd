extends RefCounted
## Upper-storey rooms use their own inner wall datum. Keep the surveyed
## street face at depth zero, carrying glazing and jamb returns with it.
static var files: Dictionary = {}

static func fit(path: String, offset: int, parts: Array, trim: Array):
	if not path.begins_with("town/leaf/houses"):return
	if files.is_empty():
		files=JSON.parse_string(FileAccess.get_file_as_string("res://terrain/rooms/decor/linings.json"))
	var plan=files.get(path,{}).get(str(offset))
	if not plan:return
	var origin=Vector3(plan[1],plan[2],plan[3])
	var into=Vector3(plan[4],0,plan[5]).normalized()
	for stream in [parts,trim]:
		if stream.is_empty():continue
		var xyz: PackedVector3Array=stream[0].to_vector3_array()
		for i in range(0,xyz.size(),3):
			var a=xyz[i]-origin
			var b=xyz[i+1]-origin
			var c=xyz[i+2]-origin
			if minf(a.y,minf(b.y,c.y))<-.002:continue
			var far=maxf(a.dot(into),maxf(b.dot(into),c.dot(into)))
			if far>.403 or far<.002:continue
			for k in range(i,i+3):
				var d=(xyz[k]-origin).dot(into)
				if d>.002:xyz[k]+=into*(d*(plan[6]-1.))
		stream[0]=xyz.to_byte_array()
