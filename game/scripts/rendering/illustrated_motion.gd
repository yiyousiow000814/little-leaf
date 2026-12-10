extends RefCounted
## Distance-driven short steps. Foot ground positions are persistent projected
## shoe centers, including lateral spacing. Body facing cannot move a planted
## shoe. The painter consumes these samples without blending toward the torso.
## Model positions, service clocks and movement speeds are untouched.
const CharacterGeometry=preload("res://scripts/rendering/directional_character_art.gd")

# The floor is drawn at 2:1. A stride is 20 pixels across it or 10 in
# depth, avoiding a tall body bounce on nearly vertical screen travel.
const STRIDE_PIXELS := 20.0
const STANCE_FRACTION := 0.5
const FOOT_LIFT := 1.0
const SETTLE_SECONDS := 0.15
const MAX_SUPPORT_DROP := 0.75
const MIN_SUPPORT_NEED := -5.5
const EPSILON := 0.000001
const TELEPORT_DISTANCE := 2.0

class Foot:
	var side: float
	var ground: Vector2
	var axis: Vector2
	var swing_start: Vector2
	var plant: int = 0
	var swing_angle: float
	var lift: float = 0.0
	var lift_start_phase: float = STANCE_FRACTION
	var lift_start_height: float = 0.0
	var settling: bool = false
	var settle_elapsed: float = 0.0
	var settle_start: Vector2
	var settle_target: Vector2
	var settle_lift: float = 0.0

	func _init(at: Vector2, side_value: float, axis_value: Vector2) -> void:
		side = side_value
		ground = at
		axis = axis_value
		swing_start = at
		swing_angle = axis_value.angle()
		settle_start = at
		settle_target = at

	func copy() -> Foot:
		var result := Foot.new(ground, side, axis)
		result.swing_start = swing_start
		result.plant = plant
		result.swing_angle = swing_angle
		result.lift = lift
		result.lift_start_phase = lift_start_phase
		result.lift_start_height = lift_start_height
		result.settling = settling
		result.settle_elapsed = settle_elapsed
		result.settle_start = settle_start
		result.settle_target = settle_target
		result.settle_lift = settle_lift
		return result

class Actor:
	var position: Vector2
	var floor: Vector2
	var rest_axis: Vector2
	var rest_angle: float
	var left_rest: Vector2
	var right_rest: Vector2
	var speed: float = 0.0
	var heading: Vector2 = Vector2.DOWN
	var travel_direction: Vector2 = Vector2.DOWN
	var has_heading: bool = false
	var phase: float = 0.0
	var distance: float = 0.0
	var blend: float = 0.0
	var was_moving: bool = false
	var resting := false
	var support_exchanges: int = 0
	var left_support_need: float
	var right_support_need: float
	var left: Foot
	var right: Foot

	func _init(at: Vector2, left_foot: Foot, right_foot: Foot) -> void:
		position = at
		left = left_foot
		right = right_foot

	func copy() -> Actor:
		var result := Actor.new(position, left.copy(), right.copy())
		result.floor = floor
		result.rest_axis = rest_axis
		result.rest_angle = rest_angle
		result.left_rest = left_rest
		result.right_rest = right_rest
		result.speed = speed
		result.heading = heading
		result.travel_direction = travel_direction
		result.has_heading = has_heading
		result.phase = phase
		result.distance = distance
		result.blend = blend
		result.was_moving = was_moving
		result.resting = resting
		result.support_exchanges = support_exchanges
		return result

var _actors: Dictionary = {}
var _motion_delta := -1.0
var _heading_decay := 0.0
var _blend_weight := 0.0

static func project(world: Vector2) -> Vector2:
	return Vector2((world.x - world.y) * 39.0, (world.x + world.y) * 19.5)

static func _shoe_axis(heading: Vector2) -> Vector2:
	var direction := project(heading)
	return Vector2(direction.x, direction.y * 0.96).normalized()

static func _rest_center(side: float, heading: Vector2) -> Vector2:
	var axis := _shoe_axis(heading)
	var direction := project(heading).normalized()
	var depth := clampf(direction.x * direction.y * 2.5, -1.0, 1.0)
	return Vector2(side * 3.7, -1.75 - side * depth * 0.75) + axis * 1.5

func state(key: Variant) -> Actor:
	return _actors.get(key)

