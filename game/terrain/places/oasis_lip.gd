extends RefCounted
# 9690's path was sunk into the courtyard, ending 35 cm below the terrain
# before the public walk. Keep the two original spans and meet that lip.
static func fit(g:Array):
	var v:PackedVector3Array=g[0].to_vector3_array()
	var n:PackedVector3Array=g[1].to_vector3_array()
	var origin:=Vector3(14070.1382,104.4,7934.4297)
	for f in range(0,v.size(),3):
		if v[f].distance_squared_to(origin)>6.:continue
		var u:=Vector3(.279,0.,-.9603)
		var out:=u.cross(Vector3.UP)
		for j in range(f,f+3):
			var d:=v[j]-origin
			if absf(d.dot(u))>.68:continue
			if absf(d.dot(out)-2.06)<.015:v[j].y=104.238
			if absf(d.dot(out)-1.17)<.015:v[j].y=104.306
		var face:=(v[f+2]-v[f]).cross(v[f+1]-v[f]).normalized()
		if face.dot(n[f])<0.:face=-face
		for j in range(f,f+3):n[j]=face
	g[0]=v.to_byte_array()
	g[1]=n.to_byte_array()

# 11779 has twelve steps, two perpendicular to the door and ten parallel.
# Carry the existing flight down to its actual sloping pavement.
static func kiln(g:Array):
	var v:PackedVector3Array=g[0].to_vector3_array()
	var origin:=Vector3(15172.2522,189.8,6924.4594)
	var u:=Vector3(.7687,0.,.6396)
	for j in v.size():
		var d:=v[j]-origin
		var along:=d.dot(u)
		var away:=d.dot(u.cross(Vector3.UP))
		if along<-.82 or along>3.85 or away<.185 or away>2.:continue
		if d.y<0.:v[j].y+=d.y*.132
	g[0]=v.to_byte_array()
