extends RefCounted
## Narrative props anchored in the same local space as each floor plan.
## Dish and jar mounts were measured on the model surfaces, not their boxes.
const LINEN := Color("ffe2ac")
const HONEY := Color("e8af4d")
const CLAY := Color("c36941")
const JUNIPER := Color("509d86")
const WOOD := Color("946238")
const BARK := Color("694335")
var st := SurfaceTool.new()

func part(shape: PrimitiveMesh, center: Vector3, color: Color, basis := Basis.IDENTITY):
	var arr := shape.get_mesh_arrays()
	var xyz: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
	var normals: PackedVector3Array = arr[Mesh.ARRAY_NORMAL]
	var triangles: PackedInt32Array = arr[Mesh.ARRAY_INDEX]
	var nmat := basis.inverse().transposed()
	st.set_color(color)
	for i in triangles:
		st.set_normal((nmat*normals[i]).normalized())
		st.add_vertex(center+basis*xyz[i])

func oval(p: Vector3, radii: Vector3, c: Color, spin:=Basis.IDENTITY):
	var s := SphereMesh.new()
	s.radial_segments = 16
	s.rings = 8
	s.radius = 1.
	s.height = 2.
	part(s,p,c,spin*Basis.from_scale(radii))

func reed(a: Vector3, b: Vector3, radius: float, c: Color, top:=1., hollow:=false):
	var t := CylinderMesh.new()
	t.bottom_radius = radius
	t.top_radius = radius*top
	t.radial_segments = 24 if radius>.03 else 10
	t.rings = 1
	t.cap_top = not hollow
	t.height = a.distance_to(b)
	part(t,(a+b)*.5,c,Basis(Quaternion(Vector3.UP,(b-a).normalized())))

func loop(p: Vector3, radius: float, thick: float, c: Color, basis:=Basis.IDENTITY):
	var t := TorusMesh.new()
	t.rings = 24
	t.ring_segments = 8
	t.inner_radius = radius-thick
	t.outer_radius = radius+thick
	part(t,p,c,basis)

func dish(p: Vector3, r: float, c: Color):
	reed(p,p+Vector3.UP*r*.25,r*.62,c,1.6,true)
	loop(p+Vector3.UP*r*.25,r,.005,LINEN)
	oval(p+Vector3.UP*r*.105,Vector3(.91,.065,.91)*r,c.lightened(.22))

func cloak(p: Vector3, patchwork:=false):
	reed(p-Vector3.BACK*.14,p,.013,WOOD)
	oval(p,Vector3(.02,.02,.02),HONEY)
	var colors := ["619480","d68e57","aaa25b","c36b54","738c95","efbb6a","9db291","94adbb","e3c399","b36360","597876","dbc27d"]
	# A gathered cloth from the neck down. The edge rises slightly at
	# the sides and the pleats broaden towards the hem.
	for y in 12:
		for x in 24:
			var dye := Color(colors[(y/4)*4+x/6]) if patchwork else (HONEY if y==11 else JUNIPER)
			st.set_color(dye)
			for uv in [Vector2(0,0),Vector2(1,0),Vector2(1,1),Vector2(0,0),Vector2(1,1),Vector2(0,1)]:
				var u: float = (x+uv.x)/12.-1.
				var v: float = (y+uv.y)/12.
				var fold := sin(5.*PI*u+.42*v)
				st.set_normal(Vector3(-.52*cos(5.*PI*u+.42*v),.08,1).normalized())
				st.add_vertex(p+Vector3(u*(.036+.164*pow(v,.59)),-.58*v+.04*v*u*u,fold*(.005+.018*v)-.024*u*u))
	oval(p+Vector3(0,-.075,.006),Vector3(.067,.086,.044),CLAY if patchwork else JUNIPER)
	loop(p+Vector3(0,-.147,0),.066,.007,LINEN)
	oval(p+Vector3(0,-.153,.068),Vector3(.014,.014,.009),HONEY)