static func walking_legs(actor: Actor, mirror: float, result: CharacterGeometry.WalkingLegs) -> void:
	var left := actor.left
	var right := actor.right
	result.mirror = mirror
	result.rest_axis = actor.rest_axis
	result.left_rest = actor.left_rest
	result.right_rest = actor.right_rest
	result.left_axis = left.axis
	result.right_axis = right.axis
	result.left_foot = left.ground - actor.floor - Vector2(0.0, left.lift)
	result.right_foot = right.ground - actor.floor - Vector2(0.0, right.lift)
	result.left_accent = 0.0
	result.right_accent = 0.0
	if actor.speed > 0.0:
		var blend := clampf(actor.blend, 0.0, 1.0)
		result.left_accent = CharacterGeometry._foot_lift_accent(_stance(left, actor.phase, actor.was_moving), left.lift, blend)
		result.right_accent = CharacterGeometry._foot_lift_accent(_stance(right, _wrap_phase(actor.phase + 0.5), actor.was_moving), right.lift, blend)

static func _stance(foot: Foot, phase: float, moving: bool) -> bool:
	return not foot.settling and foot.lift < EPSILON and (not moving or phase < STANCE_FRACTION - EPSILON)

func update(key: Variant, world_pos: Vector2, delta: float) -> void:
	if not world_pos.is_finite(): return
	var actor: Actor = _actors.get(key)
	if actor == null:
		_actors[key] = _new_actor(world_pos)
		return
	if delta <= 0.0 or not is_finite(delta): return
	var old_pos: Vector2 = actor.position
	if actor.resting and world_pos == old_pos: return
	actor.resting = false
	var travel := world_pos - old_pos
	var distance := travel.length()
	if distance > TELEPORT_DISTANCE:
		_actors[key] = _new_actor(world_pos)
		return
	if delta != _motion_delta:
		_motion_delta = delta
		_heading_decay = exp(-12.0 * delta)
		_blend_weight = 1.0 - exp(-14.0 * delta)
	var old_floor := actor.floor
	actor.position = world_pos
	actor.floor = project(world_pos)
	actor.speed = distance / delta
	if distance > EPSILON:
		var direction := travel / distance
		var stride := _stride_vector(direction)
		if not actor.has_heading:
			_set_heading(actor, direction)
			actor.has_heading = true
			actor.phase = 0.25
			actor.left.ground = old_floor + actor.left_rest
			actor.right.ground = old_floor + actor.right_rest
			actor.left.axis = actor.rest_axis
			actor.right.axis = actor.rest_axis
		else:
			var angle := lerp_angle(actor.heading.angle(), direction.angle(), 1.0 - _heading_decay)
			_set_heading(actor, Vector2.from_angle(angle))
		actor.blend = lerpf(actor.blend, smoothstep(0.015, 0.30, actor.speed), _blend_weight)
		var turning := actor.was_moving and actor.travel_direction.dot(direction) < 0.75
		if not actor.was_moving or turning:
			# Fit the first support interval to the shoe already on the ground.
			if actor.distance > EPSILON: _align_contact_phase(actor, old_floor, direction, stride.length())
			actor.left.settling = false
			actor.right.settling = false
			_rebase_swing(actor.left, actor.phase, old_floor, stride, actor.left_rest)
			_rebase_swing(actor.right, _wrap_phase(actor.phase + 0.5), old_floor, stride, actor.right_rest)
		_advance_feet(actor, old_floor, project(travel), stride)
		actor.distance += distance
		actor.travel_direction = direction
		actor.was_moving = true
		_update_support_needs(actor)
		_exchange_support(actor, stride)
		_raise_return_feet(actor)
	else:
		actor.speed = 0.0
		actor.blend = actor.blend * _heading_decay
		var settling := actor.has_heading and _settle_feet(actor, delta)
		actor.was_moving = false
		if settling:
			_update_support_needs(actor)
			_raise_return_feet(actor)
		if actor.blend < 0.0001: actor.blend = 0.0
		actor.resting = not settling and actor.blend == 0.0

func sample(key: Variant) -> Dictionary:
	var actor: Actor = _actors.get(key)
	return _pose(actor if actor != null else _new_actor(Vector2.ZERO))

func blended_heading(key: Variant) -> Vector2:
	var actor: Actor = _actors.get(key)
	return actor.heading if actor != null and actor.blend > .02 else Vector2.ZERO

func settled(key:Variant)->bool:
	var actor: Actor = _actors.get(key)
	if actor == null:return false
	if actor.was_moving:return false
	if not actor.has_heading:return true
	for index in 2:
		var foot: Foot = actor.left if index == 0 else actor.right
		if foot.settling or float(foot.lift)>=.01 or (foot.ground as Vector2).distance_to(actor.floor+(actor.left_rest if index==0 else actor.right_rest))>=.01:return false
	return true

