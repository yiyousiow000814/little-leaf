extends SceneTree
## Walk B62, the car tower 17288 in 长桥镇, in the actual world.
var world
var tower
var failures := 0
func _initialize():
	run.call_deferred()

func place(x: float, z: float) -> Vector3:
	return tower.frame() * Vector3(x, 0., z)

# Returns the local point where the walker ended.
func go(title: String, line: Array, reach: bool, until := Vector2.ZERO):
	var a := place(line[0].x, line[0].y)
	world.walk.foot = Vector3(a.x, maxf(a.y, world.height_at(a.x, a.z, true)) + .02, a.z)
	var high := 0.
	for i in range(1, line.size()):
		var goal := place(line[i].x, line[i].y)
		for k in 900:
			var left: Vector3 = (goal - world.walk.foot).slide(Vector3.UP)
			if left.length() < .05: break
			tower._process(.03)
			if k % 4 == 0: await physics_frame
			var old: Vector3 = world.walk.foot
			if not world.walk.advance(left.limit_length(.06)): continue
			high = maxf(high, absf(world.walk.foot.y - old.y))
	var end: Vector3 = tower.frame().affine_inverse() * world.walk.foot
	var got := Vector2(end.x, end.z).distance_to(line[-1]) < .3
	var ok := got == reach and high < .31 and absf(end.y) < .6
	if not ok: failures += 1
	print("PASS " if ok else "FAIL ", title, " end ", end, " reached ", got, " highest step ", snappedf(high, .01))

func hold(up: bool):
	tower.phase = 3 if up else 0
	tower.clock = -1e6
	tower.level = 9.9 if up else 0.
	tower.shut = 1. if up else 0.
	tower.pose()
	for i in 3: await physics_frame

func run():
	world = preload("res://terrain/world.tscn").instantiate()
	world.manual = true
	root.add_child(world)
	world.set_process(false)
	world.cam.look_at_from_position(Vector3(21418., 20., 7667.), Vector3(21436., 15., 7667.))
	world.update_lod(true)
	for j in 65:
		if j % 5 == 0: world.update_lod(true)
		await process_frame
	await physics_frame
	tower = world.get_node("parking")
	for q in 12: await process_frame
	world.walk.enabled = true
	tower.set_process(false)
	for z in [14., 12., 10., 8., 6., 4., 2., .5, -3., -8.]:
		var row := []
		for x in [-3., 0., 3.]:
			var p := place(x, z)
			row.append(snappedf(world.height_at(p.x, p.z, true) - p.y, .01))
		print("ground at ", z, " ", row)
	await hold(false)
	await go("drive in", [Vector2(0, 13), Vector2(0, 3), Vector2(0, -3.3)], true)
	await go("drive out", [Vector2(0, -3.3), Vector2(0, 3), Vector2(0, 13)], true)
	await go("left door in", [Vector2(-2.2, 3.5), Vector2(-2.2, -2.5)], true)
	await go("right door in", [Vector2(2.95, 3.5), Vector2(2.95, -2.5)], true)
	await hold(true)
	await go("plate away, front shut", [Vector2(0, 3), Vector2(0, -3.3)], false)
	await go("plate away, left shut", [Vector2(-2.2, 3.5), Vector2(-2.2, -2.5)], false)
	await go("plate away, left bay to pit", [Vector2(-2.2, -3.), Vector2(0, -3.3)], false)
	await go("plate away, right bay to pit", [Vector2(2.2, -3.), Vector2(0, -3.3)], false)
	await go("plate away, left way out", [Vector2(-2.2, -2.5), Vector2(-2.2, 3.5)], true)
	await go("plate away, right way out", [Vector2(2.95, -2.5), Vector2(2.95, 3.5)], true)
	print("TOWER failures ", failures)
	quit(1 if failures else 0)
