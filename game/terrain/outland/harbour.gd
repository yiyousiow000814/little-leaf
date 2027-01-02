extends RefCounted
## Door-side civil works for #740. Bake into the same triangle array as the
## existing apron, so the player stands on exactly the drawn steps and rungs.
const DECKS := {
	"16707":[27034.09,13132.50,-.7272,.6864],
	"16708":[27732.73,12887.15,-.382,.9241],
	"16709":[27812.73,13279.15,-.382,.9241],
	"16710":[27732.73,13547.15,-.382,.9241],
	"16711":[27812.73,13939.15,-.382,.9241]
}
const IRON := Color("546c6c")
const WEAR := Color("8b9791")
const FOOT := Color("454941")
const RIM := Color("e0a050")
var origin := Transform3D.IDENTITY
var vertices: PackedVector3Array
var normals: PackedVector3Array
var paint: PackedColorArray

func add(form: PrimitiveMesh, frame:Transform3D, tint:Color):
	var t:=origin*frame
	var source:=form.get_mesh_arrays()
	var v:PackedVector3Array=source[Mesh.ARRAY_VERTEX]
	var n:PackedVector3Array=source[Mesh.ARRAY_NORMAL]
	for i in source[Mesh.ARRAY_INDEX]:
		vertices.append(t*v[i])
		normals.append(t.basis*n[i])
		paint.append(tint)

func block(center:Vector3, size:Vector3, tint:Color):
	var form:=BoxMesh.new()
	form.size=size
	add(form,Transform3D(Basis.IDENTITY,center),tint)

func pipe(start:Vector3, end:Vector3, radius:float, tint:Color, sides:=10):
	var form:=CylinderMesh.new()
	form.top_radius=radius
	form.bottom_radius=radius
	form.radial_segments=sides
	form.rings=0
	form.height=start.distance_to(end)
	add(form,Transform3D(Basis(Quaternion(Vector3.UP,start.direction_to(end))),(start+end)*.5),tint)

func mooring(deck:Array):
	var right:=Vector3(deck[2],0.,deck[3]).normalized()
	origin=Transform3D(Basis(right,Vector3.UP,right.cross(Vector3.UP)),Vector3(deck[0],1.589,deck[1]))
	for side in [-1.,1.]:
		var base:=Vector3(1.99*side,0.,2.19)
		# Cast-iron double-flanged bollard with a painted collar.
		block(base+Vector3.UP*.023,Vector3(.41,.054,.41),FOOT)
		pipe(base+Vector3.UP*.05,base+Vector3.UP*.40,.102,IRON,14)
		pipe(base+Vector3.UP*.33,base+Vector3.UP*.37,.105,RIM,14)
		pipe(base+Vector3.UP*.40,base+Vector3.UP*.46,.171,FOOT,16)
		pipe(base+Vector3.UP*.46,base+Vector3.UP*.475,.143,WEAR,16)
		for corner in [Vector3(1,0,1),Vector3(1,0,-1),Vector3(-1,0,1),Vector3(-1,0,-1)]:
			var stud:Vector3=base+corner*.146
			pipe(stud+Vector3.UP*.05,stud+Vector3.UP*.074,.024,WEAR,6)
		# The uprights curve back to bolted foot plates, with a second
		# attachment at the outer vertical face and 18 cm toe clearance.
		var x:float=.323*side
		pipe(Vector3(x,0,2.23),Vector3(x,.046,2.23),.089,FOOT)
		pipe(Vector3(x,-.195,2.58),Vector3(x,-.195,2.78),.036,FOOT)
		pipe(Vector3(x,.046,2.23),Vector3(x,.71,2.23),.032,IRON)
		for j in 10:
			var a:=j*PI*.1
			var b:=(j+1)*PI*.1
			pipe(Vector3(x,.71+.275*sin(a),2.505-.275*cos(a)),Vector3(x,.71+.275*sin(b),2.505-.275*cos(b)),.033,WEAR)
		pipe(Vector3(x,-2.56,2.78),Vector3(x,.71,2.78),.032,IRON)
	for rung in 8:
		var y:float=-.25-rung*.31
		pipe(Vector3(-.323,y,2.78),Vector3(.323,y,2.78),.029,WEAR)

func factory():
	# The first 1,558 triangles are the clipped paving, the rest were the
	# obsolete stair flight at the outer edge. Keep the surveyed pavement cut.
	if vertices.size()!=1858*3 or absf(vertices[1557*3].y-11.389)>.002:
		push_error("Bridge works paving revised: recheck the entrance profile")
		return
	var count:=1558*3
	vertices.resize(count)
	normals.resize(count)
	paint.resize(count)
	for i in count:vertices[i].y-=.689
	origin.origin=Vector3(20481.82,10.7,10093.2)
	# Set a level first landing at the foot of the steps where the district
	# footway curves into the apron. Door centre is u=-2.28; sill is at +.06.
	block(Vector3(0.,-.20,1.47),Vector3(3.30,.40,.42),Color("b3a997"))
	for j in 4:
		var y:=.7-.175*j
		var z:=.21+.30*j
		block(Vector3(0.,(y-.22)*.5,z),Vector3(3.30,y+.14,.30),Color("ae9f89"))
		block(Vector3(0.,y-.02,z),Vector3(3.32,.04,.30),Color("d8cfba"))
	for side in [-1.,1.]:
		var x:float=side*1.59
		for j in [0,3]:
			var at:=Vector3(x,.7-.175*j,.21+.30*j)
			pipe(at,at+Vector3.UP*.052,.064,FOOT)
			pipe(at+Vector3.UP*.052,at+Vector3.UP*.93,.035,IRON)
		for height in [.46,.93]:
			pipe(Vector3(x,.7+height,.21),Vector3(x,.175+height,1.11),.04,IRON)

func finish(key:String, arrays:Array):
	vertices=arrays[Mesh.ARRAY_VERTEX]
	normals=arrays[Mesh.ARRAY_NORMAL]
	paint=arrays[Mesh.ARRAY_COLOR]
	if key=="13445":
		factory()
	else:
		mooring(DECKS[key])
	arrays[Mesh.ARRAY_VERTEX]=vertices
	arrays[Mesh.ARRAY_NORMAL]=normals
	arrays[Mesh.ARRAY_COLOR]=paint
