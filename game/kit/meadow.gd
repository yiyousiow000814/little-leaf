extends RefCounted
## Local coordinates in metres. Keep one instance with the scene to reuse the
## same meshes and material across planters, groves and adjacent fields.

const FOLIAGE = preload("res://kit/foliage.gdshader")
const UP = Vector3.UP
const GOLDEN = 2.399963
const WHEAT_SEAM_METRES = 31.
var _material := ShaderMaterial.new()
var _models := {}
var _rng := RandomNumberGenerator.new()
var _buf: SurfaceTool


func _init():
	_material.shader = FOLIAGE


func _dir(angle: float) -> Vector3:
	return Vector3(cos(angle), 0., sin(angle))


func _rand(lo: float, hi: float) -> float:
	return _rng.randf_range(lo, hi)


func _vertex(pt: Vector3, normal: Vector3, tint: Color, bend: float, light := 1.):
	_buf.set_color(tint)
	_buf.set_normal(normal)
	_buf.set_uv(Vector2(bend, light))
	_buf.add_vertex(pt)


func _tube(a: Vector3, b: Vector3, base: float, tip: float, tint: Color, sides: int):
	var axis := a.direction_to(b)
	var radial := axis.cross(Vector3.FORWARD if absf(axis.z) < .9 else Vector3.RIGHT).normalized()
	for i in sides:
		var n := radial.rotated(axis, TAU * i / sides)
		var m := radial.rotated(axis, TAU * (i+1) / sides)
		var c := tint * _rand(.89, 1.075)
		for v in [a+n*base, b+n*tip, a+m*base, a+m*base, b+n*tip, b+m*tip]:
			_vertex(v, (n+m).normalized(), c, 0., 0.)


func _leaf(a: Vector3, b: Vector3, width: float, col: Color, bend: float, normal: Vector3):
	# A raised midrib separates the folded halves. Give the lighter half a
	# slightly different normal so the fold still reads in changing daylight.
	var side := a.direction_to(b).cross(UP).normalized()
	var mid := a.lerp(b, .48) + UP*width*.62
	for s in [-1., 1.]:
		var edge: Vector3 = mid + (side*s - UP*.4)*width
		var n: Vector3 = (normal + side*s*.31).normalized()
		var c: Color = col * (1.04 if s > 0. else .94)
		var tip_edge: Vector3 = edge+(b-a)*.31 - side*s*.22*width - UP*.14*width
		for v in [a, mid, edge, edge, mid, tip_edge, tip_edge, mid, b]:
			_vertex(v, n, c.darkened(.16) if v == a else c, bend)


func _bough(center: Vector3, radius: float, hue: Color, density := 24):
	# Irregular, overlapping fans of shoots. The dense core casts shadows
	# while the open outer shoots break up the silhouette.
	var points := []
	var phase := _rand(0., TAU)
	for band in 3:
		var y := (band-1)*.49
		var row := []
		for j in 9:
			var d := _dir(phase + j*TAU/9. + .24*band)
			var offset := d * _rand(.77, 1.04) * (1. if band == 1 else .68)
			row.append(offset + UP*(y+_rand(-.13, .12)))
		points.append(row)
	for j in 9:
		var lo: Array = points[0]
		var mid: Array = points[1]
		var hi: Array = points[2]
		for p in [UP*-.63, lo[j-1], lo[j], lo[j-1], mid[j-1], lo[j], lo[j], mid[j-1], mid[j],
				mid[j-1], hi[j-1], mid[j], mid[j], hi[j-1], hi[j], hi[j-1], UP*.69, hi[j]]:
			var normal: Vector3 = (p + UP*.63).normalized() if p.y > -.62 else UP
			_vertex(center+p*radius*Vector3(.90,.82,.90), normal, hue*(.92+.24*p.y), .048*radius, .5)
	for j in density:
		var d := _dir(j*GOLDEN + phase)
		var side := d.cross(UP)
		var y := (j+.5)*2./density-1.+_rand(-.026, .026)
		var reach := sqrt(1.-y*y)
		var n := (d*reach+UP*(y+.54)).normalized()
		var base := center + (d*.64*reach+UP*y*.58)*radius
		var c := hue.lerp(Color("cadc62"), clampf(.24+y*.3+_rand(-.15, .18), 0., .55))
		for k in [-1., 1.]:
			var tip: Vector3 = d*reach*_rand(.39, .61) + side*k*.23 + UP*(y*.23+_rand(-.19, .17))
			_leaf(base, base + tip*radius, radius*_rand(.115, .194), c, .074*radius, n)


