extends "res://terrain/stream_quality.gd"
## B62. The supplied car tower 17288 in 长桥镇, 长桥镇/停车塔_17288 in PR 740.
## The model is used as delivered. Its flat colours become vertex paint, so the
## tower shares the finish of the houses around it and draws in a few calls.
const DIR := "res://terrain/parking/17288/"
const DOOR := Vector3(21431.87, 14.4, 7667.28)
const TURN := 1.594
const KEEP := 260.0        # the near model is only built for the street
const SWAP := 80.0
const DECKS := [3.0, 5.3, 7.6, 9.9, 12.2, 14.5, 16.4, 18.3, 20.2]
const SHIFT := 17.0        # seconds between two runs of the lift
const SPEED := .8          # metres a second

var near: Node3D
var far: Node3D
var parts := {}
var lamps: Array[OmniLight3D] = []
var opaque: ShaderMaterial
var pane: ShaderMaterial
var bulbs: ShaderMaterial
var fence: Array[CollisionShape3D] = []

# Lift cycle. The plate waits on the ground with both folding gates open.
var phase := 0             # 0 wait, 1 close, 2 up, 3 rest, 4 down, 5 open
var clock := 0.0
var level := 0.0
var aim := 0.0
var shut := 0.0            # 0 folding gates folded and roller door up, 1 closed
var swing := {"小门_左": 0.0, "小门_右": 0.0, "修理门": 0.0}
var day := -1.0

func _ready() -> void:
	set_process(false)
	var paint = preload("res://town/shell_paint.gd")
	opaque = paint.make(Color(.565, .565, .575), .87)
	pane = paint.make(Color(.86, .96, 1., .999), .24)
	bulbs = paint.make(Color(.565, .565, .575), .87, Color("ffd58a"))

func frame() -> Transform3D:
	# 17288_停车塔.json measures the heading from east, the front looks west.
	return Transform3D(Basis(Vector3.UP, -TURN), DOOR)

func _stream(eye: Vector3) -> void:
	var gap := eye.distance_to(DOOR)
	var reach := maxf(1700. * horizon_scale, flight_radius())
	if gap < reach and not far:
		far = build("17288_远")
		add_child(far)
		for mesh in far.find_children("*", "MeshInstance3D", true, false):
			mesh.visibility_range_begin = SWAP
			mesh.visibility_range_begin_margin = 4.
		far.add_child(crossing())
	elif gap > reach + 160. and far:
		far.queue_free()
		far = null
	if gap < KEEP and not near:
		near = build("17288")
		add_child(near)
		for mesh in near.find_children("*", "MeshInstance3D", true, false):
			mesh.visibility_range_end = SWAP + 2.
			mesh.visibility_range_end_margin = 4.
		furnish()
		set_process(true)
	elif gap > KEEP + 60. and near:
		set_process(false)
		near.queue_free()
		near = null
		parts.clear()
		lamps.clear()
		fence.clear()

# One surface of paint, one of glass and one of lit bulbs for every moving part.
func build(model: String) -> Node3D:
	var source: Node3D = load(DIR + model + ".glb").instantiate()
	var root := Node3D.new()
	root.transform = frame()
	root.name = model
	for part in source.get_children():
		var bank := {}
		var meshes := part.find_children("*", "MeshInstance3D", true, false)
		if part is MeshInstance3D: meshes.append(part)
		for item: MeshInstance3D in meshes:
			var local: Transform3D = Transform3D.IDENTITY
			var step: Node3D = item
			while step != part:
				local = step.transform * local
				step = step.get_parent()
			for i in item.mesh.get_surface_count():
				var material: BaseMaterial3D = item.mesh.surface_get_material(i)
				var slot := pane if material.albedo_color.a < 1. else (bulbs if material.resource_name == "bulb" else opaque)
				if not bank.has(slot): bank[slot] = [PackedVector3Array(), PackedVector3Array(), PackedColorArray()]
				var arrays := item.mesh.surface_get_arrays(i)
				var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
				var normals: PackedVector3Array = arrays[Mesh.ARRAY_NORMAL]
				var order = arrays[Mesh.ARRAY_INDEX]
				var count: int = order.size() if order != null else points.size()
				var tint := material.albedo_color
				var dull := PackedColorArray()
				dull.resize(count)
				dull.fill(tint)
				bank[slot][2].append_array(dull)
				var v := PackedVector3Array()
				var n := PackedVector3Array()
				v.resize(count)
				n.resize(count)
				for k in count:
					var j: int = order[k] if order != null else k
					v[k] = local * points[j]
					n[k] = local.basis * normals[j]
				bank[slot][0].append_array(v)
				bank[slot][1].append_array(n)
		var node := MeshInstance3D.new()
		node.mesh = ArrayMesh.new()
		for slot in bank:
			var surface := []
			surface.resize(Mesh.ARRAY_MAX)
			surface[Mesh.ARRAY_VERTEX] = bank[slot][0]
			surface[Mesh.ARRAY_NORMAL] = bank[slot][1]
			surface[Mesh.ARRAY_COLOR] = bank[slot][2]
			node.mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, surface)
			node.mesh.surface_set_material(node.mesh.get_surface_count() - 1, slot)
		node.name = part.name
		node.transform = part.transform
		root.add_child(node)
		if model == "17288": parts[String(part.name)] = node
	source.free()
	return root

