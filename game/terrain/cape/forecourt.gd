extends RefCounted
# #740 f26bba94, South Cape. Coordinates relative to the original storefront:
# X runs to a visitor's right, Z points toward the street.
static func fit(yard:Node3D,key:String,world):
	if key not in ["12183_yard","12186_yard","2021_yard"]:return
	var props=yard.get_children()
	if key=="12183_yard":
		for bench in props:
			var left:bool=bench.position.x<0.
			# Stone skirt is 6 cm proud. Put the rear edge of the actual
			# 35 cm seat 6 mm clear of the skirt. The pavers slope across it.
			bench.position.z=.241
			bench.position.y=.006 if left else .043
			var base=box(yard,bench.position-Vector3.UP*.072,Vector3(1.35,.144,.342),"b1a99b")
			base.name="FootingLeft" if left else "FootingRight"
	elif key=="12186_yard":
		var rack:MeshInstance3D=props[0]
		var bounds:=rack.get_aabb()
		rack.scale.z=.50/bounds.size.z
		# The stone window sill projects 194 mm. Leave it uncovered.
		rack.position.z=.201-bounds.position.z*rack.scale.z
		rack.position.y=-.044
		var bike:MeshInstance3D=props[1]
		bike.position=Vector3(4.025,0.,-2.43)
		# The long axis of the original bicycle already runs down this wall.
		var back=yard.to_global(bike.position-Vector3.BACK*.56)
		var front=yard.to_global(bike.position+Vector3.BACK*.56)
		var h0:float=world.height_at(back.x,back.z) if world.has_method("height_at") else yard.global_position.y-.11
		var h1:float=world.height_at(front.x,front.z) if world.has_method("height_at") else h0
		bike.position.y=(h0+h1)*.5-yard.global_position.y-.003
		bike.rotation.x=-atan2(h1-h0,1.12)
	else:
		# A straight push would go through the closed wall. Follow the
		# diagonal to the free apron alongside the rack's main opening.
		props[0].position=Vector3(1.95,-.003,.5+sqrt(.7*.7-.25*.25))
	yard.add_to_group("world_interiors")

static func box(parent:Node3D,p:Vector3,size:Vector3,tint:String)->MeshInstance3D:
	var shape=BoxMesh.new()
	shape.size=size
	var m=StandardMaterial3D.new()
	m.albedo_color=Color(tint)
	m.roughness=.9
	shape.material=m
	var slab=MeshInstance3D.new()
	slab.mesh=shape
	slab.position=p
	parent.add_child(slab)
	return slab
