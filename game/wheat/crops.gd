extends Node3D
var _scene_quality=preload("res://quality/access.gd").current()
## One crop sample per surveyed square metre, in absolute map coordinates.
## No placement outside the caller's mask. Tiles swap detail with the camera.
const MEADOW = preload("res://kit/meadow.gd")
const CROP = preload("res://wheat/crops.gdshader")
const UP = Vector3.UP
const GOLDEN = 2.399963
const TILE = 20
var _kit := MEADOW.new()
var _materials: Array[ShaderMaterial] = []
var _trees := {}
var _rng := RandomNumberGenerator.new()


func _init():
	for i in 5:
		var m := ShaderMaterial.new()
		m.shader = CROP
		m.set_shader_parameter("section", i)
		_materials.append(m)


func _ready():
	_scene_quality.changed.connect(_refresh_ranges)
	_refresh_ranges([])


func _refresh_ranges(_keys: Array):
	# The shader blends the middle and horizon wheat inside their overlap.
	for i in [2,3,4]:
		_materials[i].set_shader_parameter("fade_scale",_scene_quality.reach("plants" if i==4 else "scenery",1.))


func weather(_wind: Vector2, rain: float) -> void:
	for m in _materials:
		m.set_shader_parameter("rain", clampf(rain, 0., 1.))


func _dir(a: float) -> Vector3:
	return Vector3(cos(a),0.,sin(a))


func _put(tool: SurfaceTool, p: Vector3, c: Color, bend: float, u := 1., n := UP):
	tool.set_normal(n)
	tool.set_color(c)
	tool.set_uv(Vector2(bend,u))
	tool.add_vertex(p)


func _start() -> SurfaceTool:
	var out := SurfaceTool.new()
	out.begin(Mesh.PRIMITIVE_TRIANGLES)
	return out


func _finish(tool: SurfaceTool, section: int) -> ArrayMesh:
	tool.set_material(_materials[section])
	tool.index()
	return tool.commit()


func _sheaves(distant: bool) -> ArrayMesh:
	# Three offset sprays share a single root sample. The lower parts extend
	# into the slope, so that the outermost stalks never seem to float.
	var tool := _start()
	var source := _kit._model("DistantWheat" if distant else "Wheat")
	for i in 3:
		var b := Basis(UP,GOLDEN*i).scaled(Vector3(.82,.93+.052*i,.82))
		var at := _dir(i*TAU/3.)*.253-UP*.044
		tool.append_from(source,0,Transform3D(b,at))
	return _finish(tool,3 if distant else 0)


func _field_cards() -> ArrayMesh:
	var out := _start()
	for j in 3:
		var d := _dir(j*PI/3.)*.59
		var a := -d-UP*.12
		var b := d-UP*.12
		var c := d+UP*(.97+j*.04)
		var e := -d+UP*(1.07-j*.043)
		for v in [a,b,c,c,e,a]:
			var top: bool = v.y>0.
			_put(out,v,Color("edc665") if top else Color("a07e3a"),.15 if top else .0,
					1. if v==b or v==c else .0, (UP+d*.46).normalized())
	return _finish(out,2)


func _grasses() -> ArrayMesh:
	# Satellite tufts nest inside the mask clearance around each grass root.
	var tool := _start()
	var source := _kit._model("Grass")
	for i in 3:
		var scale := Vector3(.72,1.19,.72) if i==0 else Vector3(.43,.66,.43)
		var at := Vector3.ZERO if i==0 else _dir(i*GOLDEN)*.176-UP*.019
		var basis := Basis(UP,i*GOLDEN).scaled(scale)
		tool.append_from(source,0,Transform3D(basis,at))
	return _finish(tool,4)


