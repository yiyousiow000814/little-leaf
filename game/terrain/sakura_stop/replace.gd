extends RefCounted
## The original station is removed only in the B12 footprint.
static func grade(world,origin:Vector2i,im:Image):
	var clip=Rect2i(21197,13096,495,53).intersection(Rect2i(origin,Vector2i(769,769)))
	if not clip.has_area():return
	var lut=FileAccess.get_file_as_bytes("res://terrain/sakura_stop/formation.bin").to_float32_array()
	for x in range(clip.position.x,clip.end.x):
		for z in range(clip.position.y,clip.end.y):
			var at=Vector2i(x,z)-origin
			var pos=((x-21197)*53+z-13096)*2
			var weight=lut[pos+1]
			if weight<=0.:continue
			var base=world.height_at(x,z)
			im.set_pixelv(at,Color(lerpf(im.get_pixelv(at).r,lut[pos]-base,weight),0,0))

static func mask(source:String,offset:int,raw:Array):
	var hall=source.ends_with("/houses00.bin")
	var far=source=="atlas"
	var all=false
	var floor_top=hall and offset==17142
	if far:
		if offset not in [2581204,2696188]:return
	elif hall:
		all=offset in [0,14503,14756,17505,35178,36287,37361,43517,49252,49583,55739,61475]
		if not all and not floor_top and offset not in [18272613,18278888,18279159,18284501]:return
	elif source.ends_with("/town_traffic00.bin"):
		all=offset in [392354,401092]
		if not all and offset not in [3628,5720,1211669,1503031]:return
	elif source.ends_with("/fixtures00.bin"):
		if offset!=1145674:return
	else:return
	var start=0
	var cleaned=[PackedByteArray(),PackedByteArray(),PackedByteArray()]
	var v=raw[0].to_vector3_array()
	for j in range(0,v.size(),3):
		var p=(v[j]+v[j+1]+v[j+2])/3.
		var platform=p.x>=21382.9 and p.x<=21513.4 and p.z>=13097.9 and p.z<=13114.1 and p.y>40. and p.y<60.
		var house=(far or hall) and absf(p.x-21448)<14. and absf(p.z-13092.5)<7.6 and p.y>=45.
		if (floor_top and p.y>46.499) or (not floor_top and (all or platform or house)):
			if far:
				v[j+1]=v[j]
				v[j+2]=v[j]
				continue
			if j>start:copy_faces(raw,cleaned,start,j)
			start=j+3
	if far:
		raw[0]=v.to_byte_array()
	elif start:
		if start<v.size():copy_faces(raw,cleaned,start,v.size())
		for k in 3:raw[k]=cleaned[k]

static func copy_faces(raw,result,start,end):
	for k in 3:
		var stride=16 if k==2 else 12
		result[k].append_array(raw[k].slice(start*stride,end*stride))