func place(house: Node3D, id: String):
	if int(id)<1001 or int(id)>1010:
		return
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	match id:
		"1001":
			var p := Vector3(2.97,.473,1.12)
			dish(p,.149,JUNIPER)
			oval(p+Vector3.UP*.036,Vector3(.134,.102,.134),LINEN)
			loop(p+Vector3.UP*.05,.134,.004,HONEY)
			oval(p+Vector3.UP*.14,Vector3(.026,.017,.026),JUNIPER)
			cloak(Vector3(.557,1.64,.117))
		"1002":
			var p := Vector3(.34,0,1.64)
			dish(p,.112,CLAY)
			oval(p+Vector3.UP*.021,Vector3(.094,.003,.094),HONEY)
			for j in 7:
				var foot := p+Vector3(.155+.063*j,.002,.05*sin(2.6*j)+.038*j)
				oval(foot,Vector3(.012,.002,.019),WOOD)
				for x in [-1,1]:
					oval(foot+Vector3(-.015,0,x*.009),Vector3(.005,.002,.005),WOOD)
			for i in 3:
				var base := Vector3(-.79+.436*i,1.54+.123*sin(i*2.),.19)
				reed(base,base+Vector3.UP*.025,.118,WOOD)
				for y in [.04,.177,.22]:
					loop(base+Vector3.UP*y,.113,.006,HONEY)
				for k in 12:
					var q := base+Vector3(.113,.02,0).rotated(Vector3.UP,k*TAU/12.)
					reed(q,q+Vector3.UP*.2,.004,WOOD)
					if k%6==0:
						reed(q+Vector3.UP*.2,base+Vector3.UP*.354,.004,WOOD)
				reed(base+Vector3.UP*.354,Vector3(base.x,2.6,base.z),.005,WOOD)
		"1003":
			var jar := Vector3(.007,1.455,.257)
			reed(jar,jar+Vector3.UP*.12,.068,JUNIPER,1.19,true)
			loop(jar+Vector3.UP*.12,.08,.008,LINEN)
			oval(jar+Vector3.UP*.11,Vector3(.076,.014,.076),Color("dab989"))
			var bed := Vector3(-2.33,3.58,.6)
			var basis := Basis(Vector3.UP,deg_to_rad(86.61))
			var shell := bed+basis*Vector3(-.354,.011,-.67)
			for j in range(-4,5):
				var rot := basis*Basis(Vector3.UP,j*.165)
				oval(shell+rot*Vector3(0,.007,.069),Vector3(.019,.021,.079),LINEN.lerp(CLAY,absf(j)*.11),rot)
		"1004":
			var p := Vector3(1.37,0,.092)
			reed(p,p+Vector3.UP*.122,.062,CLAY,.69)
			loop(p+Vector3.UP*.011,.061,.006,LINEN)
			loop(p+Vector3(.066,.057,0),.031,.008,CLAY,Basis(Vector3.RIGHT,PI*.5))
		"1005":
			var tray := Vector3(-.01,.489,.26)
			reed(tray,tray+Vector3.UP*.014,.183,WOOD)
			dish(tray+Vector3(-.063,.014,.01),.091,LINEN)
			oval(tray+Vector3(-.067,.054,.01),Vector3(.046,.038,.044),CLAY)
			reed(tray+Vector3(.088,.014,.024),tray+Vector3(.088,.11,.024),.036,JUNIPER,1.23,true)
		"1006":
			for j in 9:
				var p := Vector3(.63+.073*j,1.63,.021)
				reed(p,p+Vector3(.014,.123+.027*cos(j*3.),.007),.009,WOOD,.74)
				if j%3==0:
					reed(p+Vector3.UP*.072,p+Vector3(-.023,.11,.006),.006,WOOD,.65)
			for j in 3:
				var p := Vector3(-1.405+.082*j,0,.173+j*.009)
				reed(p,p+Vector3(.018,1.19-.11*j,-.14),.036,WOOD.lightened(.11*j))
		"1007":
			var p := Vector3(-1.76,1.17,.057)
			reed(p,p-Vector3.BACK*.071,.018,WOOD)
			loop(p-Vector3.UP*.105,.105,.008,HONEY,Basis(Vector3.RIGHT,PI*.5)*Basis.from_scale(Vector3(.49,1.,1.)))
			var stove := Vector3(.73,.94,4.28)+Basis(Vector3.UP,deg_to_rad(201.45))*Vector3(.56,0,-.125)
			for j in 7:
				var q := stove+Vector3(.004*sin(j),j*.028,0.)
				reed(q,q+Vector3.UP*.061,.056,JUNIPER if j%2==0 else CLAY,1.67,true)
				loop(q+Vector3.UP*.061,.092,.005,LINEN)
		"1008":
			for j in 15:
				var a := Vector3(-2.55+.06*j,.002+.0001*j,.47+.051*(j%5))
				reed(a,a+Vector3(.55+.076*j,0,.88+.17*sin(j)),.0026,WOOD.lightened(.05*(j%5)),.12)
			oval(Vector3(.443,1.17,.002),Vector3(.257,.313,.004),Color("e5d7b2"))
		"1009":
			cloak(Vector3(-.503,1.77,.114),true)
			var p := Vector3(1.72,3.95,3.93)+Basis(Vector3.UP,deg_to_rad(185.62))*Vector3(.389,0,.01)
			oval(p+Vector3.UP*.048,Vector3(.058,.062,.058),WOOD)
			oval(p+Vector3.UP*.087,Vector3(.062,.027,.062),BARK)
			reed(p+Vector3.UP*.088,p+Vector3(.084,.279,.025),.003,HONEY,1.5)
		"1010":
			for i in 9:
				var p := Vector3(3.886+.105*(i%2)+.225*(i/4),0.,.25+.186*((i/2)%2)+.019*cos(i*2.))
				var rot := Basis(Vector3.UP,.25*sin(1.27*i))
				var c := Color(["ba6951","749576","dfb063","668894","936763"][i/2])
				oval(p+Vector3.UP*.018,Vector3(.042,.018,.085),BARK,rot)
				oval(p+rot*Vector3(0,.04,.016),Vector3(.042,.032,.068),c,rot)
				var ankle := p+rot*Vector3(0,.063,-.037)
				reed(ankle-Vector3.UP*.037,ankle,.038,c,.94,true)
				loop(ankle,.035,.005,LINEN)
	var mat := StandardMaterial3D.new()
	mat.vertex_color_use_as_albedo = true
	mat.vertex_color_is_srgb = true
	mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	mat.roughness = .8
	st.set_material(mat)
	st.index()
	var node := MeshInstance3D.new()
	node.name = "Keepsakes"
	node.mesh = st.commit()
	house.add_child(node)