# The supplied paving runs on to the pavement, whose kerb is already lowered
# here. Same stones, same rows and same edge stones as in front of the tower.
const HALF := 3.1
const FROM := Vector2(5.56, .045)  # end of the supplied paving, its height
const TILL := Vector2(8.40, .023)  # back edge of the pavement
const STONES := [Color(.61, .552, .468), Color(.515, .462, .392), Color(.423, .381, .332)]
const MORTAR := Color(.266, .238, .212)
const ROW := .447
const BORDER := .17

func lie(x: float, z: float, drop := 0.) -> Vector3:
	return Vector3(x, remap(z, FROM.x, TILL.x, FROM.y, TILL.y) - drop, z)

func quad(tool: SurfaceTool, a: Vector3, b: Vector3, c: Vector3, d: Vector3) -> void:
	tool.set_normal((c - a).cross(b - a).normalized())
	for p in [a, b, c, a, c, d]: tool.add_vertex(p)

func stone(tool: SurfaceTool, box: Rect2, tone: int) -> void:
	var out := box.grow(-.009)
	if out.size.x < .05 or out.size.y < .05: return
	var top := out.grow(-.012)
	tool.set_color(STONES[tone].linear_to_srgb())
	var ring := []
	for r in [out, top]:
		var drop := .009 if r == out else 0.
		ring.append([lie(r.position.x, r.position.y, drop), lie(r.end.x, r.position.y, drop), lie(r.end.x, r.end.y, drop), lie(r.position.x, r.end.y, drop)])
	quad(tool, ring[1][0], ring[1][1], ring[1][2], ring[1][3])
	for k in 4:
		var n := (k + 1) % 4
		quad(tool, ring[0][k], ring[0][n], ring[1][n], ring[1][k])

func crossing() -> MeshInstance3D:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	tool.set_color(MORTAR.linear_to_srgb())
	var bed := [lie(-HALF, FROM.x, .01), lie(HALF, FROM.x, .01), lie(HALF, TILL.x, .01), lie(-HALF, TILL.x, .01)]
	quad(tool, bed[0], bed[1], bed[2], bed[3])
	tool.set_color(STONES[2].linear_to_srgb())
	for e in [[bed[0], bed[3]], [bed[2], bed[1]]]:
		quad(tool, e[0], e[1], e[1] + Vector3.DOWN * .3, e[0] + Vector3.DOWN * .3)
	var dice := RandomNumberGenerator.new()
	dice.seed = 17288
	var run := TILL.x - FROM.x
	var count := roundi(run / .9)
	for k in count:
		for x in [-HALF, HALF - BORDER]:
			stone(tool, Rect2(x, FROM.x + run * k / count, BORDER, run / count), [0, 2][dice.randi() % 2])
	count = 7
	var inner := HALF - BORDER
	for k in count:
		stone(tool, Rect2(-inner + 2. * inner * k / count, TILL.x - BORDER, 2. * inner / count, BORDER), [0, 2][dice.randi() % 2])
	var rows := roundi((run - BORDER) / ROW)
	var deep := (run - BORDER) / rows
	for r in rows:
		var x := -inner - (r % 2) * .37
		while x < inner:
			var long: float = [.62, .74, .86][dice.randi() % 3]
			if inner - x - long < .2: long = inner - x
			var left := maxf(x, -inner)
			stone(tool, Rect2(left, FROM.x + deep * r, minf(x + long, inner) - left, deep), [0, 0, 1, 1, 2][dice.randi() % 5])
			x += long
	var slab := MeshInstance3D.new()
	slab.name = "路口"
	slab.mesh = tool.commit()
	slab.mesh.surface_set_material(0, opaque)
	var body := StaticBody3D.new()
	body.collision_layer = 8
	body.collision_mask = 0
	var shape := CollisionShape3D.new()
	shape.shape = ConcavePolygonShape3D.new()
	shape.shape.backface_collision = true
	shape.shape.set_faces(PackedVector3Array([lie(-HALF, FROM.x), lie(HALF, FROM.x), lie(HALF, TILL.x), lie(-HALF, FROM.x), lie(HALF, TILL.x), lie(-HALF, TILL.x)]))
	body.add_child(shape)
	slab.add_child(body)
	return slab

const ARM := Vector3(-3.8, 7.6, .6)   # the signal arm turns on its tower end
const ROPE := Vector2(6.45, 23.35)       # supplied cable, weight hook to pulley
const WEIGHT := 4.75

