extends RefCounted
## Metric architectural finishes and a two-pitch roof. Coordinates are in metres.
const FINISH := preload("res://kit/masonry.gdshader")
const NAMES := ["stone", "plaster", "tiles", "thatch", "oak"]
const CLAY_PROFILE := [0.,.014,.124,.786,1.,.786,.124,.014,0.]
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

	func peg(center: Vector3, normal: Vector3, radius: float) -> void:
		var u := normal.cross(Vector3.UP).normalized()*radius
		var v := normal.cross(u)
		var front := center+normal*.012
		for j in 7:
			var a := u*cos(j*TAU/7.)+v*sin(j*TAU/7.)
			var b := u*cos((j+1)*TAU/7.)+v*sin((j+1)*TAU/7.)
			quad(center+a,center+b,front+.78*b,front+.78*a,a+b,Color(.59,.57,.52))
			tri(front,front+.78*b,front+.78*a,normal,Color(.82,.78,.7))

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
	var fascia := foot-normal*.069
	batch.beam(fascia-axis*(w+.074),fascia+axis*(w+.074),.126,.17,_tone(.91))
	var bead := fascia+out*.062-Vector3.UP*.055
	batch.beam(bead-axis*(w+.078),bead+axis*(w+.078),.027,.031,_tone(1.16))
	var count := maxi(2,ceili(2.*w/.81))
	for i in count:
		var x := axis * w * (2.*(i+.5)/count-1.)
		var tail := foot+x-normal*.097+out*.094
		var along := (peak+x-normal*.097-tail).normalized()
		batch.beam(tail,peak+x-normal*.097,.119,.186,_tone(.76+.065*cos(i*4.17)))
		batch.beam(tail+along*.012,tail+along*.051,.135,.198,_tone(1.06))
		batch.peg(tail,-along,.021)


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
			var rolled := rng.randf_range(.057,.075)
			var bulge := rng.randf_range(-.027,.027)
			var kick := rng.randf_range(-.012,.012)
			var chipped := rng.randf()<.123
			var chip_at := rng.randi_range(1,CLAY_PROFILE.size()-2)
			var lower := Vector3.ZERO
			var upper := Vector3.ZERO
			var rim := Vector3.ZERO
			for j in CLAY_PROFILE.size():
				var u := float(j)/(CLAY_PROFILE.size()-1)
				# Half-round cover rolls over a shallow, open pan. A continuous
				# clay bed under the overlaps prevents pinholes at the broken rims.
				var curve: float = CLAY_PROFILE[j]
				var t := t0-(.018*curve+kick+.009*(u-.5))/length
				var skew := bulge*curve
				var seam := x+width*u
				var a := Vector3(seam+width*skew,rise*t+.158+rolled*curve,s*d*(1.-t))
				var b := Vector3(seam,rise*t1+.093+.051*curve,s*d*(1.-t1))
				var nick := .016 if chipped and j==chip_at else 0.
				var edge_point := a+outer*(.01-nick)-Vector3.UP*(.009+nick*.68)
				if j:
					batch.quad(lower,a,b,upper,normal,color)
					batch.quad(lower,a,edge_point,rim,normal+outer,color*_tone(1.16))
					var lip := Vector3.DOWN*.074
					batch.quad(rim,lower+lip,a+lip,edge_point,outer,color*_tone(.77))
					if row==0:
						var back := Vector3.UP*.024-outer*.061
						batch.quad(lower+lip,a+lip,a+lip+back,lower+lip+back,-normal,color*_tone(.58))
				if j==0 or j==CLAY_PROFILE.size()-1:
					var edge := Vector3.LEFT if not j else Vector3.RIGHT
					var inset := edge*.002
					batch.quad(a,b,b-Vector3.UP*.026-inset,a-Vector3.UP*.062-inset,edge,color*_tone(.8))
				lower=a
				upper=b
				rim=edge_point


