extends "res://terrain/places/mai_verges.gd"
## Route 20, Luoyu. The walk and the house levels are separate surveyed
## surfaces. Each flag follows the adjacent walk's edge and crossfall.
static func flight(row:Array)->Array:
	var fixed:=row.duplicate()
	fixed[7]=76.175
	return fixed

func mount(holder:Node3D):
	stone.begin(Mesh.PRIMITIVE_TRIANGLES)
	stone.set_smooth_group(-1)
	# 12309
	var a:=Vector3(6485.716,77.255,7065.0)
	var b:=Vector3(6485.960,77.260,7065.870)
	var shift:=Vector3(-.362,-.022,.103)
	flag(a,b,b+shift,a+shift,2)
	# 12310, stone below the exterior stair on the low side of the yard.
	var o:=Vector3(6492.1428,77.558,7094.1705)
	var d:=Vector3(.82769,0.,-.56119)
	var r:=Vector3(d.z,0.,-d.x)
	a=o-.61*r+.896*d
	b=o+.285*r+.896*d
	shift=d*.364-Vector3.UP*.032
	flag(a,b,b+shift,a+shift,2)
	a+=shift
	b+=shift
	a.y=77.401
	b.y=77.401
	shift=.32*d-Vector3.UP*.02
	flag(a,b,b+shift,a+shift,2)
	# 12311, from the parking mouth down to the covered side passage.
	o=Vector3(6520.60224,75.16,7110.37862)
	d=Vector3(.37929,0.,-.92528)
	r=Vector3(d.z,0.,-d.x)
	for j in 3:
		a=o+r*6.644+d*(.698+.317*j)+Vector3.UP*(.244+.161*j)
		b=a+r*1.048
		shift=.317*d+Vector3.UP*.003
		flag(a,b,b+shift,a+shift,2)
	# The visible edge under the top two courses now faces the lower porch.
	# Bed the caps down to the slab; retain the roots where the slope recedes.
	for j in range(1,3):
		a=o+r*6.65+d*(.698+.317*j)+Vector3.UP*(.244+.161*j-.16)
		b=a+r*1.036
		for layer in j:
			flag(a,b,b+shift,a+shift,2)
			a-=.185*Vector3.UP
			b-=.185*Vector3.UP
	a=o+r*3.06+d*.953+Vector3.UP*.07
	b=o+r*4.55+d*.985+Vector3.UP*.252
	shift=.435*d
	flag(a,b,b+shift,a+shift,4)
	a=b
	b=o+r*6.642+d*1.015+Vector3.UP*.495
	flag(a,b,b+shift,a+shift,5)
	a-=.227*Vector3.UP
	b-=.227*Vector3.UP
	flag(a,b,b+shift,a+shift,5)
	# 12312
	a=Vector3(6560,73.119,7120.537)
	b=Vector3(6561,73.100,7120.805)
	shift=Vector3(-.096,-.02,.356)
	flag(a,b,b+shift,a+shift,2)
	# 12313
	a=Vector3(6497.718,77.286,7074.66)
	b=Vector3(6497.230,77.287,7073.48)
	shift=Vector3(.335,-.024,-.139)
	flag(a,b,b+shift,a+shift,3)
	# 12314, keep the change of bearing along the pavement.
	a=Vector3(6514.,76.089,7096.282)
	b=Vector3(6514.73,76.014,7096.76)
	shift=Vector3(.204,-.029,-.31)
	flag(a,b,b+shift,a+shift,2)
	a=b
	b=Vector3(6515,75.987,7096.912)
	flag(a,b,b+shift,a+shift,1)
	# 12315
	a=Vector3(6540.63,74.111,7106.671)
	b=Vector3(6541.78,74.045,7106.98)
	shift=Vector3(.098,-.025,-.364)
	flag(a,b,b+shift,a+shift,3)
	# 12316
	a=Vector3(6568.356,73.007,7114.)
	b=Vector3(6569.342,72.989,7114.279)
	shift=Vector3(.101,-.021,-.356)
	flag(a,b,b+shift,a+shift,2)
	finish(holder,"LuoyuEntryStones")

static func entries()->Array:
	var plots:=[]
	for key in [
		[12309,6480.890,7069.003,.95745,-.28861,.805],
		[12310,6492.143,7094.170,.82769,-.56119,1.42],
		[12311,6520.602,7110.379,.37929,-.92528,.81],
		[12312,6557.613,7125.778,.2455,-.96940,.66],
		[12313,6502.544,7072.278,-.92763,.37351,.82],
		[12314,6516.022,7090.464,-.59318,.80507,1.41],
		[12315,6540.904,7100.699,-.2677,.9635,.80],
		[12316,6572.309,7108.969,-.28401,.95882,.83],
	]:
		var d:=Vector2(key[3],key[4])
		var run:=[]
		for p in [[-1.,-.18],[1.,-.18],[1.,key[5]],[-1.,key[5]]]:
			var st:Vector2=Vector2(key[1],key[2])+Vector2(d.y,-d.x)*p[0]+d*p[1]
			run.append([st.x,st.y])
		plots.append(["luoyu",key[0],run])
	return plots

static func passage(geometry:Array):
	var xyz:PackedVector3Array=geometry[0].to_vector3_array()
	# Only the two driveway runs of the 26,960-triangle cobble surface.
	assert(xyz.size()==26960*3)
	for band in [Vector2i(14089,14224),Vector2i(23791,23825)]:
		for i in range(3*band.x,3*band.y):
			var p:=xyz[i]-Vector3(6520.60224,75.16,7110.37862)
			if absf(p.x)>8. or absf(p.z)>5.:continue
			var u:float=-p.x*.92528-p.z*.37929
			var v:float=p.x*.37929-p.z*.92528
			# The inner cut of the passage stopped at v=.11-.155, 5-10 cm
			# before the foundation lip. Tuck only the margin into its rebate.
			if u>.72 and u<6.61 and v>.108 and v<.158:
				xyz[i]-=Vector3(.37929,0.,-.92528)*.103
			if u<1.46 or u>7.8 or v<-.02 or v>1.65:continue
			xyz[i].y=75.137+u*.012
	geometry[0]=xyz.to_byte_array()
