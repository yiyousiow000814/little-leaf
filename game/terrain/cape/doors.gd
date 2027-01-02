extends Node3D
## Door leaves are baked relative to their hardware. Only nearby pivots move.
var gates := {}
var daylight := false
var schedule
var near := []
var probe := Vector3.INF
var eye := Vector3.INF

func _ready():
	set_process(false)

func attach(key, house, rows, parts):
	var entries := []
	for i in rows.size():
		var row = rows[i]
		var pivot := Node3D.new()
		pivot.position = Vector3(row[0],row[1],row[2])
		pivot.rotation.y = -row[3]
		pivot.name = "Entrance_%d_%s" % [i,row[6]]
		house.add_child(pivot)
		for j in row[7].size():
			var leaf = parts[i][j]
			leaf.position = Vector3(row[7][j][0],0.,-row[7][j][1])
			pivot.add_child(leaf)
		var gate = [pivot, row, 0., 0., row[6] == "lift" and key in ["20057","20058","13330"]]
		pose(gate,0.)
		entries.append(gate)
	gates[key] = entries
	probe = Vector3.INF
	set_process(true)

func detach(key):
	gates.erase(key)
	probe = Vector3.INF
	if gates.is_empty():
		set_process(false)
		near.clear()

func focus(point: Vector3):
	eye = point
	if not gates.is_empty():
		set_process(true)

func _process(dt):
	var camera := get_viewport().get_camera_3d()
	if camera:
		eye = camera.global_position
	if schedule:
		var serving: bool = schedule.hour >= 7. and schedule.hour < 18.5
		if daylight != serving:
			daylight = serving
			probe = Vector3.INF
	if eye.is_finite():
		advance(eye,dt)

func advance(point: Vector3, dt: float):
	if probe.distance_squared_to(point) > 2.25:
		probe = point
		near.clear()
		for entries in gates.values():
			for gate in entries:
				if gate[4] or gate[0].position.distance_squared_to(point) < 100.:
					near.append(gate)
				elif gate[2] > 0.:
					gate[2] = 0.
					gate[3] = 0.
					pose(gate,0.)
	for gate in near:
		var row = gate[1]
		var p: Vector3 = gate[0].to_local(point)
		var lift = row[6] == "lift"
		var reach = 4.6 if lift else 2.9
		var lateral = .78 if row[6] == "porch" else .56
		var approaching = p.y > -.15 and p.y < row[5]+.32 and absf(p.x) < row[4]*.5+lateral and absf(p.z) < reach
		gate[3] = .65 if (approaching or (daylight and gate[4])) else maxf(0.,gate[3]-dt)
		var target = 1. if gate[3] > 0. else 0.
		var seconds = 1.5 if lift else (.58 if target else .84)
		var next = move_toward(gate[2],target,dt/seconds)
		if next != gate[2]:
			gate[2] = next
			pose(gate,next*next*(3.-2.*next))

# For the repair shed each slat follows a vertical rail, a 40 cm radius
# quarter-circle and a straight overhead rail. Other doors rotate at their jambs.
static func pose(gate, amount: float):
	var pivot = gate[0]
	var row = gate[1]
	for j in row[7].size():
		var leaf = pivot.get_child(j)
		if row[6] != "lift":
			leaf.rotation.y = row[7][j][2]*PI*.5*amount
			continue
		var h: float = row[5]
		var offset = (j+.5)*h/row[7].size()+(h+.31)*amount-(h-.33)
		var angle = clampf(offset/.4,0.,PI*.5)
		leaf.rotation.x = -angle
		leaf.position.y = h-.33+minf(offset,0.)+.4*sin(angle)
		leaf.position.z = -.18-.4*(1.-cos(angle))-maxf(0.,offset-.2*PI)
