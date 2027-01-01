extends RefCounted
## Seaside trees use the district's instancing, weather and distance switches.
## Mesh space is one crown radius. Keep the layout of major branches identical
## in both meshes, even when the small sprays of leaves are omitted.

const UP := Vector3.UP
const TURN := 2.39996323
const TONES := {
	"round": ["284b43","3d704e","67964d","92b953","bdd767"],
	"pine": ["183e40","275846","3b7853","64a461","9cc874"],
	"birch": ["375844","567c42","86a63e","adca56","d6dc77"],
	"orange_t": ["844034","ab582d","d77a30","eda743","f6cb61"],
	"redmaple": ["672c37","92343b","bc4c39","dc6747","f89758"],
	"bamboo_t": ["6f9a66", "84ac6e", "9abd7b", "b1cd8d", "c8dba3"],
	"palm": ["5c8f66", "72a46c", "8bb977", "a7cb88", "c3da9f"],
}
var _cache := {}
var _out: SurfaceTool
var _fronds: SurfaceTool

# Keep bark and static geometry on the original crop material.
class LeafSurface:
	static var material:ShaderMaterial

static func fronds()->ShaderMaterial:
	if not LeafSurface.material:
		LeafSurface.material=ShaderMaterial.new()
		LeafSurface.material.shader=preload("res://look/fronds.gdshader")
	return LeafSurface.material

static func finish_fronds(st:SurfaceTool,tree:ArrayMesh):
	st.set_material(fronds())
	st.index()
	st.commit(tree)

var _palette: Array[Color] = []
var _far: bool


func model(crops, kind: String, variant: int, far: bool) -> ArrayMesh:
	var key := "%s.%s.%s"%[kind,variant,far]
	if not _cache.has(key):
		_palette.clear()
		for tint in TONES[kind]:
			_palette.append(Color(tint).darkened(variant*.024))
		_far = far
		_out = crops._start()
		if kind in ["palm","banana","bamboo_t","fir","sapling"]:_fronds=crops._start()
		if kind=="bamboo_t":
			_bamboo(variant)
		elif kind=="palm":
			_palm(variant)
		else:
			_tree(kind,variant)
		_cache[key] = crops._finish(_out,1)
		if _fronds:
			finish_fronds(_fronds,_cache[key])
			_fronds=null
		_out = null
	return _cache[key]


func _dir(a: float) -> Vector3:
	return Vector3(cos(a),0.,sin(a))


func _tri(a: Vector3,b: Vector3,c: Vector3,color: Color,normal: Vector3,flex:=0.):
	var dest := _fronds if _fronds and flex>0. else _out
	dest.set_normal(normal)
	dest.set_color(color)
	dest.set_uv(Vector2(flex,1. if flex>0. else 0.))
	dest.add_vertex(a)
	if (c-a).cross(b-a).dot(normal)>0.:
		dest.add_vertex(b)
		dest.add_vertex(c)
	else:
		dest.add_vertex(c)
		dest.add_vertex(b)


func _stem(a: Vector3,b: Vector3,r0: float,r1: float,c: Color,sides: int):
	var axis := (b-a).normalized()
	var tangent := axis.cross(Vector3.RIGHT if absf(axis.x)<.8 else UP).normalized()
	for i in sides:
		var u := tangent.rotated(axis,TAU*i/sides)
		var v := tangent.rotated(axis,TAU*(i+1)/sides)
		var n := (u+v).normalized()
		var shade := c.darkened(.068*(i%3))
		_tri(a+u*r0,a+v*r0,b+v*r1,shade,n)
		_tri(a+u*r0,b+u*r1,b+v*r1,shade,n)


func _brush(at: Vector3, d: Vector3, length: float, width: float, c: Color, flex: float):
	var wing := d.cross(UP).normalized()*width
	var tip := at+d*length
	var waist := at.lerp(tip,.48)+UP*width*.47
	var n := (UP+d*.25).normalized()
	_tri(at,waist+wing,tip,c,n,flex)
	_tri(at,tip,waist-wing,c.darkened(.085),n,flex)


func _spray(at: Vector3, d: Vector3, size: float, hue: Color, tilt: float):
	# The outer edge is a broken brush stroke made of overlapping leaf fans.
	var right := d.cross(UP).normalized()
	var axis := (d+UP*tilt).normalized()
	var n := right.cross(axis).normalized()
	var previous := at-right*size*.55
	var center := at+axis*size*.32+n*size*.19
	for i in 7:
		var a := (i-3)*.57
		var reach := size*(1. if i%2 else .69)
		var point := at+axis*reach*cos(a)+right*reach*.82*sin(a)
		if i:
			_tri(center,previous,point,hue if i<5 else hue.darkened(.09),n,.043)
		previous=point


