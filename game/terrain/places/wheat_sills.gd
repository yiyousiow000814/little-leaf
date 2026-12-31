extends RefCounted

class PantryLamp extends "res://terrain/places/antler_walk.gd":
	func _ready():
		var places=get_parent().get_parent()
		world=places.get_parent()
		if not world.get("cam"):return
		quality=get_node("/root/Quality")
		paper_material=places.materials[places.wheat_porch]
		# 11067, below the existing lantern at u=.91 on the south wall.
		points.append(Vector3(7459.15,73.22,8464.12))
		points.append(Vector3(7643.486,71.30,8331.005))
		points.append(Vector3(7302.151,66.49,8640.263))

# The rear of 11051 drops to the road. Its terrace joins the garden on the
# uphill side. Local +z is out from the door and +x runs uphill here.
func mount(holder:Node3D):
	holder.add_child(PantryLamp.new())
	preload("res://terrain/places/wheat_rear.gd").new().mount(holder)
	var deck=Node3D.new()
	var x=Vector3(-.767023,0,.641619).normalized()
	deck.transform=Transform3D(Basis(x,Vector3.UP,x.cross(Vector3.UP)),Vector3(7314.012,68.,8645.541))
	holder.add_child(deck)
	for i in 15:
		part(deck,Vector3(-.598+i*.14,-.07,.556),Vector3(.1395,.081,1.105),"896047" if i%3==0 else "986f50",false)
	for side in [.15,.982]:
		part(deck,Vector3(.383,-.178,side),Vector3(2.12,.16,.146),"543b31")
	for u in [-.607,.026,.659,1.293]:
		var height=4.72 if u<.3 else 3.86
		part(deck,Vector3(u,.98-height*.5,1.032),Vector3(.108,height,.108),"593d2c")
		part(deck,Vector3(u,1.,1.032),Vector3(.136,.048,.136),"bc9262")
	part(deck,Vector3(-.61,.98-2.32,.09),Vector3(.11,4.64,.11),"593d2c")
	for y in [.41,.93]:
		part(deck,Vector3(.345,y,1.032),Vector3(1.995,.068,.076),"a7774e")
		part(deck,Vector3(-.61,y,.566),Vector3(.073,.068,.946),"a7774e")
	part(deck,Vector3(.382,-.071,.556),Vector3(2.1,.081,1.105),"",true)
	part(deck,Vector3(1.59,-.44,.505),Vector3(.35,.553,.997),"726759")
	# 11082 has an existing side flight with a gap before the landing.
	var stair=Node3D.new()
	x=Vector3(-.624732,0,.78084).normalized()
	stair.transform=Transform3D(Basis(x,Vector3.UP,x.cross(Vector3.UP)),Vector3(7283.11,64.20,8524.912))
	holder.add_child(stair)
	part(stair,Vector3(-.806,-.582,.55),Vector3(.216,.834,1.065),"8a8074")

	# A 135 mm recess separated the stair nosing from the back edge.
	var landing=Node3D.new()
	x=Vector3(-.770878,0,.636982).normalized()
	landing.transform=Transform3D(Basis(x,Vector3.UP,x.cross(Vector3.UP)),Vector3(7317.638,68.90,8681.344))
	holder.add_child(landing)
	part(landing,Vector3(0,-.601,1.172),Vector3(1.398,.858,.162),"918476")

	# 1999. Bridge the 135 mm exposed joint between the upper mill stair
	# and its gallery. The original four risers remain in place.
	var mill:=Node3D.new()
	x=Vector3(.818169,0,-.574978).normalized()
	mill.transform=Transform3D(Basis(x,Vector3.UP,x.cross(Vector3.UP)),Vector3(7406.1364,71.,8570.8324))
	holder.add_child(mill)
	part(mill,Vector3(0,-.596,1.195),Vector3(1.39,.85,.17),"8e8174")

func part(parent,p,size,color,solid:=true):
	if color!="":
		var node=MeshInstance3D.new()
		var mesh=BoxMesh.new()
		mesh.size=size
		var mat=StandardMaterial3D.new()
		mat.albedo_color=Color(color)
		mesh.material=mat
		node.mesh=mesh
		node.position=p
		parent.get_node("/root/Quality").distance(node,"scenery",0.,104.)
		parent.add_child(node)
	if solid:
		var body=StaticBody3D.new()
		var box=BoxShape3D.new()
		box.size=size
		body.position=p
		body.collision_layer=8
		body.set_meta("source","stoop")
		var hit=CollisionShape3D.new()
		hit.shape=box
		body.add_child(hit)
		parent.add_child(body)
