extends RefCounted
## The five joint meshes follow the authored walk and gutter profile. Their
## grout is about 8 mm below the wear surface of the bevelled paving stones.
## Only the walking plane needs collision, not every tile or tactile stud.
static func walking_shape(bed: MeshInstance3D) -> ConcavePolygonShape3D:
	var faces := bed.mesh.get_faces()
	if bed.name == &"joint_N" or bed.name == &"joint_S":
		# The joint mesh leaves a 20 cm strip open for the kerbstones.
		# Extend its top across the stones. Ground rays then step down
		# once, 13.2 cm, to the authored gutter (also on the joint mesh).
		var line := bed.mesh.get_aabb().end.z - .5
		var rim := {}
		for v in faces:
			if absf(v.z - line) < .001:
				rim[v.x] = v
		var cuts := rim.keys()
		cuts.sort()
		assert(cuts.size() > 1)
		for i in range(1, cuts.size()):
			var a: Vector3 = rim[cuts[i-1]]
			var b: Vector3 = rim[cuts[i]]
			var d := Vector3.BACK * .2
			faces.append_array(PackedVector3Array([a,b,b+d,a,b+d,a+d]))
	var shape := ConcavePolygonShape3D.new()
	shape.backface_collision = true
	shape.set_faces(faces)
	return shape

static func solid(street: Node3D) -> void:
	for p in street.get_children():
		if not String(p.name).begins_with("paving_") or p.has_node("WalkingPlane"):
			continue
		var bed := p.get_node("joint_" + String(p.name).trim_prefix("paving_")) as MeshInstance3D
		var surface := walking_shape(bed)
		var collider := CollisionShape3D.new()
		collider.shape = surface
		collider.transform = bed.transform
		collider.position.y += .008
		var body := StaticBody3D.new()
		body.name = "WalkingPlane"
		body.collision_layer = 8
		body.collision_mask = 0
		p.add_child(body)
		body.add_child(collider)