func preview(key:Variant,world_pos:Vector2,delta:float)->Dictionary:
	# A frame-local, single-actor copy reuses the exact planted-foot geometry.
	# Shared contact placement cannot mutate real feet or retain preview history.
	var probe=get_script().new()
	var actor: Actor = _actors.get(key)
	if actor != null:probe._actors[key]=actor.copy()
	probe.update(key,world_pos,delta)
	return probe.sample(key)

func remove(key: Variant) -> void:
	_actors.erase(key)

func clear() -> void:
	_actors.clear()

func _new_actor(position: Vector2) -> Actor:
	var floor := project(position)
	var axis := _shoe_axis(Vector2.DOWN)
	var actor := Actor.new(position, Foot.new(floor, -1.0, axis), Foot.new(floor, 1.0, axis))
	actor.floor = floor
	_set_heading(actor, Vector2.DOWN)
	return actor


static func _set_heading(actor: Actor, heading: Vector2) -> void:
	actor.heading = heading
	var projected := project(heading)
	var unit := projected.normalized()
	var depth := clampf(unit.x * unit.y * 2.5, -1.0, 1.0)
	actor.rest_axis = Vector2(projected.x, projected.y * 0.96).normalized()
	actor.rest_angle = actor.rest_axis.angle()
	var offset := actor.rest_axis * 1.5
	actor.left_rest = Vector2(-3.7, -1.75 + depth * 0.75) + offset
	actor.right_rest = Vector2(3.7, -1.75 - depth * 0.75) + offset


func _pose(actor: Actor) -> Dictionary:
	var left_ground := actor.left.ground - actor.floor
	var right_ground := actor.right.ground - actor.floor
	var phase: float = actor.phase
	var right_phase := _wrap_phase(phase + 0.5)
	var left: Foot = actor.left
	var right: Foot = actor.right
	return {"speed":actor.speed, "heading":actor.heading, "phase":phase, "distance":actor.distance,
		"blend":actor.blend, "grounded_feet":actor.has_heading,
		"support_exchanges":actor.support_exchanges,
		"left_rest":actor.left_rest,
		"right_rest":actor.right_rest, "rest_axis":actor.rest_axis,
		"left_ground":left_ground, "right_ground":right_ground,
		"left_foot":left_ground - Vector2(0.0, left.lift),
		"right_foot":right_ground - Vector2(0.0, right.lift),
		"left_axis":left.axis, "right_axis":right.axis,
		"left_lift":left.lift, "right_lift":right.lift,
		"left_plant":left.plant, "right_plant":right.plant,
		"left_phase":phase, "right_phase":right_phase,
		"left_stance":_stance(left, phase, actor.was_moving),
		"right_stance":_stance(right, right_phase, actor.was_moving)}

func _advance_feet(actor: Actor, start: Vector2, travel: Vector2, stride: Vector2) -> void:
	var advance := Vector2(travel.x, travel.y * 2.0).length() / STRIDE_PIXELS
	var remaining := advance
	var elapsed := 0.0
	while remaining > EPSILON:
		var left_phase: float = actor.phase
		var right_phase := _wrap_phase(left_phase + 0.5)
		var step := minf(remaining, minf(_until_event(left_phase), _until_event(right_phase)))
		elapsed += step
		var position := start + travel * minf(elapsed / advance, 1.0)
		_step_foot(actor.left, left_phase, step, position, stride, actor.left_rest, actor.rest_angle)
		_step_foot(actor.right, right_phase, step, position, stride, actor.right_rest, actor.rest_angle)
		actor.phase = _wrap_phase(left_phase + step)
		remaining -= step

func _until_event(phase: float) -> float:
	return STANCE_FRACTION - phase if phase < STANCE_FRACTION - EPSILON else 1.0 - phase

static func _swing_target(phase: float, position: Vector2, stride: Vector2, rest: Vector2) -> Vector2:
	return position + stride * (1.0 - phase + STANCE_FRACTION * 0.5) + rest

static func _stride_vector(direction: Vector2) -> Vector2:
	var screen := project(direction)
	return screen * STRIDE_PIXELS / maxf(Vector2(screen.x, screen.y * 2.0).length(), EPSILON)