func _tree_model(variant: int):
	var bark := Color("845334").lerp(Color("604437"), _rand(.0, .7))
	var low: Color = [Color("346543"), Color("446844"), Color("3d713d")][variant%3]
	var high: Color = [Color("8fbb4b"), Color("acbe4b"), Color("85af46")][variant%3]
	var sway := _dir(_rand(0., TAU))
	var foot := -UP*.09
	var elbow := UP*1.18 + sway*.15
	# Vary the height of the fork, leading stem and lateral spread independently.
	var fork := UP*_rand(1.71, 2.34) + sway*_rand(-.21,.38)
	var spread: float = [1.05,.67,.89,.75,1.12,.82][variant]
	var top := UP*_rand(5.06,5.29) - sway*_rand(.31,.94)
	_tube(foot, UP*.4+sway*.051, .364, .24, bark, 10)
	_tube(UP*.32+sway*.04, elbow+UP*.07, .258, .199, bark, 10)
	_tube(elbow-UP*.05, fork+UP*.07, .20, .17, bark, 9)
	_tube(fork-UP*.05, top, .169, .042, bark, 9)
	for i in 7:
		var end := _dir(i*GOLDEN)*_rand(.49, .81)-UP*.036
		_tube(UP*.26, end, .152, .026, bark, 6)
	for j in 10:
		var t := j/10.
		var d := _dir(j*GOLDEN+_rand(-.39, .39))
		var side := d.cross(UP)
		var a := fork.lerp(top, t*.8)
		var reach := spread*_rand(.69,1.19)*(1.-.39*t)
		var b := a+d*reach+UP*_rand(.31,.75)
		var c := b+d*reach*_rand(.78,1.12)+UP*_rand(.28,.91)+side*_rand(-.31,.31)
		_tube(a, b, .118-.052*t, .086-.044*t, bark, 7)
		_tube(b-(b-a)*.04, c, .087-.044*t, .028, bark, 6)
		var twig := b+side*reach*(.83 if j%2 else -.96)+d*.21+UP*_rand(.04,.73)
		_tube(b, twig, .053, .024, bark, 6)
		_bough(twig, _rand(.51,.89), low.lerp(high, .12+t*.58), 17)
		_bough(c, _rand(.73,1.01), low.lerp(high, .26+t*.65))
		if j%3 == variant%3:
			var branch := c+d*.42+side*.28-UP*_rand(.21,.61)
			_tube(c, branch, .025, .011, bark, 5)
			_bough(branch, _rand(.37,.57), low.lerp(high,.29+t*.46), 15)
	_bough(top+UP*.18, 1.04, high)


func _shrub_model(variant: int):
	var deep := Color("275c45")
	var light: Color = [Color("8faf45"), Color("72a566"), Color("a9b946"), Color("7eae49")][variant]
	for j in 7:
		var d := _dir(j*GOLDEN+_rand(-.25,.25))
		var end := d*_rand(.195,.283)+UP*_rand(.218,.429) if j else UP*.484
		_tube(d*.053-UP*.027, end, .023, .008, Color("765933"), 5)
		_bough(end, _rand(.219,.273), deep.lerp(light, end.y*1.61), 14)
		# Upright young shoots rise in pairs above the rounder, older leaves.
		var shoot := end+d*.072+UP*_rand(.15,.218)
		_tube(end, shoot, .008, .003, Color("788243"), 4)
		for i in 5:
			var axis := d.rotated(UP, i*GOLDEN)
			var a := end.lerp(shoot, .15+i*.19)
			_leaf(a, a+axis*.098+UP*(.048+i*.005), .034, light, .015, (UP+axis).normalized())


