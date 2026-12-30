extends StaticBody3D

# The V2 leaf and its glazing are authored about a common, unrotated pivot.
var centre: float
var swing: float
var fraction := 0.0
var hold := 0.0
var business_angle := 0.0
var resting := 0.0
var trading := true

func setup(data: Dictionary) -> void:
	name = "door"
	collision_mask = 0
	collision_layer = 16
	var hinge: Array = data["门轴"]
	position = Vector3(hinge[0], hinge[1], hinge[2])
	var direction := float(data["推开往哪边转"])
	centre = position.x + direction * float(data["宽"]) * .5
	swing = direction * deg_to_rad(78.)
	business_angle = float(data["营业时开几度"]) / 78.
	resting = business_angle
	set_open(resting)

func install_shape(data: Dictionary) -> void:
	var body := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(data["宽"] - .06, data["高"] - .05, .05)
	body.shape = box
	body.position = Vector3(data["推开往哪边转"] * data["宽"] * .5, data["高"] * .5, .02)
	add_child(body)

func set_open(value: float) -> void:
	fraction = clampf(value, 0., 1.)
	rotation.y = swing * fraction

func approach(world_position: Vector3, delta: float) -> void:
	var p: Vector3 = get_parent().to_local(world_position)
	var width := 1.22 if p.z < 0.0 else .93
	var near_door := p.y > -.95 and p.y < 2.60 and absf(p.x - centre) < width and p.z > -3.1 and p.z < 2.3
	# Do not shut through someone leaving at closing time.
	if near_door and (trading or p.z < .35 or hold > 0.):
		hold = .48
	else:
		hold = maxf(0., hold - delta)
	var target := 1. if hold > 0. else resting
	if fraction == target:return
	var phase := acos(clampf(1. - 2. * fraction, -1., 1.)) / PI
	var goal := acos(clampf(1. - 2. * target, -1., 1.)) / PI
	phase = move_toward(phase, goal, delta / (.50 if goal > phase else .82))
	set_open(target if phase == goal else .5 - .5 * cos(PI * phase))
