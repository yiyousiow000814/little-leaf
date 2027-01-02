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

func mount(holder:Node3D):
	holder.add_child(PantryLamp.new())
	preload("res://terrain/places/wheat_rear.gd").new().mount(holder)
	# A 135 mm recess separated the stair nosing from the back edge.
	var landing=Node3D.new()
	var x=Vector3(-.770878,0,.636982).normalized()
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
