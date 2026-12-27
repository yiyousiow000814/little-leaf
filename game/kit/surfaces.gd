extends RefCounted
## Metric architectural finishes and a two-pitch roof. Coordinates are in metres.
const FINISH := preload("res://kit/masonry.gdshader")
const NAMES := ["stone", "plaster", "tiles", "thatch", "oak"]
var _materials := {}


func material(kind: String) -> Material:
	return _finish(kind, false)


func _finish(kind: String, modeled: bool) -> ShaderMaterial:
	var key := kind + ("_profile" if modeled else "")
	if not _materials.has(key):
		var index := NAMES.find(kind)
		assert(index >= 0, "Unknown finish " + kind)
		var mat := ShaderMaterial.new()
		mat.shader = FINISH
		mat.set_shader_parameter("surface", index)
		mat.set_shader_parameter("modeled", modeled)
		_materials[key] = mat
	return _materials[key]


# Bake the entire cover and its frame in two draw surfaces, independent of tile count.
class Batch:
	var st := SurfaceTool.new()

	func _init() -> void:
		st.begin(Mesh.PRIMITIVE_TRIANGLES)

	func tri(a: Vector3, b: Vector3, c: Vector3, facing: Vector3, tone: Color) -> void:
		var n := (c-a).cross(b-a)
		if n.length_squared() < 1.e-15:
			return
		var flip := n.dot(facing) < 0.
		st.set_normal((-n if flip else n).normalized())
		st.set_color(tone)
		st.add_vertex(a)
		st.add_vertex(c if flip else b)
		st.add_vertex(b if flip else c)

	func quad(a: Vector3, b: Vector3, c: Vector3, d: Vector3, facing: Vector3, tone: Color) -> void:
		tri(a,b,c,facing,tone)
		tri(a,c,d,facing,tone)

	func beam(a: Vector3, b: Vector3, w: float, h: float, tone: Color) -> void:
		var axis := (b-a).normalized()
		var u := axis.cross(Vector3.UP).normalized() * (.5*w)
		var v := u.cross(axis).normalized() * (.5*h)
		var offsets := [u+v,-u+v,-u-v,u-v]
		for j in 4:
			var p: Vector3 = offsets[j-1]
			var q: Vector3 = offsets[j]
			quad(a+p,b+p,b+q,a+q,p+q,tone)
		for end in [a,b]:
			quad(end+u+v,end-u+v,end-u-v,end+u-v,end-a if end==b else a-b,tone)

	func bake(parent: Node3D, name: String, mat: Material) -> void:
		var item := MeshInstance3D.new()
		item.name = name
		st.index()
		item.mesh = st.commit()
		item.material_override = mat
		item.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED
		parent.add_child(item)


func _tone(v: float) -> Color:
	return Color(v, v, v, 1.)


func _frame(batch: Batch, cover: Batch, w: float, d: float, rise: float, sign_z: float, reed: bool) -> void:
	var axis := Vector3.RIGHT
	var out := Vector3.BACK * sign_z
	var foot := out*d
	var peak := Vector3.UP*rise
	var slope := peak-foot
	var normal := Vector3(0.,d,rise*sign_z).normalized()
	var plank_count := maxi(1, ceili(slope.length()/.258))
	# Exposed reeds and laths under thatch, closed plank soffit under tiles.
	for row in plank_count:
		var a := foot.lerp(peak, float(row)/plank_count)
		var b := foot.lerp(peak, float(row+1)/plank_count)
		var color := _tone(.89 + .061*sin(row*3.73))
		if reed:
			cover.quad(a-axis*w,a+axis*w,b+axis*w,b-axis*w,-normal,_tone(.79+.017*sin(row)))
			if row%3==0:
				batch.beam(a-axis*w,a+axis*w,.064,.061,_tone(.84))
		else:
			batch.quad(a-axis*w,a+axis*w,b+axis*w,b-axis*w,-normal,color)
			batch.beam(a-axis*w+normal*.004,a+axis*w+normal*.004,.018,.014,_tone(.63))
	var lift := .214 if reed else .084
	var above := Vector3.UP*lift
	batch.quad(foot-axis*w,foot+axis*w,foot+axis*w+above,foot-axis*w+above,out,_tone(.87))
	batch.quad(foot-axis*w+above,foot+axis*w+above,peak+axis*w+above,peak-axis*w+above,normal,_tone(.54))
	for s in [-1.,1.]:
		var u: Vector3 = axis*w*s
		batch.quad(foot+u,peak+u,peak+u+above,foot+u+above,u,_tone(.81))
		batch.beam(foot+u-normal*.039,peak+u-normal*.039,.117,.173,_tone(1.06))
	batch.beam(foot-axis*(w+.074)-normal*.069,foot+axis*(w+.074)-normal*.069,.126,.17,_tone(.91))
	var count := maxi(2,ceili(2.*w/.81))
	for i in count:
		var x := axis * w * (2.*(i+.5)/count-1.)
		batch.beam(foot+x-normal*.091+out*.074,peak+x-normal*.091,.119,.186,_tone(.8))