func _wildflowers(poppy: bool) -> ArrayMesh:
	var out := _start()
	var petals := 5 if poppy else 9
	var color := Color("d93624") if poppy else Color("4766db")
	for i in 5:
		var d := _dir(GOLDEN*i)
		var side := d.cross(UP)
		var foot := d*i*.041-UP*.036
		var head := foot+d*.056+UP*_rng.randf_range(.70,1.08)
		var axis := (UP+d*_rng.randf_range(.2,.93)).normalized()
		var r := _rng.randf_range(.052,.079) if poppy else _rng.randf_range(.043,.069)
		for offset in [side*.006,d*.006]:
			for v in [foot-offset,head-offset,head+offset,head+offset,foot+offset,foot-offset]:
				_put(out,v,Color("577a38"),.106 if v.y>0. else .0)
		for j in petals:
			var p := side.rotated(axis,TAU*j/petals)*r
			var w := p.cross(axis)*(.74 if poppy else .30)
			var rim := head+p+axis*r*(.55 if poppy else .16)
			var cup := head+p*.61+axis*r*.14
			for v in [head,rim-w,cup,cup,rim-w,rim+p*.16,cup,rim+p*.16,rim+w,head,cup,rim+w]:
				var petal := color.darkened(.49 if v==head else (.13 if v==cup else .0))
				_put(out,v,petal,.106,1.,axis)
			for v in [head+axis*.022,head+p*.42+axis*.013,head+p.rotated(axis,TAU/petals)*.42+axis*.013]:
				_put(out,v,Color("472331") if poppy else Color("303684"),.106,1.,axis)
	return _finish(out,1)


func _pine() -> ArrayMesh:
	var out := _start()
	# Foliage sprays droop towards their tips. The live, uppermost growth
	# is pale, and individual branches shorten towards the central leader.
	for j in 10:
		var a := _dir(j*TAU/10.)*.069
		var b := _dir((j+1)*TAU/10.)*.069
		var top := UP*2.84
		for v in [a-UP*.05,b-UP*.05,top]:
			_put(out,v,Color("67472d"),.0,.0,a.normalized())
	for tier in 14:
		var t := tier/14.
		var origin := UP*(.61+t*2.21)
		var radius := (.97-.82*t)*_rng.randf_range(.89,1.04)
		for i in 11:
			var d := _dir(i*TAU/11.+GOLDEN*tier)
			var side := d.cross(UP)
			var reach := radius*_rng.randf_range(.79,1.06)
			var tip := origin+d*reach+UP*(.12-.35*reach+_rng.randf_range(-.14,.09))
			var inner := origin+UP*.25
			var wing := side*reach*.31
			var n := (UP+d).normalized()
			var hue := Color("285642").lerp(Color("72a94d"),.54*t+_rng.randf_range(.0,.28))
			for v in [inner,tip-wing,tip,inner,tip,tip+wing]:
				_put(out,v,hue,.032 if v!=inner else .012,1.,n)
			for j in 5:
				var f := .36+j*.15
				var root := inner.lerp(tip,f)
				for sign_x in [-1.,1.]:
					var peak: Vector3 = root+side*sign_x*reach*(.42-.22*f)+d*.11-UP*(.088+.11*reach)
					for v in [root,peak,root+d*.12]:
						_put(out,v,hue.lightened(.085) if v==peak else hue,.046,1.,n)
	return _finish(out,1)


const ORCHARD = {
	# Fruit, shoot colour, relative fruit radius, vertical scale.
	"fr_apple": ["da3b27","84ad47",.039,.86],
	"fr_cherry": ["a41a30","679347",.025,.91],
	"fr_peach": ["f68c59","91b852",.038,.84],
	"fr_pear": ["d6c945","719844",.034,.96],
	"fr_plum": ["763960","547f47",.031,.88],
	"fr_persimmon": ["f67821","729440",.041,.91],
	"fr_young": ["","a5c952",.0,.94],
}