func _align_contact_phase(actor: Actor, position: Vector2, direction: Vector2, stride: float) -> void:
	var left_support := float(actor.phase) < STANCE_FRACTION
	if maxf(actor.left.lift, actor.right.lift) > 0.02: left_support = actor.left.lift < actor.right.lift
	var support: Foot = actor.left if left_support else actor.right
	var other: Foot = actor.right if left_support else actor.left
	var support_gap := ((support.ground as Vector2) - position - _rest_center(support.side, direction)).length()
	var other_gap := ((other.ground as Vector2) - position - _rest_center(other.side, direction)).length()
	if (actor.travel_direction as Vector2).dot(direction) < 0.75 and support_gap > stride * 0.25 and other_gap < support_gap:
		# A tight pivot can finish the short airborne step where its shoe
		# already is, then release the old support. Do not ask an old-facing
		# contact to support another half-stride across the new direction.
		# Only the remaining (at most 1px) lift lands; the shoe never slides.
		other.lift = 0.0
		other.plant += 1
		actor.phase = 0.75 if left_support else 0.25
		return
	var along := ((support.ground as Vector2) - position - _rest_center(support.side, direction)).dot(project(direction).normalized())
	var contact_phase := clampf(STANCE_FRACTION * 0.5 - along / stride, 0.0, STANCE_FRACTION - 0.04)
	actor.phase = contact_phase + (0.0 if left_support else 0.5)

func _step_foot(foot: Foot, phase: float, advance: float, position: Vector2, stride: Vector2, rest: Vector2, rest_angle: float) -> void:
	var end_phase := phase + advance
	if phase < STANCE_FRACTION - EPSILON:
		foot.lift = 0.0
		if end_phase >= STANCE_FRACTION - EPSILON:
			foot.swing_start = foot.ground
			foot.swing_angle = foot.axis.angle()
			foot.lift_start_phase = STANCE_FRACTION
			foot.lift_start_height = 0.0
		return
	var progress := clampf((end_phase - STANCE_FRACTION) / (1.0 - STANCE_FRACTION), 0.0, 1.0)
	var eased := smoothstep(0.0, 1.0, progress)
	foot.ground = (foot.swing_start as Vector2).lerp(_swing_target(end_phase, position, stride, rest), eased)
	foot.axis = Vector2.from_angle(lerp_angle(foot.swing_angle, rest_angle, eased))
	var lift_span := 1.0 - float(foot.lift_start_phase)
	var lift_progress := clampf((end_phase - float(foot.lift_start_phase)) / maxf(lift_span, EPSILON), 0.0, 1.0)
	var start_height: float = foot.lift_start_height
	foot.lift = start_height * (1.0 - smoothstep(0.0, 1.0, lift_progress)) + maxf(0.0,FOOT_LIFT - start_height) * minf(lift_span / (1.0 - STANCE_FRACTION), 1.0) * pow(sin(lift_progress * PI), 2.0)
	if progress >= 1.0 - EPSILON:
		foot.lift = 0.0
		foot.plant += 1

func _update_support_needs(actor: Actor) -> void:
	# Compute pre-exchange ground support. The renderer solves again with the
	# final lifted foot positions, while sharing projection and rest geometry.
	var floor := actor.floor
	var left := actor.left
	var right := actor.right
	var left_ankle := left.ground - floor - left.axis * 1.5
	var right_ankle := right.ground - floor - right.axis * 1.5
	var rest_axis := actor.rest_axis
	var length := CharacterGeometry.LEG_LENGTH
	var left_hip := Vector2(left.side * 3.7, actor.left_rest.y - rest_axis.y * 1.5 - length)
	var right_hip := Vector2(right.side * 3.7, actor.right_rest.y - rest_axis.y * 1.5 - length)
	var low := maxf(left_ankle.x - left_hip.x - 7.5, right_ankle.x - right_hip.x - 7.5)
	var high := minf(left_ankle.x - left_hip.x + 7.5, right_ankle.x - right_hip.x + 7.5)
	var body_x := clampf(0.0, low, high) if low <= high else (low + high) * 0.5
	actor.left_support_need = _support_drop(left_ankle, left_hip, body_x)
	actor.right_support_need = _support_drop(right_ankle, right_hip, body_x)

static func _support_drop(ankle: Vector2, hip: Vector2, body_x: float) -> float:
	var dx := ankle.x - hip.x - body_x
	dx -= clampf(dx, -2.0, 2.0)
	var length := CharacterGeometry.LEG_LENGTH
	return ankle.y - sqrt(maxf(0.0, length * length - dx * dx)) - hip.y - CharacterGeometry.HIP_COVER

