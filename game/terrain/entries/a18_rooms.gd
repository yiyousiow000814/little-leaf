extends Node3D
## A18 — the three exact authored rooms are owned by this streamed wheat root.
## Never change the authored scene geometry, collision layers or exterior pivots.
const Author = preload("res://rooms/place_rooms.gd")
const SLOPE_GROUPS = [["11051_前门"], ["11051_后门"], ["11051_库房_左", "11051_库房_右"], ["11084_前门"], ["11084_后门"]]
var rooms
var slope
var sample
var portals := []
var inner := []
var pending_closes := 0
var last_phase := ""
var last_exposure := -INF
var last_aces := false
var mounted := false

func _init():
	name = "A18Rooms"

func mount(slope_shell: Node3D, sample_shell: Node3D) -> bool:
	if mounted:
		return true
	# Preflight all three files before the author removes the old rough rooms.
	# Hold these exact resources only through the synchronous author put(). Its
	# original load() calls then reuse them instead of decoding them again.
	var checked_scenes: Array[PackedScene] = []
	for id in Author.AT:
		var scene := load("res://rooms/maiqiu_%s/inside_%s.tscn" % [id,id]) as PackedScene
		if scene == null:
			checked_scenes.clear()
			push_error("A18 missing authored room " + id)
			return false
		checked_scenes.append(scene)
	slope = slope_shell
	sample = sample_shell
	rooms = Author.new()
	rooms.put(slope,sample)
	checked_scenes.clear()
	# Capture the closed, existing outer leaf collider frames once. Use the same
	# approach zone as wheat/entry_leaves.gd, not hand-entered new door positions.
	for group in SLOPE_GROUPS:
		var center := Vector3.ZERO
		var width := 0.
		var height := 0.
		var basis := Basis.IDENTITY
		for key in group:
			var leaf: Node3D = slope._leaf[key]
			var shape: CollisionShape3D = leaf.find_children("*", "CollisionShape3D", true, false)[0]
			var box: BoxShape3D = shape.shape
			var p := shape.global_position
			p.y -= box.size.y*.5
			center += p
			width += box.size.x
			height = maxf(height,box.size.y)
			basis = shape.global_basis
		center /= float(group.size())
		portals.append([group,Transform3D(basis,center),width,height])
	# Reuse the existing town/interiors.gd auto-door zone, centred on the exact
	# author's hole rather than the old generic 0.47-m hinge offset.
	for id in rooms.inside:
		var owner = rooms.inside[id]
		for door in owner.plan.doors:
			var d = owner.plan.doors[door]
			var h: Array = d.hole
			var y: float = owner.plan.rooms[d.rooms[0]][4]
			var frame := Transform3D(Basis(Vector3.UP, PI*.5 if h[3] else 0.),Vector3(h[0],y,-h[1]))
			inner.append([id,door,owner.global_transform*frame])
	mounted = rooms.inside.size() == 3
	return mounted

func owns(id: String) -> bool:
	return mounted and rooms.inside.has(id)

func set_outer(key: String, on: bool, seconds := .7):
	if not mounted:return
	var o: Array = Author.OUTER[key]
	var shell = sample if o[0] == "11082" else slope
	var leaf: String = o[1] if o[0] == "11082" else key
	if shell.is_open(leaf) == on:return
	rooms.set_open(key,on,seconds)
	if not on:_hold_close(seconds)

func set_door(id: String, door: String, on: bool, seconds := .7):
	if not owns(id) or not rooms.inside[id].plan.doors.has(door):return
	if rooms.inside[id].open[door] == on:return
	rooms.set_door(id,door,on,seconds)
	if not on:_hold_close(seconds)

# The original author uses SceneTreeTimer callbacks after closing; retain the
# wheat root until these callbacks finish if the player teleports out mid-close.
func _hold_close(seconds: float):
	pending_closes += 1
	get_tree().create_timer(maxf(seconds,.01)).timeout.connect(func(): pending_closes -= 1)

func can_unload() -> bool:
	return pending_closes == 0

func follow(eye: Vector3, sky):
	if not mounted:return
	for row in portals:
		var p: Vector3 = row[1].affine_inverse()*eye
		var entering: bool = absf(p.z+.19)<2.47 and absf(p.x)<row[2]*.5+.41 and p.y>-.17 and p.y<row[3]+.1
		for key in row[0]:set_outer(key,entering)
	for row in inner:
		var p: Vector3 = row[2].affine_inverse()*eye
		set_door(row[0],row[1],absf(p.z)<1.76 and absf(p.x)<1.17 and p.y>0. and p.y<2.3)
	if sky:
		# Existing wheat_night() transitions start at 05:00 / 17:00 and
		# finish at 07:00 / 20:00. Only the author's four indoor phases change.
		var phase := "晚上"
		if sky.hour>=5. and sky.hour<7.:phase="早上"
		elif sky.hour>=7. and sky.hour<17.:phase="白天"
		elif sky.hour>=17. and sky.hour<20.:phase="傍晚"
		if phase!=last_phase:
			last_phase=phase
			rooms.set_time(phase)
		var exposure: float = sky.env.tonemap_exposure
		var aces: bool = sky.env.tonemap_mode==Environment.TONE_MAPPER_ACES
		if exposure!=last_exposure or aces!=last_aces:
			last_exposure=exposure
			last_aces=aces
			rooms.set_tonemap(exposure,aces)