func _fruit(tool: SurfaceTool, at: Vector3, kind: String, bend: float):
	var r: float = ORCHARD[kind][2]
	var pigment := Color(ORCHARD[kind][0])
	var stretch := 1.34 if kind=="fr_pear" else (.78 if kind=="fr_persimmon" else 1.)
	var inward := -Vector3(at.x,0.,at.z).normalized()
	var twig := at+inward*r*1.73+UP*.015
	for pair in (2 if kind=="fr_cherry" else 1):
		var center := twig-UP*r*stretch
		if kind=="fr_cherry":
			center += Vector3((pair*2-1)*r,-r*.43,0.)
		var stem := center+UP*r*stretch*.72
		for v in [at,stem+inward*.005,stem-inward*.005,at,stem+UP*.006,stem-UP*.006]:
			_put(tool,v,Color("68492a"),bend)
		var flank := inward.cross(UP)*r*.64
		for v in [stem,twig+flank,twig+inward*r*1.4,stem,twig-flank,twig+inward*r*1.4]:
			_put(tool,v,Color("719739"),bend)
		var neck := .51 if kind=="fr_pear" else .83
		for i in 6:
			var d := _dir(i*TAU/6.)
			var e := _dir((i+1)*TAU/6.)
			var a := d*.88-UP*.48
			var b := e*.88-UP*.48
			var c := d*neck+UP*.53
			var f := e*neck+UP*.53
			for v in [a,b,-UP,c,f,UP,a,c,b,b,f,c]:
				var normal: Vector3 = v.normalized()
				var pt: Vector3 = center + v*r*Vector3(1.,stretch,1.)
				_put(tool,pt,pigment.lightened(.11) if v.y>.4 else pigment,bend,1.,normal)


func _fruiting(mesh: ArrayMesh, kind: String, variant: int) -> ArrayMesh:
	# Anchor one fruit or pair to an actual outer leaf in each occupied sector.
	var arrays := mesh.surface_get_arrays(0)
	var uv: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
	var pts: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var picks := {}
	for i in pts.size():
		var p := pts[i]
		var reach := Vector2(p.x,p.z).length()
		if uv[i].y<.8 or reach<.47 or p.y<.64 or p.y>1.81:
			continue
		var sector := floori(atan2(p.z,p.x)*1.72+variant)
		var key := Vector2i(sector, floori(p.y*1.9))
		if not picks.has(key) or reach>picks[key][0]:
			picks[key] = [reach,i]
	if picks.is_empty():
		return mesh
	var fruit := _start()
	for row in picks.values():
		var i: int = row[1]
		_fruit(fruit,pts[i],kind,uv[i].x)
	# Both sources need index buffers when combined into the same draw.
	var out := _start()
	out.append_from(mesh,0,Transform3D.IDENTITY)
	out.append_from(_finish(fruit,1),0,Transform3D.IDENTITY)
	return _finish(out,1)


func _palm(variant: int, far: bool) -> ArrayMesh:
	var out := _start()
	var height := 2.59+.083*variant
	var lean := _dir(GOLDEN*variant)*.17
	var steps := 5 if far else 16
	for i in steps:
		var t := float(i)/steps
		var f := float(i+1)/steps
		var a := UP*(height*t-.048)+lean*t*t
		var b := UP*(height*f-.048)+lean*f*f
		var bark := Color("986549").darkened(.12*(i%3))
		for j in 8:
			var d := _dir(j*TAU/8.)
			var e := _dir((j+1)*TAU/8.)
			var r := .083-.035*t
			var s := .083-.035*f
			for v in [a+d*r,a+e*r,b+e*s,b+e*s,b+d*s,a+d*r]:
				_put(out,v,bark,.0,.0,(d+e).normalized())
	var origin := UP*(height-.05)+lean
	for i in 17:
		var t := i/16.
		var d := _dir(GOLDEN*i)
		var side := d.cross(UP)
		var reach := .81-.32*t+.045*sin(i*4.1)
		var color := Color("35643c").lerp(Color("a0bd49"),t)
		var count := 4 if far else 14
		var previous := origin
		for j in count:
			var f := float(j+1)/count
			var center := origin+d*reach*f+UP*(f*(.15+1.1*t)-.58*f*f)
			var normal := (UP+d*(f-.5)).normalized()
			var spread := .025+.157*sin(PI*f)
			for sign_x in [-1.,1.]:
				var edge: Vector3 = previous+side*sign_x*spread+d*.105-UP*(.067+.071*f)
				for v in [previous,edge,center]:
					_put(out,v,color.darkened(.16) if v==edge else color,.092*f,1.,normal)
			previous = center
	return _finish(out,1)


