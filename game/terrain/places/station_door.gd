extends RefCounted
## Inward-opening station shop doors. Each leaf lives in its own hinge frame.
const WOOD={"17655":"a8583f","17448":"a9764a","17449":"5c7d95","17450":"6f8a55",
	"17451":"a8583f","17452":"77664a","17651":"5f8f78","17652":"a9764a",
	"17653":"5c7d95","17654":"6f8a55","17656":"77664a","17657":"5f8f78"}
var axes:Basis
var offset:=0.
var st=SurfaceTool.new()

func shape(part:PrimitiveMesh,at:Vector3,paint:Color,rot=Basis.IDENTITY):
	var a=part.get_mesh_arrays()
	for k in a[Mesh.ARRAY_INDEX]:
		st.set_normal(axes*(rot*a[Mesh.ARRAY_NORMAL][k]))
		st.set_color(paint)
		st.add_vertex(axes*(at+rot*a[Mesh.ARRAY_VERTEX][k]+Vector3.BACK*offset))

func board(x,y,z,w,h,d,color):
	var box=BoxMesh.new()
	box.size=Vector3(w,h,d)
	shape(box,Vector3(x,y,z),color)

func pin(x,y,z,r,h,color,angle=0.):
	var part=CylinderMesh.new()
	part.radial_segments=20
	part.rings=1
	part.top_radius=r
	part.bottom_radius=r
	part.height=h
	shape(part,Vector3(x,y,z),color,Basis(Vector3.RIGHT,angle))

func build(p:Array,paint,glass):
	var across=Vector3(p[4],0,p[5]).normalized()
	axes=Basis(across,Vector3.UP,across.cross(Vector3.UP))
	var w=p[6]-.03
	var h=p[7]-.018
	var base=Color(WOOD[str(p[0])])
	var edge=base.lightened(.16)
	var brass=Color("dba054")
	var mesh=ArrayMesh.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	# The pin is on the room-side arris so the stile clears the jamb.
	offset=.03
	for x in [.055,w-.055]:
		board(x,(h+.012)/2,0,.11,h-.012,.06,base)
	board(w/2,.091,0,w-.22,.158,.06,base)
	board(w/2,.831,0,w-.22,.122,.06,base)
	board(w/2,h-.065,0,w-.22,.13,.06,base)
	board(w/2,.47,0,w-.22,.60,.031,base.darkened(.18))
	board(w/2,.47,0,w-.32,.50,.045,base)
	for side in [-1,1]:
		for y in [.187,.753,.905,h-.143]:
			board(w/2,y,side*.023,w-.22,.026,.031,edge)
		for x in [.125,w-.125]:
			board(x,.47,side*.023,.03,.539,.031,edge)
			board(x,(.892+h-.13)/2,side*.023,.029,h-1.074,.031,edge)
		pin(w-.062,1.035,side*.037,.039,.018,brass,PI/2)
		pin(w-.062,1.035,side*.067,.014,.05,brass.darkened(.23),PI/2)
		board(w-.114,1.035,side*.093,.135,.024,.026,brass)
	offset=0.
	for y in [.27,1.12,h-.23]:
		pin(0,y,0,.012,.108,brass.darkened(.38))
	st.commit(mesh)
	mesh.surface_set_material(0,paint)
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	offset=.03
	var pane=QuadMesh.new()
	pane.size=Vector2(w-.22,h-1.022)
	shape(pane,Vector3(w/2,(.892+h-.13)/2,0),Color.WHITE)
	st.commit(mesh)
	mesh.surface_set_material(1,glass)
	return mesh
