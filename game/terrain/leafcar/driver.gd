extends RefCounted
## B35. Each transition waits for the actual hinge, including on a slow frame.
enum {FOOT, BOARD, SHUT, ROAD, ALIGHT, CLOSE}
var phase := FOOT
var car
var host
var speed := 0.
var turn := 0.
var distance := 0.
var residue := Vector3.ZERO
var seconds := 0.
var exit_at := Vector3.ZERO
var probe := PhysicsShapeQueryParameters3D.new()
var ray := PhysicsRayQueryParameters3D.new()
var denied := 0.
var ignored: Array[RID] = []

func _init(world):
	host = world
	var box := BoxShape3D.new()
	box.size = Vector3(1.62,1.39,3.51)
	probe.shape = box
	probe.collision_mask = host.walk.WALLS
	ray.collision_mask = host.walk.WALLS

func active() -> bool:
	return phase != FOOT

func stand(node) -> Vector3:
	return node.to_global(node.KIT.v3(node.kit["数"]["点"]["上车站_右"]))

func nearby():
	var walk = host.walk
	if not walk.enabled or walk.sitting or walk.holding: return null
	for node in host.get_tree().get_nodes_in_group("leaf_drivable"):
		if not host.is_ancestor_of(node) or node.is_queued_for_deletion(): continue
		if node.global_position.distance_squared_to(walk.foot)>8.: continue
		if stand(node).distance_to(walk.foot)<.94: return node
	return null

func clear_door(node) -> bool:
	var at := stand(node)
	at.y = host.walk.ground(at)
	if absf(at.y-node.global_position.y)>.28 or host.walk.barrier(at): return false
	# Clear the entire volume outside the sill swept by the 60 degree door.
	var space = host.get_world_3d().direct_space_state
	var size: Vector3 = probe.shape.size
	probe.shape.size = Vector3(.91,1.28,1.12)
	probe.transform = node.global_transform.translated_local(Vector3(1.25,.88,-.08))
	var free = space.intersect_shape(probe,1).is_empty()
	probe.shape.size = size
	exit_at = at
	return free

func update_exclusions():
	# Exclude the walker's elevator presence detector as well as our body.
	ray.exclude = ignored + host.walk.cast.exclude
	probe.exclude = ignored + host.walk.probe.exclude

func action():
	if phase == FOOT:
		var node = nearby()
		if not node: return
		ignored.clear()
		for b in node.find_children("*","AnimatableBody3D",true,false):
			ignored.append(b.get_rid())
		update_exclusions()
		if not clear_door(node):
			denied = 1.5
			return
		if node.has_meta("fleet_model") and node.get_parent()!=host:
			host.get_node("places").fleet.claimed[node.position] = true
			node.reparent(host)
		car = node
		car.lamps_auto = true
		host.walk.remainder = Vector3.ZERO
		host.walk.motion = Vector3.ZERO
		turn = 0.
		distance = 0.
		residue = Vector3.ZERO
		phase = BOARD
	elif phase == ROAD and absf(speed)<.06:
		if not clear_door(car):
			denied = 1.5
			return
		speed = 0.
		car.braking = false
		phase = ALIGHT
	else: return
	car.goal.y = 1.
	denied = 0.

func prompt() -> String:
	var zh := TranslationServer.get_locale().begins_with("zh")
	if denied>0.: return "请给右车门留出空间" if zh else "Leave room beside the right door"
	if phase == ROAD:
		var keys := "空格 刹车    E 停车后下车" if zh else "Space brake    E exit when stopped"
		return "%d km/h    WASD    %s" % [roundi(absf(speed)*3.6),keys]
	if phase == FOOT and nearby():
		return "E  ·  驾驶" if zh else "E  ·  Drive"
	return ""

func follow():
	var target: Vector3 = car.global_position+Vector3.UP*1.02
	var back: Vector3 = car.global_basis.z
	var eye: Vector3 = target+back*5.65+Vector3.UP*1.53
	ray.from = target
	ray.to = eye
	var hit = host.get_world_3d().direct_space_state.intersect_ray(ray)
	if hit:
		eye = hit.position+eye.direction_to(target)*.18
		if eye.distance_to(target)<1.95: eye = target+Vector3.UP*3.2+back*.65
	host.cam.look_at_from_position(eye,target-back*.45)
	host.cam.fov = 59.