func _orchard_distance(kind: String, variant: int, height: float) -> ArrayMesh:
	# Thousands of trees in continuous rows. Keep the dark lower canopy,
	# sunlit caps and short brown trunks at a fraction of the leaf count.
	var out := _start()
	var hue := Color(ORCHARD[kind][1])
	for i in 6:
		var a := _dir(i*TAU/6.)*.071
		var b := _dir((i+1)*TAU/6.)*.071
		for p in [a-UP*.04,b-UP*.04,UP*height*.81]:
			_put(out,p,Color("754833"),.0,.0,a.normalized())
	for j in 6:
		var d := _dir(j*TAU/5.+variant)
		var center := d*.40+UP*height*(.58+.058*sin(j*GOLDEN+variant))
		if j==5:
			center = UP*height*.78+d*.13
		var r := .53 if j!=5 else .61
		for i in 6:
			var a := _dir(i*TAU/6.)
			var b := _dir((i+1)*TAU/6.)
			var c := a*.79+UP*.61
			var f := b*.79+UP*.61
			for p in [a,b,-UP*.79,a,b,c,b,f,c,c,f,UP]:
				var n: Vector3 = (p+UP*.44).normalized()
				var color: Color = hue*(.77+.27*p.y+(.084 if j==5 else .0))
				_put(out,center+p*Vector3(r,height*.223,r),color,.03,.5,n)
	return _finish(out,1)


func _tree_mesh(kind: String, variant: int, far: bool) -> ArrayMesh:
	var key := "%s_%s_%s"%[kind,variant,far]
	if _trees.has(key):
		return _trees[key]
	if kind=="pine":
		if not _trees.has("pine"):
			_trees["pine"] = _pine()
		return _trees["pine"]
	if kind=="palm":
		_trees[key] = _palm(variant,far)
		return _trees[key]
	var bush := kind=="bush"
	var orchard := ORCHARD.has(kind)
	var source := _kit._model("Shrub" if bush else "Tree",variant)
	var arrays := source.surface_get_arrays(0)
	var colors: PackedColorArray = arrays[Mesh.ARRAY_COLOR]
	var uv: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
	var vertices: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var radius := 0.
	for i in vertices.size():
		var c := colors[i]
		var p := vertices[i]
		radius = maxf(radius,Vector2(p.x,p.z).length())
		if uv[i].y<.15:
			if kind=="birch":
				colors[i] = Color("e3dcc1").darkened(.47 if sin(p.y*29.+p.x*12.)>.72 else .08)
			continue
		var shade := clampf((c.g-.27)*1.82,.0,1.)
		if kind=="orange_t":
			colors[i] = Color("ae4923").lerp(Color("ffca51"),shade)
		elif kind=="sakura":
			colors[i] = Color("c56981").lerp(Color("ffe5e5"),shade)
		elif orchard:
			colors[i] = c.lerp(Color(ORCHARD[kind][1])*(.63+.54*shade),.43)
		elif kind=="olive":
			colors[i] = Color("48573a").lerp(Color("acbc83"),shade)
		elif kind=="ginkgo":
			colors[i] = Color("799331").lerp(Color("efca3a"),shade)
		elif kind=="birch":
			colors[i] = c.lerp(Color("a3ba48"),.3)
	arrays[Mesh.ARRAY_COLOR] = colors
	# Preserve the measured crown radius across asymmetric models. The far
	# silhouette is the same woody structure and canopy without folded leaves.
	var stature := 1.
	if orchard:
		stature = ORCHARD[kind][3]
	elif kind=="olive":
		stature = .76
	elif kind=="ginkgo":
		stature = 1.18
	for i in vertices.size():
		vertices[i] = vertices[i]*Vector3(1.,stature,1.)/radius
	arrays[Mesh.ARRAY_VERTEX] = vertices
	if far and orchard:
		var height := source.get_aabb().end.y*stature/radius
		_trees[key] = _orchard_distance(kind,variant,height)
		return _trees[key]
	if far:
		var index: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
		var keep := PackedInt32Array()
		for i in range(0,index.size(),3):
			if uv[index[i]].y>.8:
				continue
			keep.append(index[i])
			keep.append(index[i+1])
			keep.append(index[i+2])
		arrays[Mesh.ARRAY_INDEX] = keep
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
	mesh.surface_set_material(0,_materials[1])
	if orchard and kind!="fr_young" and not far:
		mesh = _fruiting(mesh,kind,variant)
	_trees[key] = mesh
	return mesh


