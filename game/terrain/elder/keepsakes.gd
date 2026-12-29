extends RefCounted
## The covered plate on the low mushroom table in house 1001.
const LINEN := Color("ffe2ac")
const HONEY := Color("e8af4d")
const JUNIPER := Color("509d86")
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

func place(house: Node3D, id: String):
	if id!="1001":
		return
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var p := Vector3(2.97,.473,1.12)
	dish(p,.149,JUNIPER)
	oval(p+Vector3.UP*.036,Vector3(.134,.102,.134),LINEN)
	loop(p+Vector3.UP*.05,.134,.004,HONEY)
	oval(p+Vector3.UP*.14,Vector3(.026,.017,.026),JUNIPER)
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