func furnish() -> void:
	for key in parts:
		if key in ["配重钢索", "屋顶滑轮", "小滑轮", "信号臂", "配重"]: continue
		var mesh: MeshInstance3D = parts[key]
		var body := StaticBody3D.new()
		body.collision_layer = 8
		body.collision_mask = 0
		var shape := CollisionShape3D.new()
		if key.begins_with("铁栅门"):
			# A full panel, so nobody can squeeze through or climb over it.
			var panel := BoxShape3D.new()
			panel.size = Vector3(.08, 2.9, 5.70)
			shape.shape = panel
			shape.position = Vector3(0., 1.45, -2.83)
			fence.append(shape)
		else:
			shape.shape = mesh.mesh.create_trimesh_shape()
			shape.shape.backface_collision = true
		body.add_child(shape)
		mesh.add_child(body)
	for spot in [Vector3(0., 3.1, 1.1), Vector3(-2.2, 2.6, -3.4), Vector3(0., 23.3, -.5)]:
		var lamp := OmniLight3D.new()
		lamp.position = spot
		lamp.light_color = Color("ffd9a0")
		lamp.omni_range = 8.
		lamp.shadow_enabled = false
		lamp.distance_fade_enabled = true
		lamp.distance_fade_begin = 60.
		lamp.distance_fade_length = 15.
		lamp.visible = false
		near.add_child(lamp)
		lamps.append(lamp)
	day = -1.
	phase = 0
	clock = 0.
	level = 0.
	shut = 0.
	pose()

func pose() -> void:
	parts["车板"].position.y = level
	var weight: float = 17.5 - (level + 18.05) / 3.
	parts["配重"].position.y = weight
	var hook := ROPE.x - WEIGHT
	var run := (ROPE.y - weight - hook) / (ROPE.y - ROPE.x)
	parts["配重钢索"].scale.y = run
	parts["配重钢索"].position.y = weight + hook * (1. - run)
	parts["屋顶滑轮"].rotation.z = level / 3. / .62
	parts["小滑轮"].rotation.z = -level / 3. / .16
	for side in ["左", "右"]:
		parts["铁栅门_" + side].scale.z = lerpf(.13, 1., shut)
	var up := clampf(1. - shut, .0, .96)
	parts["卷门"].scale.y = 1. - up
	parts["卷门"].position.y = 2.6 * up
	var tilt := Basis(Vector3.BACK, PI * .25 * (1. - shut))
	var rest := Vector3(0., 0., -4.2)
	parts["信号臂"].transform = Transform3D(tilt, ARM + tilt * (rest - ARM))
	for shape in fence: shape.disabled = shut < .02
	parts["小门_左"].rotation.y = -PI * .5 * smoothstep(0., 1., swing["小门_左"])
	parts["小门_右"].rotation.y = PI * .5 * smoothstep(0., 1., swing["小门_右"])
	parts["修理门"].rotation.y = PI * .5 * smoothstep(0., 1., swing["修理门"])

func _process(dt: float) -> void:
	var world := get_parent()
	var local := Vector3(0., 99., 99.)
	if world.walk.enabled: local = frame().affine_inverse() * world.walk.foot
	var low := local.y > -1. and local.y < 2.4
	# Turntable, threshold and the whole ground floor.
	var inside := low and absf(local.x) < 4.1 and local.z > -8.3 and local.z < 0.
	var standing := inside or (low and Vector2(local.x, local.z - 2.95).length() < 2.7)
	clock += dt
	match phase:
		0:
			if clock > SHIFT and not standing:
				aim = DECKS[randi() % DECKS.size()]
				next(1)
		1:
			if standing: next(5)
			else:
				shut = move_toward(shut, 1., dt / 2.6)
				if shut == 1.: next(2)
		2:
			level = move_toward(level, aim, dt * SPEED)
			if level == aim: next(3)
		3:
			if clock > 6.: next(4)
		4:
			level = move_toward(level, 0., dt * SPEED)
			if level == 0.: next(5)
		5:
			shut = move_toward(shut, 0., dt / 2.6)
			if shut == 0.: next(0)
	# From inside all three doors always give way. From outside the two small
	# ones are only unlocked while the plate rests on the ground.
	for key in swing:
		var at: Vector3 = {"小门_左": Vector3(-2.2, 0., 0.), "小门_右": Vector3(2.95, 0., 0.), "修理门": Vector3(4.03, 0., -7.35)}[key]
		var wanted := low and Vector2(local.x - at.x, local.z - at.z).length() < (2.1 if swing[key] > 0. else 1.5)
		if not inside and (phase != 0 or key == "修理门"): wanted = wanted and swing[key] > 0.
		swing[key] = move_toward(swing[key], 1. if wanted else 0., dt * 1.9)
	pose()
	var sky = world.get("sky")
	if sky and absf(sky.day - day) > .01:
		day = sky.day
		var night := 1. - smoothstep(.15, .5, day)
		bulbs.set_shader_parameter("energy", night * 1.6)
		for lamp in lamps:
			lamp.visible = night > .02
			lamp.light_energy = night * 1.5

func next(stage: int) -> void:
	phase = stage
	clock = 0.