func _batches(label: String, points: PackedVector3Array, models: Array,
		limits: Array, angles := PackedFloat32Array(), radii := PackedFloat32Array(), parent:Node3D=self):
	if points.is_empty():
		return
	var tree := not radii.is_empty()
	var field := label=="Wheat"
	var lo := points[0]
	var hi := lo
	var extent := 1.
	var buffer := PackedFloat32Array()
	buffer.resize(16*points.size())
	buffer.fill(0.)
	for i in points.size():
		var p := points[i]
		var angle := angles[i] if tree else _rng.randf()*TAU
		var size := radii[i] if tree else _rng.randf_range(.66,1.21)
		var h := size
		var tint := Color.WHITE
		if tree:
			extent = maxf(extent,size)
			var kind := label
			if kind!="bush" and kind!="pine":
				h *= clampf(1.03+(2.3-size)*.073,.81,1.16)
			tint = Color("e6f1d6").lerp(Color.WHITE,_rng.randf())
		elif field:
			var band := .5+.26*sin(.51*p.x+.79*p.z+sin(p.x*.31))+.22*cos(.82*p.x-.27*p.z+cos(p.z*.47))
			size = _rng.randf_range(.96,1.08)
			h = _rng.randf_range(.86,1.09)*(.92+.15*band)
			tint = Color("d9c9af").lerp(Color.WHITE,band)
		elif label=="Meadow":
			# Lower and lighten the tufts between tall, dark drifts.
			var t := .5+.28*cos(.79*p.z+.4*p.x)+.22*sin(.98*p.x-.25*p.z)
			h *= .53+.87*t
			size *= .71+.45*t
			tint = Color("c6d29a").lerp(Color.WHITE,1.-t*.8)
		elif label.begins_with("Margin"):
			size *= .93
			h *= .67
		else:
			h = _rng.randf_range(.87,1.14)
		lo = lo.min(p)
		hi = hi.max(p)
		var c := cos(angle)*size
		var s := sin(angle)*size
		var j := i*16
		# MultiMesh transform rows, followed by its colour multiplier.
		buffer[j]=c
		buffer[j+2]=s
		buffer[j+3]=p.x
		buffer[j+5]=h
		buffer[j+7]=p.y
		buffer[j+8]=-s
		buffer[j+10]=c
		buffer[j+11]=p.z
		buffer[j+12]=tint.r
		buffer[j+13]=tint.g
		buffer[j+14]=tint.b
		buffer[j+15]=1.
	var bounds := AABB(lo,hi-lo).grow(extent+.36)
	bounds.size.y += extent*(4.6 if tree else .5)
	for i in models.size():
		var batch := MultiMesh.new()
		batch.transform_format = MultiMesh.TRANSFORM_3D
		batch.mesh = models[i]
		batch.use_colors = true
		batch.instance_count = points.size()
		batch.buffer = buffer
		var patch := MultiMeshInstance3D.new()
		patch.name = label
		patch.multimesh = batch
		# Matching bounds avoid missing or double-rendered crops at a switch.
		patch.custom_aabb = bounds
		# Keep every surveyed crop row and orchard. Only incidental
		# wildflowers and meadow tufts can be thinned.
		var decorative := not (field or tree or label=="Plants")
		var kind := "plants" if decorative else "scenery"
		var far := 76. if field and i==1 else float(limits[i])
		_scene_quality.distance(patch,kind,limits[i-1] if i else 0.,far)
		if decorative:
			_scene_quality.scatter(patch)
		patch.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED if tree else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		parent.add_child(patch)


