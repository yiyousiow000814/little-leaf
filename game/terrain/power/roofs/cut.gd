extends RefCounted
## Called by places after portal cuts. Match the entire original vertex
## sequence so a shifted stream never removes unrelated shell triangles.
var pages:={}

func _init():
	var path="res://terrain/power/roofs/cuts.json"
	if not FileAccess.file_exists(path):return
	var data:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(path))
	for path_key in data:
		var offsets:={}
		for k in data[path_key]:offsets[int(k)]=data[path_key][k]
		pages[path_key]=offsets

func _key(data:PackedByteArray)->String:
	var ctx:=HashingContext.new()
	ctx.start(HashingContext.HASH_SHA256)
	ctx.update(data)
	return ctx.finish().hex_encode()

func patch(source:String,offset:int,geometry:Array):
	if not pages.has(source) or not pages[source].has(offset):return
	var vertices:PackedByteArray=geometry[0]
	var points:=PackedVector3Array()
	var ranges:=[]
	for cut in pages[source][offset]:
		var start:=int(cut[0])
		var count:=int(cut[1])
		var key:=Vector3(cut[2],cut[3],cut[4])
		var end:=start+count
		if end*36>vertices.size() or vertices.decode_float(start*36)!=key.x or _key(vertices.slice(start*36,end*36))!=cut[5]:
			if points.is_empty():points=vertices.to_vector3_array()
			start=-1
			for i in range(0,points.size()-count*3+1,3):
				if points[i]!=key:continue
				if _key(vertices.slice(i*12,(i+count*3)*12))==cut[5]:
					start=i/3
					break
			if start<0:
				push_error("Check original roof rack %s@%d near %s"%[source,offset,key])
				return
		ranges.append(Vector2i(start,start+count))
	for channel in 3:
		var stride:=48 if channel==2 else 36
		var data:PackedByteArray=geometry[channel]
		var kept:=PackedByteArray()
		var last:=0
		for r in ranges:
			kept.append_array(data.slice(last,r.x*stride))
			last=r.y*stride
		if last<data.size():kept.append_array(data.slice(last))
		geometry[channel]=kept