func _blade(root: Vector3, direction: Vector3, length: float, width: float, tilt: float,
		base: Color, tip: Color, wind: float):
	var side := direction.cross(UP)*width
	var mid := root + (direction*tilt*.34 + UP*.69)*length
	var end := root + (direction*tilt+UP*(1.-.48*tilt*tilt))*length
	var n := (UP+direction*.45).normalized()
	for v in [root-side, root+side, mid+side*.61, mid+side*.61, mid-side*.61, root-side,
			mid-side*.61, mid+side*.61, end]:
		var amount := 0. if v == root-side or v == root+side else (1. if v == end else .52)
		_vertex(v, n, base.lerp(tip, amount), wind*amount)


func _tuft():
	for i in 16:
		var d := _dir(i*GOLDEN)
		var a := d*_rand(.02, .12)-UP*.013
		var c := Color("85b353").lerp(Color("cfce5b"), _rand(.0,.63))
		_blade(a, d, _rand(.16,.37), _rand(.012,.028), _rand(.27,.99), Color("41703d"), c, .039)


func _flowers_model(variant: int):
	var petals: Color = [Color("fff4d8"), Color("ffad3d"), Color("fb726a"), Color("c49de5")][variant]
	for j in 17:
		var d := _dir(j*GOLDEN)
		var end := d*_rand(.129,.22)+UP*_rand(.07,.185)
		var green := Color("46804d").lerp(Color("91b94b"), _rand(0.,.88))
		_leaf(Vector3.ZERO, end, _rand(.026,.047), green, .0, (d+UP).normalized())
	for i in 7:
		var d := _dir(i*GOLDEN)
		var a := d*i*.012
		var b := a+d*_rand(.023,.071)+UP*_rand(.194,.293)
		var axis := (UP+d*_rand(.21,1.07)).normalized()
		var side := d.cross(UP)
		var r := _rand(.036,.059)
		# Slender crossed stem ribbons meet the flower at its moving centre.
		for offset in [side*.004, d*.004]:
			for v in [a-offset, b-offset, b+offset, b+offset, a+offset, a-offset]:
				_vertex(v, UP, Color("508346"), .019 if v.y>.12 else .0)
		for j in 6:
			var p := side.rotated(axis, j*TAU/6.)*r
			var rim := b+p+axis*(r*.32)
			var w := p.cross(axis)*.43
			for v in [b, rim-w, rim+p*.21, b, rim+p*.21, rim+w]:
				_vertex(v, axis, petals.darkened(.32) if v == b else petals, .019)
			_vertex(b+axis*.014, axis, Color("ffd753"), .019)
			_vertex(b+p*.45+axis*.009, axis, Color("df852e"), .019)
			_vertex(b+p.rotated(axis, TAU/6.)*.45+axis*.009, axis, Color("df852e"), .019)


