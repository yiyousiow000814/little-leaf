extends SceneTree
const Plaster = preload("res://terrain/hand/coast_plaster.gd")

# Independently compare every non-chip triangle in order. A replacement
# wedge with a different colour must fail even if no old chip colour remains.
func check(data:Array) -> int:
	var before = data.duplicate()
	var removed = Plaster.remove_chips(data)
	var colors = before[2].to_color_array()
	var kept = 0
	for i in range(0,colors.size(),3):
		if colors[i].to_html(false)=="c4ae88" and colors[i]==colors[i+1] and colors[i]==colors[i+2]:
			continue
		if removed:
			for channel in 3:
				var stride = 16 if channel==2 else 12
				assert(before[channel].slice(i*stride,(i+3)*stride)==data[channel].slice(kept*stride,(kept+3)*stride))
		kept+=3
	assert(kept+removed*3==colors.size())
	assert(data[0].size()==kept*12 and data[1].size()==kept*12 and data[2].size()==kept*16)
	if not removed:assert(before==data)
	assert(Plaster.remove_chips(data)==0)
	return removed

func _initialize():
	# Remain meaningful after the source archive is regenerated without chips.
	var paint = PackedColorArray()
	for tint in ["c4ae88","e8dcc4","c4ae88","c4ae88","245567","c4ae88"]:
		for vertex in 3:paint.append(Color(tint))
	var coords = PackedVector3Array()
	for i in paint.size():coords.append(Vector3(i,0,0))
	var example = [coords.to_byte_array(),coords.to_byte_array(),paint.to_byte_array()]
	if check(example)!=4:
		quit(1)
		return
	var obj=preload("res://terrain/hand/city_courses.gd").new()
	obj.reserve([],Texture2DArray.new())
	var counts=0
	var doors=preload("res://terrain/places/entries.gd").new()
	var moving={}
	var attached=0
	var removed=0
	var walls=0
	var sills:=0
	for source in obj.plaster:
		var f=FileAccess.open("res://"+source,FileAccess.READ)
		doors.patch(source,-1,[],moving,0)
		var records = obj.plaster[source].duplicate()
		records.merge(doors.banks[source][3])
		for key in records:
			f.seek(key)
			var d=[]
			for i in 3:
				var n=f.get_32()
				d.append(f.get_buffer(f.get_32()).decompress(n,FileAccess.COMPRESSION_DEFLATE))
			d=doors.patch(source,key,d,moving,0)
			var tail=d[0].size()/12
			while tail>=30 and d[2].slice((tail-1)*16,tail*16).to_color_array()[0].to_html(false)=="ae9272":
				var last=d[0].slice((tail-30)*12,tail*12).to_vector3_array()
				var end=d[1].slice((tail-30)*12,tail*12).to_vector3_array()
				tail-=30
				assert(last.size()==30 and end.size()==30)
				for j in range(0,30,3):
					var face=(last[j+1]-last[j]).cross(last[j+2]-last[j]).normalized()
					assert(face.dot(end[j])<-.98)
				assert(absf(last[7].y-last[0].y-.053)<.0002)
				sills+=1
			var hits=check(d)
			if hits==0:continue
			assert(d[0].size()==d[1].size() and d[0].size()*4==d[2].size()*3)
			counts+=hits
			walls+=1
	for key in moving:
		var leaf=moving[key][1][0]
		var stripped=check(leaf)
		if stripped:
			attached+=1
			removed+=stripped
	print("fixed thresholds ",sills)
	assert(sills>0)
	print("walls ",walls," chips ",counts," doors ",moving.size()," affected ",attached," fragments ",removed)
	quit(0 if moving.size()>0 and not obj.plaster.is_empty() else 1)
