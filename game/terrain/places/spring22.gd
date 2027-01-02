extends RefCounted
## #740 4e1b9fef. Metres east / altitude / south. Keep the walls intact.
static func mount(root: Node3D, slug: String, stone: Material):
	if slug == "cherry":
		# Open-front stall. The pavement is flush with the floor, no stairs.
		slab(root, stone, Vector3(21206.94,47.69,12922.9), 2.24,3.3,.57,-.0092)
		return
	# Filtration yard, outside flight and turn through the existing opening.
	for i in 8:
		slab(root, stone, Vector3(24313.26,39.26+.17*i,6124.37-.39*i), 1.76,.39,.42+.12*i)
	slab(root, stone, Vector3(24313.26,40.45,6119.86), 1.76,3.17,.75)
	slab(root, stone, Vector3(24311.29,40.456,6118.38), 4.14,1.54,.86,atan2(.383,.9238))

	# Five independent doorway treads on the building's own axis.
	var gate := Vector3(24310.7562,41.3,6115.277)
	var axis := Vector3(-.383,0.,.9238)
	for i in 5:
		slab(root, stone, gate + axis * (.165+i*.39) - Vector3.UP*(i*.17), 2.16,.39,1.12-i*.12,atan2(.383,.9238))

static func slab(root: Node3D, stone: Material, top: Vector3, width: float, depth: float, height: float, heading := 0.):
	var block := BoxMesh.new()
	block.size = Vector3(width,height,depth)
	var model := MeshInstance3D.new()
	model.mesh = block
	model.material_override = stone
	model.transform = Transform3D(Basis(Vector3.UP,-heading),top - Vector3.UP*(height*.5))
	root.add_child(model)
	root.get_node("/root/Quality").distance(model,"scenery",0.,104.)
	var body := StaticBody3D.new()
	body.collision_layer = 8
	body.collision_mask = 0
	body.set_meta("source","stoop")
	var shape := CollisionShape3D.new()
	var solid := BoxShape3D.new()
	solid.size = block.size
	shape.shape = solid
	body.add_child(shape)
	model.add_child(body)