func _wheat_model(distant: bool):
	for j in 9:
		var d := _dir(j*GOLDEN)
		var root := d*sqrt(j)*.074-UP*.012
		var h := _rand(.69,.97)
		var lean := _rand(.05,.26)
		var knee := root+UP*(h*.56)+d*(lean*.19)
		var shoulder := root+UP*h+d*lean
		# Heavy ears bend farther than the stem. Keep the chaff and awns
		# aligned with that local axis instead of extruding them vertically.
		var angle := _rand(.29,1.16)
		var axis := UP*cos(angle)+d*sin(angle)
		var across := d*cos(angle)-UP*sin(angle)
		var tip := shoulder+axis*_rand(.16,.223)
		var w := d.cross(UP)
		var straw := Color("bd9149").lerp(Color("f9ce78"), _rand(.0,.59))
		var width := w*(.023 if distant else .0075)
		var n := (UP+d*.52).normalized()
		for segment in (1 if distant else 2):
			var foot := root if segment == 0 else knee
			var head := shoulder if distant or segment else knee
			for v in [foot-width, foot+width, head+width, head+width, head-width, foot-width]:
				var f: float = (v.y-root.y)/h
				_vertex(v, n, Color("76602d").lerp(straw,f), .118*f*f)
		if distant:
			for v in [shoulder-w*.048, shoulder+w*.048, tip+w*.033,
					tip+w*.033, tip-w*.033, shoulder-w*.048]:
				_vertex(v, n, Color("f8cf6c"), .118 if v.y<shoulder.y+.01 else .150)
			continue
		# Each narrow grain overlaps the one above. Taper to long, pale awns.
		var ridge := (across+w)*.011
		for v in [shoulder-ridge, shoulder+ridge, tip+ridge, tip+ridge, tip-ridge, shoulder-ridge]:
			_vertex(v, n, straw, .118 if v.y<shoulder.y+.01 else .150)
		for i in 6:
			var s := 1. if i%2 else -1.
			var t := i/7.
			var point := shoulder.lerp(tip,t)
			var edge := point+w*s*(.031-.014*t)+axis*.041+across*.009
			var c := straw.lerp(Color("ffed9b"), .25+.49*t)
			for v in [point, edge-across*.014, edge+across*.014, edge-across*.014, edge+across*.014, point+axis*.068+across*.023]:
				_vertex(v, n, c if v.y>point.y+.01 else straw.darkened(.12), .118+.032*t)
			if i >= 2:
				for v in [edge-across*.004, edge+across*.004, edge+axis*.091+w*s*.014+across*.013]:
					_vertex(v, n, Color("ffe495"), .118+.032*t)
		for k in 2:
			var f := .35+k*.26
			var a := root.lerp(knee, f/.56) if k == 0 else knee.lerp(shoulder, (f-.56)/.44)
			var dir := d.rotated(UP, PI*k+.79)
			var mid := a+dir*.10+UP*.186
			for v in [a, mid-w*.019, mid+w*.019, mid-w*.019, mid+w*.019, a+dir*.268+UP*.156]:
				_vertex(v, n, Color("c4aa51") if v!=a else Color("90813c"), .118*f*f)


func _model(kind: String, variant := 0) -> ArrayMesh:
	var key := kind + str(variant)
	if _models.has(key):
		return _models[key]
	_rng.seed = key.trim_prefix("Distant").hash()
	_buf = SurfaceTool.new()
	_buf.begin(Mesh.PRIMITIVE_TRIANGLES)
	_buf.set_material(_material)
	match kind:
		"Tree": _tree_model(variant)
		"Shrub": _shrub_model(variant)
		"Blossom": _flowers_model(variant)
		"Grass": _tuft()
		"Wheat", "DistantWheat": _wheat_model(kind == "DistantWheat")
	_buf.index()
	var model := _buf.commit()
	_buf = null
	_models[key] = model
	return model


func _single(parent: Node3D, at: Vector3, seed_value: int, size: float, kind: String, variants: int):
	var patch := MeshInstance3D.new()
	patch.name = kind
	patch.mesh = _model(kind, posmod(seed_value, variants))
	patch.transform = Transform3D(Basis(UP, seed_value*GOLDEN).scaled(Vector3.ONE*size), at)
	patch.extra_cull_margin = .17
	patch.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED
	parent.add_child(patch)


func tree(parent: Node3D, at: Vector3, seed_value: int, size: float = 1.):
	_single(parent, at, seed_value, .935*size, "Tree", 6)


func shrub(parent: Node3D, at: Vector3, seed_value: int, size: float = 1.):
	_single(parent, at, seed_value, size, "Shrub", 4)


func flowers(parent: Node3D, at: Vector3, seed_value: int):
	_single(parent, at, seed_value, 1., "Blossom", 4)


