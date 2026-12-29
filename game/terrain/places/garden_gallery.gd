extends RefCounted

# 16958 is embedded in a hillside. The front drops 1.7 m below the slab,
# so the entrance is reached from the uphill side rather than downhill steps.
const ORIGIN = Vector3(23345.70,65.0,6936.07)
const ACROSS = Vector3(-.9813,0,.1924)
var wood := []
var deck:Node3D
var detail_metres := 104.
var body:StaticBody3D

func mount(parent:Node3D):
	deck=Node3D.new()
	deck.name="GardenShedGallery"
	var right=ACROSS.normalized()
	deck.transform=Transform3D(Basis(right,Vector3.UP,right.cross(Vector3.UP)),ORIGIN)
	parent.add_child(deck)
	for tint in ["8a6346","946c50","997358","89664c","664735","a57e59","746754"]:
		var paint=StandardMaterial3D.new()
		paint.albedo_color=Color(tint)
		paint.roughness=.91
		wood.append(paint)
	body=StaticBody3D.new()
	body.collision_layer=8
	body.collision_mask=0
	body.set_meta("source","stoop")
	deck.add_child(body)
	# Timber deck boards rest on a continuous pair of ledger beams.
	for i in 24:
		part(-2.,.012,-1.155+(i+.5)*.155,1.21,.06,.155,(i*3)%4,false)
	for i in 16:
		part(-1.395+(i+.5)*.155,.012,-.63,.1545,.06,1.05,(i*3+1)%4,false)
	# Treat each run of contiguous planks as one solid so the ground
	# sampler does not fall through a submillimetre seam in world space.
	box(Vector3(-2.,.012,-.705),Vector3(1.21,.06,3.72))
	box(Vector3(-.155,.012,.63),Vector3(2.48,.06,1.05))
	for u in [-2.49,-1.515]:
		part(u,-.103,.705,.14,.17,3.72,4)
	for v in [-1.04,-.205]:
		part(-.16,-.103,v,2.48,.17,.14,4)
	# Extend the existing stone plinth where the hillside falls away.
	part(0.,-1.775,.55,2.76,.71,1.27,6)
	for p in [[-2.51,-1.04,2.84],[-2.51,.01,2.05],[-2.51,1.07,1.32],
			  [-2.51,1.81,.72],[-1.51,-1.04,2.84],[-1.51,.01,2.05],
			  [-.65,-1.04,2.84],[.17,-1.04,2.84],[.99,-1.04,2.84],[.99,-.18,2.17]]:
		part(p[0],(.99-p[2])*.5,p[1],.105,p[2]+.99,.105,4)
		part(p[0],1.004,p[1],.127,.04,.127,5)
	for h in [.485,.925]:
		part(-2.51,h,.385,.079,.075,2.85,5)
		part(-.76,h,-1.04,3.5,.075,.079,5)
		part(.99,h,-.61,.079,.075,.86,5)

func part(u:float,h:float,v:float,w:float,height:float,d:float,index:int,collide:=true):
	var mesh=BoxMesh.new()
	mesh.size=Vector3(w,height,d)
	var node=MeshInstance3D.new()
	node.mesh=mesh
	node.position=Vector3(u,h,-v)
	node.material_override=wood[index]
	deck.get_node("/root/Quality").distance(node,"scenery",0.,detail_metres)
	deck.add_child(node)
	if collide:box(node.position,mesh.size)

func box(at:Vector3,size:Vector3):
	var shape=CollisionShape3D.new()
	var solid=BoxShape3D.new()
	solid.size=size
	shape.shape=solid
	shape.position=at
	body.add_child(shape)
