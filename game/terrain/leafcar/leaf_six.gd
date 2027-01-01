extends Node3D
## B35. Keep the supplier's pivots, palette and swept hinges at all distances.
const KIT = preload("res://terrain/leafcar/v2/装车.gd")
const DIR = "res://terrain/leafcar/v2"
const LEVELS = ["近", "中", "远"]
static var palettes: Dictionary = {}
var palette := "薄荷绿"
var registration := 0
var collision_layer := 16
var sky
var lamps_auto := true
var tier := -1
var kit: Dictionary
var parts: Dictionary
var steer := 0.0
var travelled := 0.0
var openings := Vector4.ZERO
var goal := Vector4.ZERO
var lamps := Vector4.ZERO
var last_day := -1.0

func choose_palette(paint: Color):
	if paint.a == 0.0: return
	if palettes.is_empty():
		palettes = JSON.parse_string(FileAccess.get_file_as_string(DIR + "/车.json"))["颜色"]
	var best := INF
	for key in palettes:
		var c := Color(palettes[key]["车身"])
		var distance := Vector3(c.r-paint.r,c.g-paint.g,c.b-paint.b).length_squared()
		if distance < best:
			best = distance
			palette = key

var braking := false

func _ready():
	add_to_group("leaf_drivable")
	set_lod(target_level())

func target_level() -> int:
	if openings != Vector4.ZERO or goal != Vector4.ZERO: return 0
	var cam := get_viewport().get_camera_3d()
	if not cam: return 0
	var distance := cam.global_position.distance_squared_to(global_position)
	if distance < 64.0: return 0
	return 1 if distance < 1600.0 else 2

func set_lod(level: int):
	if level == tier: return
	if tier >= 0:
		remove_child(kit["架"])
		kit["架"].queue_free()
	tier = level
	kit = KIT.build(self, DIR, LEVELS[level], palette)
	parts = kit["件"]
	KIT.碰撞(kit)
	for body in find_children("*", "AnimatableBody3D", true, false):
		body.collision_layer = collision_layer
		body.collision_mask = 0
	last_day = -1.0
	pose()
	drive(0.0, steer)
	KIT.灯(kit, lamps.x, lamps.y, lamps.z, lamps.w)

func drive(metres: float, angle: float):
	steer = clampf(angle, -deg_to_rad(32), deg_to_rad(32))
	travelled = fposmod(travelled + metres, TAU * kit["数"]["轮"]["半径"])
	KIT.转向(kit, rad_to_deg(steer))
	# Euler pitch folds back after a quarter revolution and flips the yaw.
	var spin := Basis(Vector3.RIGHT,-travelled/kit["数"]["轮"]["半径"])
	for key in parts:
		if key.begins_with("轮"):
			parts[key].basis = Basis(Vector3.UP,steer if key.begins_with("轮_前") else 0.)*spin

func pose():
	for i in 2:
		var side := "左" if i == 0 else "右"
		KIT.开门(kit, side, openings[i]*60.0)
		KIT.降玻璃(kit, side, openings[i+2])

func _process(dt):
	set_lod(target_level())
	if openings != goal:
		for i in 4: openings[i] = move_toward(openings[i], goal[i], dt*1.6)
		pose()
	if sky and absf(last_day - sky.day) > .001:
		last_day = sky.day
		for mat in kit["材质"]:
			mat.set_shader_parameter("day_sky", Vector3(.102, .14, .265).lerp(Vector3.ONE * .78, last_day))
			mat.set_shader_parameter("day_ground", Vector3(.108, .097, .155).lerp(Vector3.ONE * .78, last_day))
			mat.set_shader_parameter("evening", 1.0 - last_day)
	if lamps_auto and sky:
		var power := 1.0-smoothstep(.11, .39, sky.day)
		var next := Vector4(power, 1. if braking else power*.68, 0.0, maxf(openings.x, openings.y))
		if next != lamps:
			lamps = next
			KIT.灯(kit, lamps.x, lamps.y, lamps.z, lamps.w)
