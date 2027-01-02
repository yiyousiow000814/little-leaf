extends "res://terrain/places/mai_verges.gd"
## Bridgehead's Road 21, exposed changes of level only. World space.
func mount(holder:Node3D):
	stone.begin(Mesh.PRIMITIVE_TRIANGLES)
	stone.set_smooth_group(-1)

	# 11738. The upper parking apron is on the left of the door. Turn
	# from its free edge into the yard before heading for the sill.
	var o:=Vector3(7667.410,86.300,4872.090)
	var d:=Vector3(-.6915,0.,.7224).normalized()
	var r:=Vector3(d.z,0.,-d.x)
	var a:=o-6.524*r+.515*d+.268*Vector3.UP
	var b:=a+d*.993+.016*Vector3.UP
	var shift:=.316*r-.009*Vector3.UP
	flag(a,b,b+shift,a+shift,2)
	a+=shift-.150*Vector3.UP
	b+=shift-.150*Vector3.UP
	flag(a,b,b+shift,a+shift,2)
	a+=shift-.149*Vector3.UP
	b+=shift-.149*Vector3.UP
	flag(a,b,b+shift,a+shift,2)

	# 11742. Set a shallow stone on the low side of its front slab.
	o=Vector3(7671.2938,85.1,4907.0053)
	d=Vector3(.855012,0.,-.518608)
	r=Vector3(d.z,0.,-d.x)
	a=o-.677*r+.597*d-.110*Vector3.UP
	b=a+1.381*r
	shift=.351*d-.013*Vector3.UP
	flag(a,b,b+shift,a+shift,3)

	# 11744. The gap is behind the public walk, not at the doorstep.
	a=Vector3(7641.91,87.495,4867.570)
	b=Vector3(7642.707,87.442,4868.312)
	shift=Vector3(-.231,-.018,.249)
	flag(a,b,b+shift,a+shift,2)
	finish(holder,"BridgeheadEntryStones")

# Original 11740 five fronts were measured from 15 cm behind the porch
# edge, leaving the first riser hidden under the 60 cm landing. Keep the
# 28 cm treads and all original top heights. Start them after the landing.
static func flight(geometry:Array):
	var xyz:PackedVector3Array=geometry[0].to_vector3_array()
	assert(xyz.size()==180)
	var d:=Vector3(.995323,0.,.096602)
	for j in xyz.size():
		var p:=xyz[j]-Vector3(7679.5293,85.50,4947.6927)
		var ahead:=p.dot(d)
		if ahead<.44 or absf(ahead-.60)<.003:continue
		xyz[j]+=.43*d
	geometry[0]=xyz.to_byte_array()

# The hidden 8 cm-wide return inside 11740 lies entirely between the two
# indoor wall skins except at the annex door. Bed it beneath the floor.
static func return_cap(geometry:Array):
	var xyz:PackedVector3Array=geometry[0].to_vector3_array()
	for j in range(48,54):
		assert(absf(xyz[j].y-85.85)<.001)
		xyz[j].y=85.475
	geometry[0]=xyz.to_byte_array()

static func masks21()->Array:
	# The outlines cover the tread and its chamfer, with room for the
	# existing wind displacement. No lawn-wide suppression.
	var plots:=[]
	for key in [
		[11735,7695.469,4949.200,-.995323,-.096602,.98,.78],
		[11736,7697.528,4923.110,-.992786,.119898,1.08,.80],
		[11737,7682.304,4896.597,-.830261,.557374,.98,.80],
		[11738,7667.410,4872.090,-.691488,.722388,.99,.81],
		[11739,7649.686,4855.812,-.676937,.736041,.99,.8],
		[11740,7679.529,4947.693,.995323,.096602,1.08,2.18],
		[11741,7677.810,4925.423,.993377,-.114897,.98,.80],
		[11742,7671.294,4907.005,.855012,-.518608,.98,1.14],
		[11743,7655.785,4888.342,.703699,-.710499,1.08,.81],
		[11744,7639.787,4873.624,.676937,-.736041,1.08,.81],
	]:
		var d:=Vector2(key[3],key[4])
		var run:=[]
		for p in [[-key[5],-.14],[key[5],-.14],[key[5],key[6]],[-key[5],key[6]]]:
			var st:Vector2=Vector2(key[1],key[2])+Vector2(d.y,-d.x)*p[0]+d*p[1]
			run.append([st.x,st.y])
		plots.append(["qiaotou",key[0],run])
	return plots
