extends SceneTree
func _initialize():
	var obj=preload("res://terrain/hand/city_courses.gd").new()
	obj.reserve([],Texture2DArray.new())
	var counts=0
	var doors=preload("res://terrain/places/entries.gd").new()
	var moving={}
	var attached=0
	var removed=0
	var walls=0
	for source in obj.plaster:
		var f=FileAccess.open("res://"+source,FileAccess.READ)
		doors.patch(source,-1,[],moving,0)
		var records = obj.plaster[source].duplicate()
		records.merge(doors.banks[source][3])
		for key in records:
			if not obj.plaster[source].has(key):
				doors.patch(source,key,[PackedByteArray(),PackedByteArray(),PackedByteArray()],moving,0)
				continue
			f.seek(key)
			var d=[]
			for i in 3:
				var n=f.get_32()
				d.append(f.get_buffer(f.get_32()).decompress(n,FileAccess.COMPRESSION_DEFLATE))
			d=doors.patch(source,key,d,moving,0)
			var hits=preload("res://terrain/hand/coast_plaster.gd").fit(d)
			if hits==0:continue
			assert(d[0].size()==d[1].size() and d[0].size()*4==d[2].size()*3)
			counts+=hits
			walls+=1
	for key in moving:
		var leaf=moving[key][1][0]
		var previous=leaf[0].size()
		var stripped=preload("res://terrain/hand/coast_plaster.gd").fit(leaf,true)
		if stripped:
			attached+=1
			removed+=stripped
			assert(previous-leaf[0].size()==36*stripped)
			assert(leaf[0].size()==leaf[1].size() and leaf[0].size()*4==leaf[2].size()*3)
			assert(preload("res://terrain/hand/coast_plaster.gd").fit(leaf,true)==0)
	print("walls ",walls," chips ",counts," doors ",moving.size()," affected ",attached," fragments ",removed)
	quit(0 if attached>0 and walls>0 else 1)
