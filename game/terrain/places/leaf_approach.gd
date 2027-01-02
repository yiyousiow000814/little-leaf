extends RefCounted
## Lower flights beyond the seven existing porch risers in Little Leaf.
## Each origin is the original doorway; local +Z faces the street.
var materials := {}
var root: Node3D

func mount(holder:Node3D):
	for color in ["c1ad92","87523c","3d615e"]:
		var mat:=StandardMaterial3D.new()
		mat.albedo_color=Color(color)
		mat.roughness=.89
		materials[color]=mat
	# Workshop 807: return the existing first stone step around the open
	# side of the landing. Its exposed 33 cm lip caught the foot below it.
	_frame(holder,"807",Vector3(8984.7027,86.3,6792.1069),Vector3(.725,0,-.6888))
	_step(-.897,.602,.34,1.184,-.21,-.57)
	_frame(holder,"17719",Vector3(9085.8804,71.8,7022.7134),Vector3(.5724,0,.82))
	_lower_flight(.151)
	_frame(holder,"1544",Vector3(9448.79,67.,7011.83),Vector3(-.0318,0,-.9995))
	# The warehouse has 1.14 m left to descend. Turn parallel to the
	# street at the landing, so the flight stays clear of the road.
	_backing(4.72,-2.66)
	_step(0.,3.962,4.72,1.32,-1.24,-2.66)
	for i in range(1,8):
		_step(2.36+(i-.5)*.30,3.962,.30,1.32,-1.24-.162*i,-2.66)
	_rail(Vector3(-2.315,-1.24,3.302),Vector3(-2.315,-1.24,4.577))
	_rail(Vector3(-2.315,-1.24,4.577),Vector3(2.315,-1.24,4.577))
	for z in [3.347,4.577]:
		_rail(Vector3(2.315,-1.24,z),Vector3(4.385,-2.374,z))

func _frame(holder:Node3D,id:String,origin:Vector3,right:Vector3):
	root=Node3D.new()
	root.name="LeafLanding"+id
	right=right.normalized()
	root.transform=Transform3D(Basis(right,Vector3.UP,right.cross(Vector3.UP)),origin)
	holder.add_child(root)

func _backing(width:float,bottom:float):
	# The original flight has thin slabs. Masonry below each slab
	# closes the daylight gap without duplicating its walking face.
	for i in range(1,8):
		_step(0.,1.05+i*.30,width-.024,.30,-.24-i*.17,bottom)

func _lower_flight(rise:float):
	_backing(1.45,-2.08)
	_step(0.,3.902,1.45,1.2,-1.24,-2.08)
	for i in [1,2]:
		_step(0.,4.502+(i-.5)*.30,1.45,.30,-1.24-i*rise,-2.08)

	for x in [-.68,.68]:
		_rail(Vector3(x,-1.24,3.302),Vector3(x,-1.24,4.502))
		_rail(Vector3(x,-1.24,4.502),Vector3(x,-1.24-2.*rise,5.012))

func _step(x:float,z:float,width:float,depth:float,level:float,bottom:float):
	_box(Vector3(x,(level+bottom)*.5,z),Vector3(width,level-bottom,depth),"c1ad92")

func _rail(a:Vector3,b:Vector3):
	var span:=b-a
	var n:=ceili(span.length()/.8)
	# Start posts already stand at the original flight or prior end.
	for i in range(1,n+1):
		_box(a.lerp(b,float(i)/n)+Vector3.UP*.475,Vector3(.046,1.29,.046),"3d615e")
	var side:=span.cross(Vector3.UP).normalized()
	var basis:=Basis(span.normalized(),side.cross(span).normalized(),side)
	for h in [.52,1.12]:
		var w:=.06 if h>1. else .035
		_box((a+b)*.5+Vector3.UP*h,Vector3(span.length(),w,w),"87523c" if h>1. else "3d615e",basis)

func _box(center:Vector3,size:Vector3,color:String,basis:Basis=Basis.IDENTITY):
	var node:=MeshInstance3D.new()
	var mesh:=BoxMesh.new()
	mesh.size=size
	node.mesh=mesh
	node.material_override=materials[color]
	node.transform=Transform3D(basis,center)
	root.get_node("/root/Quality").distance(node,"scenery",0.,104.)
	root.add_child(node)
	var body:=StaticBody3D.new()
	body.collision_layer=8
	body.collision_mask=0
	body.set_meta("source","stoop")
	var shape:=CollisionShape3D.new()
	var box:=BoxShape3D.new()
	box.size=size
	shape.shape=box
	body.add_child(shape)
	node.add_child(body)
