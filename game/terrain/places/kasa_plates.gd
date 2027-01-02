extends RefCounted
## The cornice and plinth of 269 still had a fill across the whole room.
## Keep their exterior returns and the existing jamb cut, including the
## original normals and vertex colours. Only flat faces are replaced.
static func trim(data:Array, offset:int):
	var points:PackedVector3Array=data[0].to_vector3_array()
	var normals:PackedVector3Array=data[1].to_vector3_array()
	var pieces:=[PackedByteArray(),PackedByteArray(),PackedByteArray()]
	var levels:={}
	var last:=0
	for i in range(0,points.size(),3):
		var y:=points[i].y
		if absf(points[i+1].y-y)>.001 or absf(points[i+2].y-y)>.001:continue
		if absf(normals[i].y)<.999:continue
		if offset==797901:
			if absf(y-209.27)>.001:continue
		elif absf(y-209.17)>.001 and absf(y-212.17)>.001:continue
		copy_span(pieces,data,last,i)
		last=i+3
		if levels.has(y):continue
		levels[y]=true
		var radius:=6.8 if offset==797901 else 6.7
		var far:=6.7+radius
		var near:=6.7-radius
		var strips:=[Vector4(-radius,near,-6.55,far),Vector4(6.55,near,radius,far),
			Vector4(-6.55,13.25,6.55,far)]
		if y<210.:
			strips.append(Vector4(-6.55,near,-.99,.15))
			strips.append(Vector4(.99,near,6.55,.15))
		else:
			strips.append(Vector4(-6.55,near,6.55,.15))
		var right:=Vector3(.9928,0.,.1197).normalized()
		var origin:=Vector3(21875.,y,6199.55)
		for rect in strips:
			var corners:=[Vector2(rect.x,rect.w),Vector2(rect.z,rect.w),Vector2(rect.z,rect.y),Vector2(rect.x,rect.y)]
			for k in ([0,1,2,0,2,3] if normals[i].y>0. else [0,2,1,0,3,2]):
				var p:Vector2=corners[k]
				var pos:=origin+right*p.x-right.cross(Vector3.UP)*p.y
				pieces[0].append_array(PackedVector3Array([pos]).to_byte_array())
				for j in [1,2]:
					var stride:=12 if j==1 else 16
					pieces[j].append_array(data[j].slice(i*stride,(i+1)*stride))
	copy_span(pieces,data,last,points.size())
	if levels.size()==(1 if offset==797901 else 2):
		for n in 3:data[n]=pieces[n]

static func copy_span(dst:Array,src:Array,a:int,b:int):
	if a>=b:return
	for j in 3:
		var step:=12 if j<2 else 16
		dst[j].append_array(src[j].slice(a*step,b*step))