func tick(delta: float, input: Vector3, brake: bool):
	var walk = host.walk
	var dt := minf(delta,.08)
	denied = maxf(0.,denied-dt)
	seconds -= dt
	if seconds<=0.:
		walk.refresh()
		update_exclusions()
		seconds = .14
	match phase:
		BOARD, ALIGHT:
			if car.openings.y>=1.:
				if phase == ALIGHT:
					walk.foot = exit_at
					host.cam.look_at_from_position(exit_at+Vector3.UP*walk.EYE,car.global_position+Vector3.UP*1.1)
					host.cam.fov = 72.
					walk.spawn_retry = 0.
					phase = CLOSE
				else:
					phase = SHUT
				car.goal.y = 0.
		SHUT:
			if car.openings.y<=0.: phase = ROAD
		CLOSE:
			if car.openings.y<=0.:
				car = null
				phase = FOOT
		ROAD:
			var slowing := brake or speed*input.z>0.
			var goal := 0. if slowing else -input.z*(4. if input.z>0. else 12.)
			speed = move_toward(speed,goal,dt*(8. if slowing else (1.65 if goal==0. else 3.4)))
			turn = move_toward(turn,-input.x*deg_to_rad(32.)/(1.+.008*speed*speed),dt*1.65)
			car.braking = slowing
			var steps := maxi(1,ceili(absf(speed)*dt/.10))
			for i in steps:
				if not roll(speed*dt/steps):
					speed = 0.
					break
	if phase in [SHUT, ROAD, ALIGHT]:
		walk.foot = car.global_position
		follow()
	walk.update_seat_hint(false)
	host.update_lod()

# Rear axle follows the steering circle. Fit the chassis to the four tyre
# contacts rather than pitching the whole model from a single terrain normal.
func roll(ds: float) -> bool:
	if is_zero_approx(ds):
		car.drive(0.,turn)
		return true
	var wheel: Dictionary = car.kit["数"]["轮"]
	var front: float = wheel["前轴"]
	var rear: float = wheel["后轴"]
	var span := rear-front
	var angle := ds*tan(turn)/span
	var old: Transform3D = car.global_transform
	var back := old.basis.z.slide(Vector3.UP).normalized()
	var offset := residue+old.basis.z*rear-back.rotated(Vector3.UP,angle*.5)*ds-back.rotated(Vector3.UP,angle)*rear
	var center := old.origin+offset
	var axle := center+back.rotated(Vector3.UP,angle)*rear
	back = back.rotated(Vector3.UP,angle)
	var right := Vector3.UP.cross(back)
	var space = host.get_world_3d().direct_space_state
	var points: Array[Vector3] = []
	for z in [front,rear]:
		for x in [-.65,.65]:
			var point := axle+back*(float(z)-rear)+right*float(x)
			point.y = (old*Vector3(x,0.,z)).y
			ray.from = point+Vector3.UP*.22
			ray.to = point-Vector3.UP*.28
			var h = space.intersect_ray(ray)
			var y: float = host.height_at(point.x,point.z)
			if h:
				if h.normal.y<.74: return false
				y = h.position.y
			if absf(y-point.y)>.175:
				return false
			point.y = y
			points.append(point)
	var a := (points[0]+points[1])*.5
	var b := (points[2]+points[3])*.5
	var up := (b-a).cross(points[1]-points[0]+points[3]-points[2]).normalized()
	if up.y<.944: return false
	back = (b-a).normalized()
	center.y = lerpf(a.y,b.y,-front/span)
	var pose := Transform3D(Basis(up.cross(back),up,back),center)
	probe.transform = pose.translated_local(Vector3.UP*.91)
	if not space.intersect_shape(probe,1).is_empty():
		return false
	car.global_transform = pose
	residue = (offset-(car.global_position-old.origin)).slide(Vector3.UP)
	car.drive(ds,turn)
	distance += absf(ds)
	return true
