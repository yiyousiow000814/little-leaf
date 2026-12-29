extends RefCounted
## Inward-opening station shop doors. Each leaf lives in its own hinge frame.
const Hardware=preload("res://terrain/places/station_hardware.gd")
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
	part.radial_segments=32 if r>.016 else (14 if r>.005 else 10)
	part.rings=0
	part.top_radius=r
	part.bottom_radius=r
	part.height=h
	shape(part,Vector3(x,y,z),color,Basis(Vector3.RIGHT,angle))

const BANK := "res://terrain/places/door_joinery.bin"
var parts: Array
var shapes: Dictionary

func cached_surfaces(p:Array) -> Array:
	if shapes.is_empty():
		var leaf=FileAccess.open_compressed(BANK,FileAccess.READ,FileAccess.COMPRESSION_DEFLATE)
		if leaf:shapes=leaf.get_var()
	if not shapes.is_empty():
		var cached=shapes.get(str(p[0]))
		if cached and cached[0]==p.slice(4,8):
			return cached
	return []

func build(p:Array,paint,glass):
	var across=Vector3(p[4],0,p[5]).normalized()
	axes=Basis(across,Vector3.UP,across.cross(Vector3.UP))
	var cached=cached_surfaces(p)
	if cached:
		var mesh=ArrayMesh.new()
		for i in 2:
			mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,cached[i+1])
			mesh.surface_set_material(i,glass if i else paint)
		return mesh
	return carve(p,paint,glass)


func carve(p:Array,paint,glass):
	parts=[]
	var across=Vector3(p[4],0,p[5]).normalized()
	axes=Basis(across,Vector3.UP,across.cross(Vector3.UP))
	var w=p[6]-.03
	var h=p[7]-.018
	var base=Color(WOOD[str(p[0])])
	var edge=base.lightened(.16)
	var detail=Hardware.HANDLES[str(p[0])]
	var brass=Color(detail[0])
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
		for y in [.187,.753]:
			board(w/2,y,side*.023,w-.22,.026,.031,edge)
		for x in [.125,w-.125]:
			board(x,.47,side*.023,.03,.539,.031,edge)
		Hardware.glazing(self,w,h,side,base)
		Hardware.face(self,w,side,detail)
	Hardware.latch(self,w,detail)
	offset=0.
	for y in [.27,1.12,h-.23]:
		board(.022,y,-.001,.04,.107,.003,brass.darkened(.24))
		for h0 in [-.035,.035]:
			Hardware.stud(self,.029,y+h0,.003,-1,brass,brass.darkened(.57))
		pin(0,y,0,.011,.111,brass.darkened(.46))
		for i in 5:
			pin(0,y+(i-2)*.022,0,.012,.020,brass.darkened(.16 if i%2 else .28))
		for s in [-1,1]:pin(0,y+s*.056,0,.0128,.004,brass.darkened(.12))
	parts.append(st.commit_to_arrays())
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,parts.back())
	mesh.surface_set_material(0,paint)
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	offset=.03
	var pane=QuadMesh.new()
	pane.size=Vector2(w-.22,h-1.022)
	shape(pane,Vector3(w/2,(.892+h-.13)/2,0),Color.WHITE)
	parts.append(st.commit_to_arrays())
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,parts.back())
	mesh.surface_set_material(1,glass)
	return mesh