func _crown(at: Vector3, size: float, depth: float, angle: float, seed_value: float, tier: float):
	# Broad masses of cool shadow and warm sunlight. An uneven, overlapping
	# rim and a handful of small leaf strokes break the silhouette.
	var sides := 6 if _far else 14
	var axis := _dir(angle)
	var side := axis.cross(UP)
	var bottom := at-UP*size*depth*.52-axis*size*.07
	var top := at+UP*size*depth*.92+axis*size*.09
	var dark := _palette[0].lerp(_palette[1],.35+.47*tier)
	var mid := _palette[1].lerp(_palette[2],tier*.91)
	var base := _palette[2].lerp(_palette[3],tier*.84)
	var cap := _palette[3].lerp(_palette[4],tier*.76)
	var previous := Vector3.ZERO
	var shoulder := Vector3.ZERO
	var lower := Vector3.ZERO
	for i in range(sides+1):
		var a := (i%sides)*TAU/sides
		var radial := cos(a)*axis+sin(a)*side*.8
		var waviness := .085*cos(3.*a+seed_value)+.096*sin(5.*a+angle)
		var extent := 1.09 if _far else .98
		var edge := at+size*(radial*(extent+waviness)+UP*depth*(.14*sin(4.*a+seed_value)-.015))
		var under := at+size*(radial*(.72+.08*cos(4.*a-angle))+UP*depth*(-.34+.09*cos(5.*a)))
		var inner := at+size*(radial*(.69+.09*sin(3.*a+angle))+UP*depth*(.622+.134*cos(a*3.-seed_value)))
		if i>0:
			var n := (UP*.92+radial*.37).normalized()
			var lit := cos(seed_value+2.*a)>.12
			if _far:
				_tri(bottom,previous,edge,dark,(radial-UP*.5).normalized(),.024)
				_tri(shoulder,previous,edge,mid,n,.03)
				_tri(shoulder,edge,inner,base if lit else mid,n,.03)
				_tri(top,shoulder,inner,cap if lit else base,n,.03)
			else:
				var rim := (radial+UP*.11).normalized()
				_tri(bottom,lower,under,dark,(radial-UP*.54).normalized(),.023)
				_tri(lower,previous,edge,dark if lit else mid,rim,.026)
				_tri(lower,edge,under,dark,rim,.026)
				_tri(shoulder,previous,edge,mid,n,.03)
				_tri(shoulder,edge,inner,base if lit else mid,n,.03)
				_tri(top,shoulder,inner,cap if lit else base,n,.03)
				if (i+int(seed_value))%2==0:
					var root := edge.lerp(previous,.5)
					var d := radial.rotated(UP,.44*cos(seed_value+i))
					_spray(root.lerp(under,.48),d,size*(.42+.126*sin(i*5.11)),mid,-.47)
					_spray(root.lerp(inner,.26),radial,size*.368,base if lit else mid,.19)
				elif lit:
					_spray(inner.lerp(top,.16),radial,size*.38,cap,.51)
				elif i%3==0:
					_spray(lower.lerp(bottom,.46),radial,size*.47,mid,-.28)
		previous = edge
		shoulder = inner
		lower = under