func _tiles(batch: Batch, w: float, d: float, rise: float, s: float, rng: RandomNumberGenerator) -> void:
	var length := Vector2(d,rise).length()
	var cols := maxi(1,roundi(2.*w/.271))
	var rows := maxi(1,roundi(length/.323))
	var width := (2.*w+.124)/cols
	var normal := Vector3(0.,d,rise*s).normalized()
	var outer := Vector3.BACK*s
	for row in rows:
		var t0 := float(row)/rows - .038/length
		var t1 := minf(1.,float(row+1)/rows+.009/length)
		for col in cols:
			var x := -w-.062+width*col
			var color := Color(1., rng.randf_range(.86,1.13), rng.randf_range(.88,1.14)) * _tone(rng.randf_range(.86,1.13))
			var rolled := rng.randf_range(.047,.061)
			var lower := Vector3.ZERO
			var upper := Vector3.ZERO
			for j in 7:
				var u := float(j)/6.
				var arc := .5-.5*cos(TAU*u)
				var t := t0-.012*arc/length
				var a := Vector3(x+width*u,rise*t+.154+rolled*arc,s*d*(1.-t))
				var b := Vector3(a.x,rise*t1+.093+.043*arc,s*d*(1.-t1))
				if j:
					batch.quad(lower,a,b,upper,normal,color)
					var lip := Vector3.DOWN*.073
					batch.quad(lower,lower+lip,a+lip,a,outer,color*_tone(.76))
				if j==0 or j==6:
					var edge := Vector3.LEFT if not j else Vector3.RIGHT
					batch.quad(a,b,b-Vector3.UP*.026,a-Vector3.UP*.062,edge,color*_tone(.8))
				lower=a
				upper=b


func _reeds(batch: Batch, w: float, d: float, rise: float, s: float, rng: RandomNumberGenerator) -> void:
	var length := Vector2(d,rise).length()
	var rows := maxi(1,roundi(length/.359))
	var cols := maxi(3,roundi(2.*w/.122))
	var dx := (2.*w+.16)/cols
	var normal := Vector3(0.,d,rise*s).normalized()
	var out := Vector3.BACK*s
	for row in rows:
		var t := float(row)/rows
		var end := minf(1.,float(row+1)/rows+.041/length)
		var previous := Vector3.ZERO
		var top := Vector3.ZERO
		for j in range(cols+1):
			var x := -w-.08+dx*j
			var fray := rng.randf_range(-.017,.017)+.017*sin(x*3.+row*7.3)
			var v := t - ((.068 if row==0 else .018)+fray)/length
			var a := Vector3(x,rise*v+.305+rng.randf_range(-.008,.008),s*d*(1.-v))
			var b := Vector3(x,rise*end+.233,s*d*(1.-end))
			if j:
				var color := _tone(rng.randf_range(.928,1.083))
				batch.quad(previous,a,b,top,normal,color)
				var lip := Vector3.DOWN*(.255 if row==0 else .084)
				batch.quad(previous,previous+lip,a+lip,a,out,color*_tone(.86 if row==0 else .96))
				if row==0:
					for strand in 4:
						var c := previous.lerp(a,strand*.25)
						var e := previous.lerp(a,(strand+1)*.25)
						var tip := (c+e)*.5 + out*rng.randf_range(.017,.067) - Vector3.UP*rng.randf_range(.278,.407)
						tip.x += rng.randf_range(-.036,.036)
						batch.tri(c,e,tip,out,color*_tone(rng.randf_range(.78,1.09)))
			if j==0 or j==cols:
				var edge := Vector3.LEFT if not j else Vector3.RIGHT
				batch.quad(a,b,b-Vector3.UP*.218,a-Vector3.UP*.28,edge,_tone(.86))
			previous=a
			top=b


func _ridge(batch: Batch, w: float, rise: float, reed: bool, rng: RandomNumberGenerator) -> void:
	var count := maxi(1,ceili(2.*w/(.283 if reed else .397)))
	var dx := (2.*w+.24)/count
	var radius := .188 if reed else .156
	for j in count:
		var x := -w-.12+dx*j
		var a := Vector3(x,rise+(.202 if reed else .074),0.)
		var b := a+Vector3.RIGHT*(dx+.017)
		var color := _tone(rng.randf_range(1.01,1.13))
		var span := Vector3.BACK*radius
		batch.quad(a-span,b-span,b+span,a+span,Vector3.DOWN,color*_tone(.74))
		for i in 10:
			var u := Vector3(0.,sin(i*PI/10.),cos(i*PI/10.))
			var v := Vector3(0.,sin((i+1)*PI/10.),cos((i+1)*PI/10.))
			var r := radius+.018
			batch.quad(a+u*r,b+u*radius,b+v*radius,a+v*r,u+v,color)
			batch.tri(a,a+u*r,a+v*r,Vector3.LEFT,color*_tone(.74))
			if j==count-1:
				batch.tri(b,b+u*radius,b+v*radius,Vector3.RIGHT,color*_tone(.76))


## Eave dimensions include the overhang. The soffit runs from at.y to at.y+rise.
## For a centred gable spanning D metres use base y = at.y + rise*(1-D/depth).
func roof(parent: Node3D, at: Vector3, width: float, depth: float, rise: float, kind: String) -> Node3D:
	assert(kind in ["tiles", "thatch"] and minf(width,depth)>0. and rise>0.)
	var root := Node3D.new()
	root.name = "ClayRoof" if kind=="tiles" else "ReedRoof"
	root.position = at
	parent.add_child(root)
	var wood := Batch.new()
	var cover := Batch.new()
	var reed := kind=="thatch"
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(Vector3(width,depth,rise))
	for s in [-1.,1.]:
		_frame(wood,cover,width*.5,depth*.5,rise,s,reed)
		if reed:
			_reeds(cover,width*.5,depth*.5,rise,s,rng)
		else:
			_tiles(cover,width*.5,depth*.5,rise,s,rng)
	wood.beam(Vector3(-width*.5-.1,rise-.111,0.),Vector3(width*.5+.1,rise-.111,0.),.202,.209,_tone(.97))
	_ridge(cover,width*.5,rise,reed,rng)
	wood.bake(root,"Frame",_finish("oak",true))
	cover.bake(root,"Cover",_finish(kind,true))
	return root
