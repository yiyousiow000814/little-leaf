extends RefCounted
# Lamp River. Preserve posts and rebuild the rail ends at the opening.
# Rear delivery yard, two adjoining masonry sections meet at gate centre.
static func yard(offset:int,g:Array):
	if offset!=6249171 and offset!=3768520:return
	var v:PackedVector3Array=g[0].to_vector3_array()
	if offset==6249171 and v.size()==48600:
		# Patrol house 2430. Trim the rails to the outside of the stoop.
		for i in range(41472,41580):
			if v[i].x>23997.:v[i]+=Vector3(-1.29,-.036,.462)
	elif offset==3768520 and v.size()==16326:
		# Supermarket 2355. Keep the existing wall on either side.
		for i in range(3510,3570):
			if absf(v[i].z-13237.15)<.2:
				v[i]+=Vector3(.345,.008,.999)*(1. if i<3540 else -1.)
		var n:PackedVector3Array=g[1].to_vector3_array()
		var c:PackedColorArray=g[2].to_color_array()
		for edge in [[3511,3512,3518,3524,3530,3536],[3569,3564,3558,3552,3546,3540]]:
			var normal:=Vector3(.325,0.,.9457).normalized()*(1. if edge[0]==3569 else -1.)
			for j in range(1,5):
				var tri:=[edge[0],edge[j],edge[j+1]]
				if (v[tri[2]]-v[tri[0]]).cross(v[tri[1]]-v[tri[0]]).dot(normal)<0.:tri.reverse()
				for point in tri:
					v.append(v[point])
					n.append(normal)
					c.append(c[point])
		g[1]=n.to_byte_array()
		g[2]=c.to_byte_array()
	else:return
	g[0]=v.to_byte_array()

# 4325. The original stop bench nearly touched the gate. Move the whole
# shelter across its own pavement towards the kerb. Keep the bus bay.
static func stop(g:Array):
	var v:PackedVector3Array=g[0].to_vector3_array()
	if v.size()!=5115:return
	for i in range(4059,4587):
		v[i]+=Vector3(-.978,-.005,.291)
	g[0]=v.to_byte_array()