func _reeds(batch: Batch, w: float, d: float, rise: float, s: float, rng: RandomNumberGenerator) -> void:
	var length := Vector2(d,rise).length()
	var rows := maxi(1,roundi(length/.359))
	var cols := maxi(3,roundi(2.*w/.122))
	var dx := (2.*w+.16)/cols
	var normal := Vector3(0.,d,rise*s).normalized()
	var out := Vector3.BACK*s
	for row in rows:
		var t := float(row)/rows + (.019*sin(row*2.27))/length
		var end := minf(1.,float(row+1)/rows+.041/length)
		var previous := Vector3.ZERO
		var top := Vector3.ZERO
		for j in range(cols+1):
			var x := -w-.08+dx*j
			var fray := rng.randf_range(-.021,.021)+.032*sin(x*3.+row*7.3)+.013*cos(x*6.5)
			var v := t - ((.068 if row==0 else .018)+fray)/length
			var a := Vector3(x,rise*v+.305+rng.randf_range(-.008,.008),s*d*(1.-v))
			var b := Vector3(x,rise*end+.251,s*d*(1.-end))
			if j:
				var color := _tone(rng.randf_range(.922,1.086))
				# Cupped handfuls. Bundle ends are rounded over the barge
				# rather than sliced on one flat vertical plane.
				var mid := previous.lerp(a,rng.randf_range(.38,.62))+normal*rng.randf_range(.008,.023)
				var crown := (b+top)*.5 + normal*.004
				batch.quad(previous,mid,crown,top,normal,color)
				batch.quad(mid,a,b,crown,normal,color)
				if row==0:
					var knee := out*.036-Vector3.UP*.095
					var skirt := Vector3.DOWN*(.246+.024*sin(x*7.04))
					var bend := mid+knee+out*.031
					batch.quad(previous,mid,bend,previous+knee,out+normal,color)
					batch.quad(mid,a,a+knee,bend,out+normal,color)
					batch.quad(previous+knee,previous+skirt,mid+skirt,bend,out,color*_tone(.91))
					batch.quad(bend,mid+skirt,a+skirt,a+knee,out,color*_tone(.91))
					for strand in 9:
						var u := strand/9.
						var c := previous.lerp(a,u)+knee+out*.024
						var e := previous.lerp(a,u+.136)+knee+out*.024
						var tip := (c+e)*.5 + out*rng.randf_range(-.042,.039) - Vector3.UP*rng.randf_range(.147,.292)
						tip.x += rng.randf_range(-.047,.047)
						var straw := color*_tone(rng.randf_range(.77,1.18))
						batch.tri(c,e,tip,out,straw)
						if strand%2==0:
							var root := previous.lerp(a,u)+normal*.016
							batch.quad(c,e,root+Vector3.RIGHT*.016,root,out+normal,straw)
				else:
					var lip := Vector3.DOWN*.079
					batch.quad(previous,previous+lip,mid+lip,mid,out,color*_tone(.93))
					batch.quad(mid,mid+lip,a+lip,a,out,color*_tone(.93))
					for strand in 4:
						var base := previous.lerp(a,.25*strand)
						var peak := mid if strand<2 else a
						var root := previous if strand<2 else mid
						var c := root.lerp(peak,.5*(strand%2))
						var e := root.lerp(peak,.5*(strand%2)+.55)
						var tuft := base+out*rng.randf_range(.022,.065)+Vector3.DOWN*rng.randf_range(.045,.093)
						tuft.x += rng.randf_range(-.009,.035)
						batch.tri(c,e,tuft,out+normal,color*_tone(rng.randf_range(.87,1.11)))
			if j==0 or j==cols:
				var edge := Vector3.LEFT if not j else Vector3.RIGHT
				batch.quad(a,b,b-Vector3.UP*.218,a-Vector3.UP*.28,edge,_tone(.86))
			previous=a
			top=b


func _ridge(batch: Batch, wood: Batch, w: float, rise: float, reed: bool, rng: RandomNumberGenerator) -> void:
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
			var r := radius+(.009 if reed else .022)
			batch.quad(a+u*r,b+u*radius,b+v*radius,a+v*r,u+v,color)
			if reed and j%2==0:
				# Paired cane bindings over the crown. Three exposed sides share
				# adjoining ends along the curve, with no internal caps.
				for offset in [.012,.046]:
					var knot: Vector3 = a+Vector3.RIGHT*offset
					var along := Vector3.RIGHT*.009
					var first := knot+u*(r+.016)
					var last := knot+v*(r+.016)
					wood.quad(first-along,last-along,last+along,first+along,u+v,_tone(.98))
					for direction in [Vector3.RIGHT,Vector3.LEFT]:
						var anchor: Vector3 = knot+direction*.009
						wood.quad(anchor+u*radius,anchor+v*radius,last+direction*.009,first+direction*.009,direction,_tone(.78))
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
	_ridge(cover,wood,width*.5,rise,reed,rng)
	wood.bake(root,"Frame",_finish("oak",true))
	cover.bake(root,"Cover",_finish(kind,true))
	return root