func _exchange_support(actor: Actor, stride: Vector2) -> void:
	# A contact lasts only while its short leg can support the body naturally.
	# This is geometric, not a phase/frame-specific exception: if a trailing
	# support would pull the body down, first land the other shoe at its own
	# already reachable ground point, then release and lift the trailing shoe.
	# Never slide a stance point or exchange onto an ungrounded shoe.
	for index in range(2):
		var phase := _wrap_phase(float(actor.phase)+index*0.5)
		var need := actor.left_support_need if index == 0 else actor.right_support_need
		if phase>=STANCE_FRACTION-EPSILON or (need>=MIN_SUPPORT_NEED and need<=MAX_SUPPORT_DROP):continue
		var other: Foot = actor.right if index == 0 else actor.left
		var other_need := actor.right_support_need if index == 0 else actor.left_support_need
		if other_need<MIN_SUPPORT_NEED or other_need>MAX_SUPPORT_DROP or other.lift>FOOT_LIFT+EPSILON:continue
		other.lift=0.0
		other.plant+=1
		other.settling=false
		var released: Foot = actor.left if index == 0 else actor.right
		# The incoming shoe may land halfway through a short step. Give it
		# only the support distance its actual placement permits, not a new
		# full half-cycle which could leave its partner tucked into the torso.
		var direction:Vector2=actor.travel_direction
		var along:=((other.ground as Vector2)-actor.floor-_rest_center(other.side,direction)).dot(project(direction).normalized())
		var contact_phase:=clampf(STANCE_FRACTION*.5-along/stride.length(),0.0,STANCE_FRACTION-.04)
		actor.phase=contact_phase+(STANCE_FRACTION if index==0 else 0.0)
		_rebase_swing(released,_wrap_phase(actor.phase+index*.5),actor.floor,stride,actor.left_rest if index==0 else actor.right_rest)
		actor.support_exchanges+=1
		return

func _raise_return_feet(actor: Actor) -> void:
	# A returning foot is free to lift. Do not lower the whole rigid body to
	# reach an airborne shoe trailing behind a tight corner, especially when
	# a coarse frame crosses both touchdown and toe-off. Stance anchors never
	# change here; any extra clearance is explicitly exposed as foot lift.
	for index in range(2):
		var foot: Foot = actor.left if index == 0 else actor.right
		var phase := _wrap_phase(float(actor.phase)+index*0.5)
		if not foot.settling and (not actor.was_moving or phase<STANCE_FRACTION-EPSILON):continue
		foot.lift=maxf(foot.lift,actor.left_support_need if index == 0 else actor.right_support_need)

func _rebase_swing(foot: Foot, phase: float, position: Vector2, stride: Vector2, rest: Vector2) -> void:
	if phase < STANCE_FRACTION - EPSILON: return
	var eased := smoothstep(0.0, 1.0, (phase - STANCE_FRACTION) / (1.0 - STANCE_FRACTION))
	var target := _swing_target(phase, position, stride, rest)
	foot.swing_start = ((foot.ground as Vector2) - target * eased) / maxf(1.0 - eased, EPSILON)
	foot.swing_angle = foot.axis.angle()
	foot.lift_start_phase = phase
	foot.lift_start_height = foot.lift

func _settle_feet(actor: Actor, delta: float) -> bool:
	var active: Foot = actor.right if actor.right.settling else (actor.left if actor.left.settling else null)
	if active == null:
		# Finish the airborne foot first; the other shoe supports the body.
		var first: Foot = actor.left if actor.left.lift > actor.right.lift else actor.right
		var second: Foot = actor.right if first == actor.left else actor.left
		for index in 2:
			var foot: Foot = first if index == 0 else second
			var target := actor.floor + (actor.left_rest if foot==actor.left else actor.right_rest)
			if (foot.ground as Vector2).distance_to(target) < 0.01 and foot.lift < 0.01: continue
			active = foot
			active.settling = true
			active.settle_elapsed = 0.0
			active.settle_start = foot.ground
			active.settle_target = target
			active.settle_lift = foot.lift
			active.swing_angle = foot.axis.angle()
			break
	if active == null: return false
	active.settle_elapsed += delta
	var t := clampf(active.settle_elapsed / SETTLE_SECONDS, 0.0, 1.0)
	var eased := smoothstep(0.0, 1.0, t)
	active.ground = (active.settle_start as Vector2).lerp(active.settle_target, eased)
	active.axis = Vector2.from_angle(lerp_angle(active.swing_angle, actor.rest_angle, eased))
	active.lift = float(active.settle_lift) * (1.0 - eased) + FOOT_LIFT * 0.65 * pow(sin(t * PI), 2.0)
	if t >= 1.0:
		active.lift = 0.0
		active.settling = false
		active.plant += 1
	return true

static func _wrap_phase(phase: float) -> float:
	var result := fposmod(phase, 1.0)
	return 0.0 if result < EPSILON or result > 1.0 - EPSILON else result
