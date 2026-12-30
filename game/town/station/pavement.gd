extends RefCounted
## The joint meshes follow the authored walk and gutter profile. Their
## grout is about 8 mm below the wear surface of the bevelled paving stones.
## Only the walking plane needs collision, not every tile or tactile stud.
static func walking_shape(bed: MeshInstance3D) -> ConcavePolygonShape3D:
	var faces := bed.mesh.get_faces()
	if bed.name.begins_with("joint_W") or bed.name.begins_with("joint_X"):
		# The eight curved walks are drawn around the local kerb (z≈0).
		# Only extend the raised lip to meet the gutter. At both bus bays
		# the road itself meets this edge, leaving its yellow lines clear.
		for i in faces.size():
			var p := faces[i]
			if p.z > -.30 and p.z < -.11:
				p.z += .207
			# A 5 mm lap across page ends compensates for the individual
			# authored frames and millimetre world-coordinate precision.
			p.x *= 1.0005
			faces[i] = p
	elif bed.name == &"joint_N" or bed.name == &"joint_S":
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

# The last 6 mm of the drawn roundover has an almost upright normal.
# A ground ray can hit this instead of either tread and fall through to
# the dirt. Carry the horizontal contact plane only across the 22 mm
# rounded edge. The actual stones, riser faces and rails stay collidable.
# Door x, then measured heights from threshold outward (local metres).
const STEPS := {
	"shop_17373": [1.21, -.1227, -.2455],
	"shop_17370": [.04, -.1468, -.2935],
	"shop_17371": [2.42, -.1717, -.3434],
	"shop_17646": [-1.17, -.1657, -.3312, -.4969, -.6625],
	"shop_17645": [.04, -.1730, -.3460, -.5191],
	"shop_17657": [1.42, -.107],
}

static func stair_edges(shop:Node3D):
	var profile:Array=STEPS[str(shop.name)]
	var faces:=PackedVector3Array()
	for i in range(1,profile.size()):
		var z:=.08+.32*i
		var half:=.855+.18*(i-1)
		var a=Vector3(profile[0]-half,profile[i],z)
		var b=Vector3(profile[0]+half,profile[i],z)
		var inset:=Vector3.FORWARD*.022
		faces.append_array(PackedVector3Array([a,b,b+inset,a,b+inset,a+inset]))
	var shape:=ConcavePolygonShape3D.new()
	shape.backface_collision=true
	shape.set_faces(faces)
	var collision:=CollisionShape3D.new()
	collision.shape=shape
	var body:=StaticBody3D.new()
	body.collision_layer=8
	body.collision_mask=0
	body.name="StepLips"
	body.add_child(collision)
	shop.add_child(body)

static func solid(street: Node3D) -> void:
	for p in street.get_children():
		if STEPS.has(str(p.name)) and not p.has_node("StepLips"):stair_edges(p)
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
