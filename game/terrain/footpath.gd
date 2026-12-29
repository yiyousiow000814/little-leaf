extends RefCounted
## Free first-person inspection in world.tscn. All probes operate in the same
## world as the camera and the active stream, including across door thresholds.
const EYE := 1.51
const STEP := .295
const WALLS := 1 | 8 | 16
var world
var foot := Vector3.ZERO
var motion := Vector3.ZERO
var attached := {}
var check_time := 0.
var probe := PhysicsShapeQueryParameters3D.new()
var cast := PhysicsRayQueryParameters3D.new()
var enabled := false

func _init(scene):
	world = scene
	var body := CapsuleShape3D.new()
	body.radius = .185
	body.height = 1.27
	probe.shape = body
	probe.collision_mask = WALLS
	cast.collision_mask = 1 | 8
	cast.hit_back_faces = true

func enter(where: Vector3):
	enabled = true
	foot = where - EYE * Vector3.UP
	motion = Vector3.ZERO
	world.manual = true
	world.cam.position = where
	world.cam.fov = 72.
	world.cam.near = .047
	world.update_lod(true)
	# Loading the page replaces the coarse DEM. Re-sample now so entering
	# walk mode above a raised garden doesn't strand the camera underground.
	foot.y = world.height_at(foot.x,foot.z)
	world.cam.position.y = foot.y+EYE
	check_time = 0.

func leave():
	enabled = false
	for body in attached.values():
		if is_instance_valid(body):
			body.queue_free()
	attached.clear()

func _nearby(node, keep, furniture=false):
	if not node is MeshInstance3D or not node.mesh or node.is_in_group("world_entry_leaf"):
		return
	var box: AABB = node.global_transform * node.get_aabb()
	if not box.grow(6.).has_point(foot):
		return
	var key = node.get_instance_id()
	keep[key] = true
	if attached.has(key):
		return
	var shape = CollisionShape3D.new()
	if furniture and not node.get_meta("use_geometry",false):
		# A local oriented footprint also follows a moved piece of furniture.
		var bounds: AABB = node.get_aabb()
		if box.size.y < .08:
			shape.free()
			return
		var volume := BoxShape3D.new()
		volume.size = bounds.size.max(Vector3.ONE*.012)
		shape.shape = volume
		shape.position = bounds.get_center()
	else:
		shape.shape = node.mesh.create_trimesh_shape()
		if not shape.shape:
			shape.free()
			return
		shape.shape.backface_collision = true
	var body := StaticBody3D.new()
	body.collision_layer = 16 if furniture else 8
	body.collision_mask = 0
	body.add_child(shape)
	node.add_child(body)
	attached[key] = body

func refresh():
	var keep := {}
	var places = world.get_node_or_null("places")
	if places:
		for k in places.active:
			if k<0 or not places.cells[k][0].grow(7.).has_point(foot):
				continue
			if places.cells[k][1] == 3:
				continue
			for m in places.active[k].get_children():
				_nearby(m,keep)
	for district in ["cape", "outland", "outland_ground"]:
		var stream = world.get_node_or_null(district)
		if stream:
			for m in stream.active.values():
				_nearby(m,keep)
	for room in world.get_tree().get_nodes_in_group("world_interiors"):
		if not world.is_ancestor_of(room):
			continue
		for m in room.get_children():
			_nearby(m,keep,true)
	for key in attached.keys():
		if not keep.has(key):
			if is_instance_valid(attached[key]):
				attached[key].queue_free()
			attached.erase(key)

func ground(at: Vector3) -> float:
	cast.from = at + Vector3.UP * STEP
	cast.to = at - Vector3.UP * .62
	var result = world.get_world_3d().direct_space_state.intersect_ray(cast)
	if not result.is_empty() and abs(result.normal.y)>.48:
		return result.position.y
	return world.height_at(at.x,at.z)

func barrier(at: Vector3) -> bool:
	probe.transform = Transform3D(Basis.IDENTITY,at+Vector3.UP*.966)
	return not world.get_world_3d().direct_space_state.intersect_shape(probe,1).is_empty()

func advance(step:Vector3) -> bool:
	var dest := foot + step
	var y := ground(dest)
	if absf(y-foot.y) > STEP + .002:
		return false
	dest.y = y
	if barrier(dest):
		return false
	foot = dest
	return true

func move(delta:float, input:Vector3):
	check_time -= delta
	if check_time<=0.:
		check_time = .3
		refresh()
	var dt := minf(delta,.08)
	motion = motion.move_toward(input,dt*6.3)
	var stride := motion*dt
	var parts := maxi(1,ceili(stride.length()/.053))
	stride /= float(parts)
	if motion.length_squared()>.000001:
		for j in parts:
			if not advance(stride):
				advance(Vector3(stride.x,0,0))
				advance(Vector3(0,0,stride.z))
	else:
		var floor_y := ground(foot)
		if absf(floor_y-foot.y)<STEP:foot.y=floor_y
	var y := lerpf(world.cam.position.y,foot.y+EYE,1.-exp(-13.*dt))
	world.cam.position=Vector3(foot.x,y,foot.z)
	world.update_lod()