# Reuse the fruiting twigs and fruit colours specific to each orchard while
# dressing both orchards and wild rows with the town's wind-driven leaves.
class Orchard extends "res://look/grove_town.gd":
	var crop
	var cultivar := ""

	func _fruit(at: Vector3, _r: float, _stretch: float, _hue: Color, bend:=.027):
		if cultivar!="fr_young":
			crop._fruit(_out,at,cultivar,bend)

	func fruit_tree(owner_crop, kind: String, variant: int, far: bool) -> ArrayMesh:
		crop = owner_crop
		cultivar = kind
		var result := model(crop,"pear" if kind=="fr_pear" else "apple",variant,far)
		crop = null
		return result

func _grove(trees: Array):
	var options := OS.get_cmdline_user_args()
	var cards := not options.has("--legacy-look") and not options.has("--legacy-leaves")
	var grove := preload("res://look/grove_town.gd").new()
	var orchards := {}
	if cards:
		tree_exiting.connect(preload("res://look/grove.gd").release,CONNECT_ONE_SHOT)
	var batches := {}
	for t in trees:
		var p := Vector3(t[0],t[1],t[2])
		var kind := str(t[4])
		if kind.contains("橙"):
			kind = "orange_t"
		elif kind=="阔叶树":
			kind = "round"
		elif kind=="针叶树":
			kind = "pine"
		elif kind.begins_with("白桦"):
			kind = "birch"
		var variant := posmod(hash(p), 4 if kind=="bush" or ORCHARD.has(kind) else 6)
		var cell := 38. if ORCHARD.has(kind) else 90.
		var key := "%s:%d:%d:%d"%[kind,variant,floori(p.x/cell),floori(p.z/cell)]
		if not batches.has(key):
			batches[key] = [kind,variant,PackedVector3Array(),PackedFloat32Array(),PackedFloat32Array()]
		var row: Array = batches[key]
		row[2].append(p)
		row[3].append(-float(t[5]))
		row[4].append(float(t[3]))
	for row in batches.values():
		var k: String = row[0]
		var near: ArrayMesh
		var distant: ArrayMesh
		if not cards or k=="bush":
			near = _tree_mesh(k,row[1],false)
			distant = _tree_mesh(k,row[1],true)
		elif ORCHARD.has(k):
			if not orchards.has(k):
				orchards[k] = Orchard.new()
			near = orchards[k].fruit_tree(self,k,row[1],false)
			distant = orchards[k].fruit_tree(self,k,row[1],true)
		else:
			near = grove.model(self,k,row[1],false)
			distant = grove.model(self,k,row[1],true)
		_batches(k,row[2],[near,distant],[49. if ORCHARD.has(k) else 98.,0.],row[3],row[4])


func _tiles(points: PackedVector3Array, width: float) -> Dictionary:
	var tiles := {}
	for p in points:
		var key := Vector2i(floori(p.x/width),floori(p.z/width))
		if not tiles.has(key):
			tiles[key] = PackedVector3Array()
		tiles[key].append(p)
	return tiles


func _edge(p: Vector3, covered: Dictionary) -> bool:
	var key := Vector2i(floori(p.x/2.5),floori(p.z/2.5))
	for d in [Vector2i.UP,Vector2i.DOWN,Vector2i.LEFT,Vector2i.RIGHT]:
		if not covered.has(key+d):
			return true
	return false


# World parcels share the same stalks and climate materials across loads.
var field_models := []

func world_patch(points:PackedVector3Array) -> Node3D:
	if field_models.is_empty():
		# Only world_patch consumes the surveyed Maiqiu fields.
		for i in [0,2,3]:
			_materials[i].shader=preload("res://wheat/mai_field.gdshader")
			_materials[i].set_shader_parameter("section",i)
		_materials[2].set_shader_parameter("world_field",true)
		field_models = [_sheaves(false),_sheaves(true),_field_cards()]
	var patch := Node3D.new()
	add_child(patch)
	_rng.seed = 350719
	for cell in _tiles(points,TILE).values():
		_batches("Wheat",cell,field_models,[23.,32.,160.],PackedFloat32Array(),PackedFloat32Array(),patch)
	return patch


