extends RefCounted
## The replacement wheels share the four source hubs and 285 mm rolling
## radius. Geometry is in vehicle space. Brake yokes steer but never spin.
static func build(kit, level: int) -> void:
	for axle in ["前", "后"]:
		for side in ["右", "左"]:
			var wheel := Wheel.new()
			wheel.kit = kit
			wheel.part = "轮_" + axle + side
			wheel.sign_x = 1. if side == "右" else -1.
			wheel.origin = Vector3(.6725 * wheel.sign_x, .285, -1.08 if axle == "前" else 1.05)
			wheel.level = level
			wheel.n = [48, 24, 16][level]
			if level == 2:
				wheel.distant()
				continue
			wheel.tyre()
			wheel.steel()
			wheel.brake(axle == "前")


class Wheel:
	var kit
	var level: int
	var part: String
	var sign_x: float
	var origin: Vector3
	var n: int

	# Section coordinates: x from the wheel centre, positive outboard,
	# r from the axle. Angle is zero at the top of the tyre on both sides.
	func polar(x: float, r: float, a: float) -> Vector3:
		return origin + Vector3(x * sign_x, r * cos(a), r * sin(a))

	func direction(axial: float, radial: float, a: float) -> Vector3:
		return Vector3(axial * sign_x, radial * cos(a), radial * sin(a)).normalized()

	func face(a: Vector3, b: Vector3, c: Vector3, na: Vector3, nb: Vector3, nc: Vector3, paint: String, mat: int):
		if (b - a).cross(c - a).dot(na + nb + nc) > 0.:
			kit.smooth(part, a, c, b, na, nc, nb, paint, mat)
		else:
			kit.smooth(part, a, b, c, na, nb, nc, paint, mat)

	func flat(a: Vector3, b: Vector3, c: Vector3, out: Vector3, paint: String, mat: int):
		if (b - a).cross(c - a).dot(out) > 0.:
			kit.tri(part, a, c, b, paint, mat)
		else:
			kit.tri(part, a, b, c, paint, mat)

	# Revolve a line or chamfer. Optional endpoint normals blend only
	# across curved shoulders. Folded edges retain their sharp crease.
	func band(x0: float, r0: float, x1: float, r1: float, paint: String, mat: int,
			tilt0 := 999., tilt1 := 999., segments := 0, phase0 := 0., phase1 := 0.):
		var count := segments if segments else n
		var mid := atan2(r0 - r1, x1 - x0)
		var u := mid if tilt0 > 360. else deg_to_rad(tilt0)
		var v := mid if tilt1 > 360. else deg_to_rad(tilt1)
		for i in count:
			var a := TAU * i / count
			var b := TAU * ((i + 1) % count) / count
			var p := polar(x0, r0, a + phase0)
			var q := polar(x1, r1, a + phase1)
			var r := polar(x1, r1, b + phase1)
			var s := polar(x0, r0, b + phase0)
			var na := direction(sin(u), cos(u), a + phase0)
			var nb := direction(sin(v), cos(v), a + phase1)
			var nc := direction(sin(v), cos(v), b + phase1)
			var nd := direction(sin(u), cos(u), b + phase0)
			face(p, q, r, na, nb, nc, paint, mat)
			face(p, r, s, na, nc, nd, paint, mat)

	func disk(x: float, r: float, paint: String, mat: int, segments: int, outward := 1.):
		var axis := direction(outward, 0., 0.)
		for i in segments:
			flat(polar(x, 0., 0.), polar(x, r, TAU * i / segments),
				polar(x, r, TAU * ((i + 1) % segments) / segments), axis, paint, mat)

	# Pressed siping between two rain channels and the shoulders. Both
	# sides close into the surrounding loops without decals or overlaps.
	func shoulder(side: float):
		if level:
			band(-.077 if side < 0. else .048, .272 if side < 0. else .285,
				-.048 if side < 0. else .077, .285 if side < 0. else .272, "33353b", 3,
				-53. if side < 0. else 0., 0. if side < 0. else 53.)
			return
		for i in n:
			var a := TAU * i / n
			var b := TAU * ((i + 1) % n) / n
			var toe := polar(side * .024, .285, a)
			var heel := polar(side * .077, .272, a + .052)
			var edge := polar(side * .024, .285, b)
			var end := polar(side * .077, .272, b + .052)
			var bite := polar(side * .063, .277, a + .036)
			var start := polar(side * .063, .282, a + .051)
			var prev := polar(side * .063, .282, a + .021)
			var stop := polar(side * .063, .282, b + .021)
			var up := direction(0., 1., a)
			var incline := direction(.19 * side, 1., a + .051)
			var out := direction(.8 * side, .6, a + .052)
			var next := direction(.19 * side, 1., b + .021)
			var pitch := direction(0., 1., b)
			var tint := "38393e" if i % 3 == 1 else "36373c"
			face(toe, edge, stop, up, pitch, next, tint, 3)
			face(toe, stop, start, up, next, incline, tint, 3)
			face(heel, start, stop, out, incline, next, "31333a", 3)
			face(heel, stop, end, out, next, direction(.8 * side, .6, b + .052), "31333a", 3)
			flat(toe, prev, bite, up, "191d26", 3)
			flat(toe, bite, start, up, "20242d", 3)
			flat(heel, bite, prev, out, "191d26", 3)
			flat(heel, start, bite, out, "20242d", 3)

	func tyre():
		if level == 0:
			band(-.024, .285, -.018, .279, "1c2029", 3)
			band(-.018, .279, -.012, .285, "232731", 3)
			band(-.012, .285, .012, .285, "36373b", 3)
			band(.012, .285, .018, .279, "1c2029", 3)
			band(.018, .279, .024, .285, "232731", 3)
		else:
			band(-.048, .285, .048, .285, "30323a", 3)
		shoulder(-1.)
		shoulder(1.)
		band(-.070, .158, -.081, .247, "242631", 3, -96., -85.)
		band(-.081, .247, -.077, .272, "2a2c34", 3, -85., -53., n, 0., .052 if level == 0 else 0.)
		band(.077, .272, .084, .251, "30323b", 3, 53., 87., n, .052 if level == 0 else 0.)
		band(.084, .251, .082, .234, "262934", 3, 87., 97.)
		band(.082, .234, .076, .199, "d9cdb5", 3, 94., 109.)
		band(.076, .199, .072, .189, "2d3039", 3, 100., 112.)
		band(.072, .189, .076, .182, "9f947e", 4)
		band(.076, .182, .076, .171, "e1cc9e", 4, 72., 103.)
		band(.076, .171, .052, .158, "54796e", 0, 122., 164.)
		band(.052, .158, -.070, .158, "343a41", 4)

	# The painted steel pressing is pierced. The contour rolls through a
	# softened lip into a dark return, with the disc behind the openings.
	func opening(angle: float):
		var per := n / 8
		var rim: Array[Vector3] = []
		var lip: Array[Vector3] = []
		var throat: Array[Vector3] = []
		var back: Array[Vector3] = []
		for side in [-1., 1.]:
			for i in range(per + 1):
				var t: float = (1. - 2. * i / per) * side
				var round_end := sqrt(1. - .87 * pow(t, 4.))
				rim.append(polar(.061 if side < 0. else .052, .099 if side < 0. else .158, angle + t * PI / 8.))
				lip.append(polar(.057 - side * .003, .131 + side * .021 * round_end, angle + t * .254))
				throat.append(polar(.050, .131 + side * .017 * round_end, angle + t * .225))
				back.append(polar(.043, .131 + side * .016 * round_end, angle + t * .218))
		var centre := polar(.046, .131, angle)
		for i in rim.size():
			var j := (i + 1) % rim.size()
			var toward := centre - (lip[i] + lip[j]) * .5
			var inner := Vector3(0., toward.y, toward.z)
			var ni := direction(1., .155, atan2((rim[i] - origin).z, (rim[i] - origin).y))
			var nj := direction(1., .155, atan2((rim[j] - origin).z, (rim[j] - origin).y))
			face(rim[i], rim[j], lip[j], ni, nj, nj, "608b77", 0)
			face(rim[i], lip[j], lip[i], ni, nj, ni, "608b77", 0)
			if level == 0:
				var slope := inner.normalized() + direction(.7, 0., angle)
				flat(lip[i], lip[j], throat[j], slope, "456759", 0)
				flat(lip[i], throat[j], throat[i], slope, "456759", 0)
				flat(throat[i], throat[j], back[j], inner, "26393b", 1)
				flat(throat[i], back[j], back[i], inner, "26393b", 1)
			else:
				flat(lip[i], lip[j], back[j], inner, "364b46", 1)
				flat(lip[i], back[j], back[i], inner, "364b46", 1)

	func steel():
		for i in 8:
			opening((i + .5) * TAU / 8.)
		# Folded seat around the bolt circle, then the little spun dust cap.
		band(.061, .099, .070, .087, "82a795", 0, 44., 73.)
		band(.070, .087, .064, .037, "648a76", 0, 94., 102.)
		var k := n / 2
		band(.062, .040, .074, .032, "464a48", 4, 28., 56., k)
		band(.074, .032, .080, .022, "c7ad7d", 4, 56., 79., k)
		disk(.080, .022, "c7ad7d", 4, k)
		for i in 4:
			var angle := i * PI * .5 + PI * .25
			if level == 0:
				kit.rod(part, polar(.064, .061, angle), polar(.068, .061, angle), .015, "34433e", 1, 8)
			kit.rod(part, polar(.065, .061, angle), polar(.076, .061, angle), .0105, "a59e89", 4, 6)
		if level == 0:
			kit.rod(part, polar(.059, .163, .04), polar(.080, .160, .04), .0047, "262731", 3, 7)
			kit.rod(part, polar(.078, .16, .04), polar(.083, .159, .04), .0052, "a39579", 4, 6)

	func brake(front: bool):
		# Rotor and hat rotate with the hub. The caliper is on the upright.
		var k := 24 if level == 0 else 16
		band(.004, .136, .016, .136, "454645", 4, 0., 0., k)
		band(.016, .136, .016, .084, "85847c", 4, 90., 90., k)
		band(.016, .084, .068, .076, "454948", 4, 12., 12., k)
		disk(.004, .136, "30343a", 4, k, -1.)
		# Sleeve the half-shaft end in the knuckle behind the rotor.
		band(-.046, .022, .004, .040, "41484a", 4, -20., -20., 12 if level == 0 else 8)
		part = part.replace("轮_", "钳_")
		var centre := 1.31 if front else -1.38
		# The bridge clears the rotor edge and the back of the rolled lip.
		var profile := [
			Vector2(-.010, .102), Vector2(-.014, .138), Vector2(-.006, .148),
			Vector2(.025, .148), Vector2(.035, .137), Vector2(.035, .110),
			Vector2(.030, .102), Vector2(.020, .102), Vector2(.020, .141),
			Vector2(.000, .141), Vector2(.000, .102)
		]
		var steps := 4 if level == 0 else 3
		for i in steps:
			var a := centre + .68 * (float(i) / steps - .5)
			var b := centre + .68 * (float(i + 1) / steps - .5)
			for j in profile.size():
				var start: Vector2 = profile[j]
				var end: Vector2 = profile[(j + 1) % profile.size()]
				var normal := direction(start.y - end.y, end.x - start.x, (a + b) * .5)
				var p := polar(start.x, start.y, a)
				var q := polar(end.x, end.y, a)
				var r := polar(end.x, end.y, b)
				var s := polar(start.x, start.y, b)
				var shade := "ad704d" if j in [3,4,5] else "6d5044"
				flat(p, q, r, normal, shade, 1)
				flat(p, r, s, normal, shade, 1)
		for side in [-1., 1.]:
			var angle: float = centre + side * .34
			var normal := Vector3(0., -sin(angle), cos(angle)) * float(side)
			for tri in [[10,0,1],[10,1,9],[9,1,2],[9,2,3],[9,3,8],[8,3,4],[8,4,5],[8,5,6],[8,6,7]]:
				var a: Vector2 = profile[tri[0]]
				var b: Vector2 = profile[tri[1]]
				var c: Vector2 = profile[tri[2]]
				flat(polar(a.x, a.y, angle), polar(b.x, b.y, angle), polar(c.x, c.y, angle), normal, "835844", 1)

	func distant():
		band(-.075, .165, -.054, .285, "2f3239", 3, -90., -12.)
		band(-.054, .285, .054, .285, "32343b", 3, -12., 12.)
		band(.054, .285, .082, .234, "2b3038", 3, 12., 90.)
		band(.082, .234, .073, .187, "ccc3af", 3)
		band(.073, .187, .056, .161, "bea983", 4)
		disk(.056, .161, "547569", 0, n)
		disk(-.075, .165, "252931", 1, n, -1.)