func _patch(parent: Node3D, at: Vector3, kind: String, instances: Array, variant := 0, bounds := AABB()):
	if instances.is_empty():
		return
	var batch := MultiMesh.new()
	var quality := preload("res://quality/access.gd").current()
	batch.mesh = _model(kind, variant)
	batch.transform_format = MultiMesh.TRANSFORM_3D
	batch.use_colors = true
	batch.instance_count = instances.size()
	for i in instances.size():
		var row: Array = instances[i]
		batch.set_instance_transform(i, row[0])
		batch.set_instance_color(i, row[1])
	var patch := MultiMeshInstance3D.new()
	patch.name = kind
	patch.multimesh = batch
	patch.position = at
	patch.extra_cull_margin = .18
	patch.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if kind == "Wheat":
		patch.custom_aabb = bounds
		quality.distance(patch, "scenery", 0., WHEAT_SEAM_METRES)
	elif kind == "DistantWheat":
		patch.custom_aabb = bounds
		quality.distance(patch, "scenery", WHEAT_SEAM_METRES, 0.)
	else:
		quality.distance(patch, "plants", 0., 76.)
		quality.scatter(patch)
		patch.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED
	parent.add_child(patch)


func meadow(parent: Node3D, at: Vector3, area: Vector2, seed_value: int):
	if area.x <= 0. or area.y <= 0.:
		return
	var rand := RandomNumberGenerator.new()
	rand.seed = seed_value
	var blades := []
	var blooms := [[], [], [], []]
	# Colonies follow elongated drifts. Flowers share a colour within each
	# colony, tapering to fewer, shorter tufts and then bare grass at its edge.
	var extent := area*.5
	var count := ceili(area.x*area.y*.28)
	for i in count:
		var center := Vector2(rand.randf()-.5, rand.randf()-.5)*area
		var direction := rand.randf()*TAU
		var radius := Vector2(rand.randf_range(.53,1.82),rand.randf_range(.26,.89))
		var color := rand.randi_range(0,3)
		var flowering := rand.randf() < .52
		var hue := Color("b6cf9e").lerp(Color.WHITE, rand.randf())
		var height := rand.randf_range(.63,1.25)
		var population := rand.randi_range(10,24)
		for j in population:
			var distance := pow(rand.randf(),.7) if j else 0.
			var offset := Vector2.from_angle(rand.randf()*TAU)*distance*radius
			var p := center+offset.rotated(direction)
			if absf(p.x)>extent.x or absf(p.y)>extent.y:
				continue
			var pos := Vector3(p.x, 0., p.y)
			var scale := height*(1.17-.66*distance)*rand.randf_range(.51,1.29)
			var basis := Basis(UP, rand.randf()*TAU)
			blades.append([Transform3D(basis.scaled(Vector3(scale,scale*rand.randf_range(.73,1.4),scale)),pos), hue])
			if flowering and rand.randf()<.32*(1.-distance*.65):
				var flower_size := rand.randf_range(.54,1.18)*(1.12-distance*.46)
				blooms[color].append([Transform3D(basis.scaled(Vector3.ONE*flower_size),pos), Color.WHITE])
	_patch(parent, at, "Grass", blades)
	for i in 4:
		_patch(parent, at, "Blossom", blooms[i], i)


func wheat(parent: Node3D, at: Vector3, area: Vector2, seed_value: int):
	if area.x <= 0. or area.y <= 0.:
		return
	var rand := RandomNumberGenerator.new()
	rand.seed = seed_value
	var nx := ceili(area.x/.46)
	var nz := ceili(area.y/.46)
	var blades := []
	for i in nx:
		for j in nz:
			var x := (i+rand.randf_range(.39,.61))/nx-.5
			var z := (j+rand.randf())/nz-.5
			var p := Vector3(x*area.x, 0., z*area.y)
			var band := .5+.24*sin(1.9*p.x+.57*p.z)+.24*cos(.74*p.x-1.11*p.z)
			var scale := rand.randf_range(.86,1.06)*(.86+.27*band)
			var basis := Basis(UP, rand.randf()*TAU).scaled(Vector3.ONE*scale)
			var tint := Color(.80,.76,.64).lerp(Color.WHITE, band)
			blades.append([Transform3D(basis,p), tint])
	# Both batches must have the same culling centre to switch in the same frame.
	var corner := Vector3(-.5*area.x-.72, -.08, -.5*area.y-.72)
	var bounds := AABB(corner, Vector3(area.x+1.44, 1.7, area.y+1.44))
	_patch(parent, at, "Wheat", blades, 0, bounds)
	_patch(parent, at, "DistantWheat", blades, 0, bounds)
