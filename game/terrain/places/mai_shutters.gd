extends Node3D
## B34. Each hinge uses the actual reveal edge, not the outside of the trim.
var left: Node3D
var right: Node3D
var folded := false
var fraction := 1.
var goal := 1.
var span: float
var height: float
var owner_id: String
var vertices := PackedVector3Array()
var normals := PackedVector3Array()
var colors := PackedColorArray()
static var cube := BoxMesh.new().get_mesh_arrays()
static var iron := Color("463d35")

func piece(center: Vector3, size: Vector3, dye: Color):
	for i in cube[Mesh.ARRAY_INDEX]:
		vertices.append(center+cube[Mesh.ARRAY_VERTEX][i]*size)
		normals.append(cube[Mesh.ARRAY_NORMAL][i])
		colors.append(dye)

func finish(parent,paint):
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = vertices
	arrays[Mesh.ARRAY_NORMAL] = normals
	arrays[Mesh.ARRAY_COLOR] = colors
	var sheet := MeshInstance3D.new()
	sheet.mesh = ArrayMesh.new()
	sheet.mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
	sheet.material_override = paint
	parent.add_child(sheet)
	vertices.clear()
	normals.clear()
	colors.clear()

func panel(parent, side, dye, paint, inner):
	var leaf := Node3D.new()
	parent.add_child(leaf)
	leaf.position.x = -side*span if inner else side*span*(2 if folded else 1)
	# The secondary knuckle sits on the room side when shut. Its pin
	# offsets both leaves so their faces do not intersect in the stack.
	if inner: leaf.position.z = -.027
	var z := .027 if inner else 0.
	var mid: float = -side*span*.5
	var rail := minf(.054,span*.13)
	piece(Vector3(mid,0,z),Vector3(span,height,.030),dye)
	for face in [-1,1]:
		var depth: float = z+face*.018
		for edge in [-1,1]:
			piece(Vector3(mid+edge*(span-rail)*.5,0,depth),Vector3(rail,height,.006),dye.lightened(.045))
			piece(Vector3(mid,edge*(height-.065)*.5,depth),Vector3(span-rail*2,.065,.006),dye)
		for j in 10:
			var y := (height-.16)*(j-4.5)/10.
			piece(Vector3(mid,y,depth),Vector3(span-rail*2,.016,.007),dye.darkened(.25))
	for y in [-height*.34,height*.34]:
		piece(Vector3(-side*.046,y,z-.022),Vector3(.092,.026,.009),iron)
		piece(Vector3(0,y,z-.024),Vector3(.016,.086,.016),iron)
	if not folded or inner:
		piece(Vector3(-side*(span-.032),0,z+.024),Vector3(.059,.031,.012),iron)
		if side==-1:piece(Vector3(span,0,z+.036),Vector3(.086,.014,.012),iron.lightened(.12))
	finish(leaf,paint)
	if folded and not inner: panel(leaf,side,dye,paint,true)
	return leaf

func mount(parent, row, paint):
	owner_id = row[0]
	position = Vector3(row[2],row[3]+row[7]*.5,row[4])
	rotation.y = -row[5]
	span = row[6]
	height = row[7]
	folded = row[9]==2
	position += basis.z*.086
	parent.add_child(self)
	left = panel(self,-1,Color(row[8]),paint,false)
	right = panel(self,1,Color(row[8]),paint,false)
	for side in [-1,1]:
		var x: float = side*span*(2.58 if folded else 1.60)
		var outer := .096 if folded else .043
		piece(Vector3(x,-height*.5-.04,(outer-.086)*.5),Vector3(.019,.019,outer+.09),iron)
		piece(Vector3(x,-height*.5,outer),Vector3(.018,.09,.018),iron)
	finish(self,paint)
	add_to_group("mai_shutters")
	pose()
	set_process(false)

func pose():
	left.rotation.y = -PI*fraction
	right.rotation.y = PI*fraction
	if folded:
		left.get_child(1).rotation.y = PI*fraction
		right.get_child(1).rotation.y = -PI*fraction

func toggle():
	goal = 1.-goal
	set_process(true)

func _process(delta):
	fraction = move_toward(fraction,goal,delta/1.15)
	pose()
	if fraction==goal: set_process(false)

static func aimed(world):
	var cam = world.cam
	var best := 2.65
	var picked
	for s in world.get_tree().get_nodes_in_group("mai_shutters"):
		if not world.is_ancestor_of(s) or not s.is_visible_in_tree(): continue
		var origin: Vector3 = s.to_local(cam.global_position)
		if origin.length_squared()>12.: continue
		var dir: Vector3 = s.global_basis.inverse()*(-cam.global_basis.z)
		if absf(dir.z)<.1: continue
		var travel := -origin.z/dir.z
		if travel<0. or travel>=best: continue
		var pt := origin+dir*travel
		if absf(pt.x)>s.span*(3. if s.folded else 2.) or absf(pt.y)>s.height*.5: continue
		picked = s
		best = travel
	return picked