func plant(wheat: PackedVector3Array, grass: PackedVector3Array, trees: Array) -> void:
	_rng.seed = 350719
	var fields := [_sheaves(false),_sheaves(true),_field_cards()]
	var tuft := _grasses()
	var poppy := _wildflowers(true)
	var cornflower := _wildflowers(false)
	var covered := {}
	for p in wheat:
		covered[Vector2i(floori(p.x/2.5),floori(p.z/2.5))] = true
	for cell in _tiles(wheat,TILE).values():
		_batches("Wheat",cell,fields,[23.,32.,0.])
		var red := PackedVector3Array()
		var blue := PackedVector3Array()
		var verge := PackedVector3Array()
		for p in cell:
			if _rng.randf()>.28 or not _edge(p,covered):
				continue
			verge.append(p)
			if _rng.randf() > .34:
				continue
			if sin(p.x*.73+p.z*.43) > -.23:
				red.append(p)
			else:
				blue.append(p)
		_batches("Poppy",red,[poppy],[58.])
		_batches("Cornflower",blue,[cornflower],[58.])
		_batches("Meadow",verge,[tuft],[52.])
	for cell in _tiles(grass,34.).values():
		var red := PackedVector3Array()
		var blue := PackedVector3Array()
		for p in cell:
			if _rng.randf()>.23:
				continue
			var key := Vector2i(floori(p.x/2.5),floori(p.z/2.5))
			for d in [Vector2i.ZERO,Vector2i.LEFT,Vector2i.RIGHT,Vector2i.UP,Vector2i.DOWN]:
				if covered.has(key+d):
					if sin(.51*p.x+.63*p.z)>.0:
						red.append(p)
					else:
						blue.append(p)
					break
		_batches("MarginPoppy",red,[poppy],[66.])
		_batches("MarginCornflower",blue,[cornflower],[66.])
		_batches("Meadow",cell,[tuft],[72.])
	_grove(trees)


func _crop_group(kind:String) -> ArrayMesh:
	var tool:=_start()
	var bloom:=kind.begins_with("flower")
	var hue:=Color(kind.substr(6)) if bloom else Color("90af44")
	for i in 5:
		var p:=_dir(i*GOLDEN)*(.37 if i else .0)
		var tip:=p+UP*_rng.randf_range(.45,.68)
		if kind=="veg":tip=tip.lerp(p,.4)
		for j in 6:
			var d:=_dir(j*GOLDEN+i)
			var w:=d.cross(UP)*(.102 if kind=="veg" else .054)
			var stem:=p-UP*.128
			var mid:=p.lerp(tip,.61)+d*.101
			var leaf:=tip+d*_rng.randf_range(.13,.33)
			var c:=Color("cda950") if kind=="paddyg" else Color("709037").lerp(Color("a5c353"),_rng.randf())
			for v in [stem,mid-w,mid+w,mid+w,mid-w,leaf]:
				_put(tool,v,c,maxf(0.,v.y)*.135)
		if bloom:
			var center:=tip+UP*.15
			for v in [p,p+Vector3(.025,0,0),center]:
				_put(tool,v,Color("598330"),maxf(v.y,0.)*.135)
			for j in 6:
				var d:=_dir(j*TAU/6.)
				var w:=d.cross(UP)*.063
				var t:=center+d*.143+UP*.054
				for v in [center,t-w,t+w]:
					_put(tool,v,hue.lightened(_rng.randf_range(.01,.19)),.11)
	return _finish(tool,1)

func rows(source:Dictionary):
	for key in source:
		var points:=PackedVector3Array()
		for pos in source[key]:
			points.append(Vector3(pos[0],pos[1],pos[2]))
		var mesh:=_crop_group(key)
		for tile in _tiles(points,35.).values():
			_batches("Plants",tile,[mesh],[111.])