func _tree(kind: String, variant: int):
	var pine := kind=="pine"
	var birch := kind=="birch"
	var bark := Color("d4c8a3") if birch else Color("694633") if pine else Color("81553c")
	var heading := variant*TURN
	var wind := _dir(heading)
	var sweep := .24 if pine else .074
	var height := (2.69 if birch else 1.95)+.082*variant
	var thickness := .048 if birch else .075
	var trunk: Array[Vector3] = []
	for i in 5:
		var t := i*.25
		var pt := UP*(t*height-.12)+wind*sweep*(t+.31*sin(t*7.+variant))
		pt += wind.cross(UP)*.059*sin(t*9.)
		trunk.append(pt)
		if i:
			var a := trunk[i-1]
			var r0 := thickness*(1.-(i-1)*.17)
			var r1 := thickness*(1.-i*.17)
			_stem(a,pt,r0,r1,bark,4 if _far else 8)
			if birch and not _far:
				for j in 4:
					var along := _dir(TURN*(j+i*4))
					var pos := a.lerp(pt,.18+j*.2)+along*lerpf(r0,r1,.18+j*.2)
					var flank := along.cross(UP)*r0
					_tri(pos-flank*.56,pos+flank*.61,pos+UP*.023,Color("78684f"),along)
	if not _far:
		for i in 5:
			var d := _dir(i*TAU/5.+heading)
			_stem(trunk[0]+UP*.366,d*.215-UP*.071,.049,.027,bark,5)
	# Pine boughs follow the sea wind and form shelves. Broadleaf branches
	# divide around the trunk, with smaller, paler crowns higher up.
	var count := 11 if pine else 10
	for i in count:
		var t := i/float(count)
		var angle := heading+TURN*i+.21*cos(i*4.+variant)
		var radial := _dir(angle)
		var at := lerpf(1.19,3.71,t)
		var start := trunk[int(at)].lerp(trunk[int(at)+1],fmod(at,1.))
		var reach := (.63-.35*t*t)+.086*cos(4.23*i+variant)
		if not pine:
			reach += .076*sin(t*TAU-1.63)
		if birch:
			reach *= .84
		var fork := start+radial*(reach*.55)+UP*(.092+.066*cos(i*2.))
		var end := start+radial*reach+UP*(.20+.093*sin(i*4.+variant))
		if not pine:
			end += UP*(.225-.13*t)
		else:
			end += wind*.07
		var radius := (.42+.057*sin(TURN*i+variant))*(1.-.11*t)
		if _far:
			_stem(start,end,.03,.011,bark,3)
		else:
			_stem(start,fork,.035,.026,bark,5)
			_stem(fork,end,.027,.009,bark,4)
		var depth := .51 if pine else 1.14 if birch else .89
		_crown(end,radius,depth,angle,variant*9.1+i,t)
		if i%2==0:
			var sub := end+radial.cross(UP)*radius*.66-UP*radius*.26
			if not _far:
				_stem(fork,sub,.017,.008,bark,4)
			_crown(sub,radius*.71,depth,angle+.45,variant*8.+i+.68,t*.79)
	_crown(trunk[4]+UP*.17,.381,.71 if pine else .94,heading,variant*4.19,1.)


func _bamboo(variant: int):
	for j in 5:
		var heading := TURN*(j+variant)
		var axis := _dir(heading)
		var h := 2.48+.41*cos(j*2.57+variant)
		var bottom := axis*(.094+.056*j)-UP*.12
		var last := bottom
		var nodes := 5 if _far else 10
		for i in nodes:
			var t := (i+1)/float(nodes)
			var end := bottom+UP*h*t+axis*(.36*t*t+.07*t)
			var r := .031-.014*t
			_stem(last,end,r+.002,r,_palette[2],3 if _far else 5)
			if not _far:
				_stem(end-UP*.013,end+UP*.008,r+.005,r+.003,_palette[1],5)
			last = end
		for i in 7:
			var t := .32+.11*i
			var at := bottom+UP*h*t+axis*(.36*t*t+.07*t)
			var d := _dir(heading+i*TURN)
			var tip := at+d*(.349-.091*t)+UP*(.172+.092*sin(i+j))
			if _far:
				_tri(at,tip+d.cross(UP)*.25,tip-d.cross(UP)*.25,_palette[2],UP,.041)
				_tri(tip+d.cross(UP)*.25,tip-d.cross(UP)*.25,
						tip+d*.231-UP*.209,_palette[1],(UP+d).normalized(),.041)
			else:
				_tri(at-UP*.012,at+UP*.012,tip,_palette[1],d.cross(UP),.01)
				for k in 9:
					var ray := d.rotated(UP,cos(k*TURN)*1.53)+UP*(.26-.16*k)
					var c := _palette[1+(k+i+j)%3]
					_brush(at.lerp(tip,.25+k*.092),ray,.295+.068*sin(j+k),.051,c,.063)


func _palm(variant: int):
	var axis := _dir(variant*TURN)
	var crown := axis*.173+UP*(2.34+.08*variant)
	var count := 5 if _far else 16
	var last := -UP*.15
	for i in count:
		var t := (i+1)/float(count)
		var end := Vector3(crown.x*t*t,crown.y*t,crown.z*t*t)
		_stem(last,end,.087-.034*i/count,.087-.034*t,Color("a17445").darkened(.068*(i%3)),6)
		last=end
	for i in 17:
		var d := _dir(i*TURN+variant*.1)
		var side := d.cross(UP)
		var t := i/16.
		var reach := .94-.421*t*t
		var n := 4 if _far else 9
		var prev := crown
		for j in n:
			var u := (j+1)/float(n)
			var mid := crown+d*reach*u+UP*(u*(.33+1.08*t)-.77*u*u)
			var w := .011+.158*sin(PI*u)
			var normal := (UP+d*(u*1.54-.33-1.08*t)).normalized()
			for s in [-1.,1.]:
				var edge: Vector3 = mid+side*w*s+d*.071-UP*(w*.61)
				var color := _palette[mini(3,1+int(t*2.61))]
				_tri(prev,edge,mid,color,normal,u*.085)
				if not _far:
					_tri(prev,edge,prev+side*s*w*.84-UP*.058,color.darkened(.153),normal,u*.085)
			prev = mid
