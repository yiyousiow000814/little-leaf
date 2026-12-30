extends RefCounted
## Preview until the route ends on #740 agree with the continuous world.
static func enabled():
	return "--sakura-stop" in OS.get_cmdline_user_args()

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

static func between(x):
	return x>=21298. and x<=21638.

static func trim_track(a,origin):
	var v=a[Mesh.ARRAY_VERTEX]
	var n=a[Mesh.ARRAY_NORMAL]
	var c=a[Mesh.ARRAY_COLOR]
	var ids=a[Mesh.ARRAY_INDEX]
	var keep=PackedInt32Array()
	for i in range(0,ids.size(),3):
		var face=[ids[i],ids[i+1],ids[i+2]]
		var remain=[]
		for j in 3:
			var p=face[j-1]
			var q=face[j]
			var x=origin.x+v[p].x
			var y=origin.x+v[q].x
			if between(x)!=between(y):
				var t=inverse_lerp(x,y,21298. if minf(x,y)<21298. else 21638.)
				remain.append(v.size())
				v.append(v[p].lerp(v[q],t))
				c.append(c[p].lerp(c[q],t))
				n.append(n[p].lerp(n[q],t).normalized())
			if not between(y):remain.append(q)
		for k in range(2,remain.size()):
			keep.append_array(PackedInt32Array([remain[0],remain[k-1],remain[k]]))
	a[Mesh.ARRAY_VERTEX]=v
	a[Mesh.ARRAY_NORMAL]=n
	a[Mesh.ARRAY_COLOR]=c
	a[Mesh.ARRAY_INDEX]=keep

static func trim_props(field,origin):
	var data=field.to_float32_array()
	var keep=PackedFloat32Array()
	for i in range(0,data.size(),16):
		if not between(origin.x+data[i+3]):
			keep.append_array(data.slice(i,i+16))
	return keep.to_byte_array()
