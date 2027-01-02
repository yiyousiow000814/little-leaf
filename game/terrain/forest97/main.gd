extends Node3D
## Country trees are stored once, in absolute (east, height, south) metres.
## Paging and detail selection are separate. LOD swaps reuse the instance buffer.
const DIR := "res://terrain/forest97/"
const Grove = preload("res://look/grove_town.gd")
const Crops = preload("res://wheat/crops.gd")
const Hues := {
	"round":"87ad49","pine":"568652","ancient":"58904e","lime":"a6ba4d",
	"orange_t":"e18d36","sakura":"ffc7d9","birch":"afc84e","redmaple":"d35a40",
	"palm":"77a644","ginkgo":"e5b02c","bamboo_t":"8caf49","acacia":"94ad63"
}

# The great trees use the district's own buttresses and bent limbs. Dress
# their branch tips with the same spring leaf cards as the rest of the woods.
class Ancient extends "res://town/elf_grove.gd":
	var tips := []

	func _crown(at: Vector3, size: float, depth: float, _a: float, seed_value: float, tier: float):
		tips.append([at,size,depth,seed_value,tier,Color("589047").lightened(.09*tier)])

	func forest_tree(crop, variant: int) -> ArrayMesh:
		tips = []
		var wood := model(crop,"ancient",variant,false)
		return Grove.Cards.dress(wood,tips,"ancient",variant,false,["589047"])


var data: FileAccess
var species: Array
var pages := {}
var canopy_edge := Rect2()
var cherry := Rect2()
var fringe_groups := {}
var active := {}
var models := {}
var span: int
var stride: int
var understory := {}
var soil: ShaderMaterial
var grass: ArrayMesh
var last := Vector3.INF
@onready var quality=get_node("/root/Quality")
var crown_near: float
var crown_mid: float
var horizon: float
var grass_start: float
var grass_keep: float
var grove := Grove.new()
const STATION_FIR = -1
var station_grove = preload("res://terrain/stations/spruce.gd").new()
var crops := Crops.new()


func _ready() -> void:
	add_child(crops)
	if get_parent().get("relief97"):
		soil = ShaderMaterial.new()
		soil.shader = preload("res://terrain/forest97/sprigs.gdshader")
		soil.set_shader_parameter("terrain",get_parent().relief97)
		grass = _grass()
	var index: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(DIR + "index.json"))
	species = index.species
	var places=get_parent().get_node_or_null("places")
	if places:
		canopy_edge=places.regions.get("canopy",Rect2())
		cherry=places.regions.get("cherry",Rect2())
	span = index.span
	stride = index.stride
	for page in index.pages:
		pages[int(page[0])] = page
	data = FileAccess.open(DIR + "canopy.bin", FileAccess.READ)
	if not data:
		push_error("Cannot open forest pages")
	quality.changed.connect(_quality_changed)
	_quality_changed(["plants"])


func _quality_changed(keys: Array) -> void:
	if not ("plants" in keys or "scenery" in keys or "horizon" in keys):return
	crown_near=quality.reach("scenery",176.)
	crown_mid=quality.reach("scenery",442.)
	horizon=quality.reach("horizon",1360.)
	# The nearest root can be half a page diagonal closer than the centre.
	# Scale the fade and the retention margin, not the size of a map page.
	var pad:=ceilf(span*sqrt(.5))+1.
	var fade:=Vector2(quality.reach("plants",53.),quality.reach("plants",73.))
	grass_start=pad+fade.y
	grass_keep=pad+quality.reach("plants",104.)
	if soil:soil.set_shader_parameter("grass_fade",fade)
	if last.is_finite():
		var eye:=last
		last=Vector3.INF
		focus(eye)


func _exit_tree() -> void:
	Grove.Cards.release()
	data = null


# Keep town foliage, wind, roots and branch structure on the close pass.
# Refit once per model to a unit crown; the survey controls radius and height.
func _near(kind: String, variant: int) -> ArrayMesh:
	var original: ArrayMesh = Ancient.new().forest_tree(crops,variant) if kind=="ancient" else grove.model(crops,kind,variant,false)
	return Grove.fit(original)


func _ring_point(i: int, n: int, r: float, h: float, seed: float) -> Vector3:
	var angle := i*TAU/n+seed
	var size := r*(.93+.089*sin(angle*3.+seed)+.046*cos(angle*5.-seed))
	return Vector3(cos(angle)*size,h,sin(angle)*size)


func _put(st: SurfaceTool, point: Vector3, color: Color, center: Vector3, flex: float) -> void:
	var n := point-center
	st.set_normal(Vector3(n.x,n.y*2.6,n.z).normalized())
	st.set_color(color)
	st.set_uv(Vector2(flex,1.))
	st.add_vertex(point)


# Rounded, shaded masses for mid distance, the fewest possible rings beyond.
func _spray(st: SurfaceTool, base: Vector3, wide: float, tall: float, tone: Color,
		seed_value: float, n: int, pointy: bool) -> void:
	var center := base+Vector3.UP*tall*(.19 if pointy else .43)
	var peak := base+Vector3(.072*wide,tall,.044*wide)
	for i in n:
		var a := center+_ring_point(i,n,wide,tall*.065*sin(i*7.),seed_value)
		var b := center+_ring_point((i+1)%n,n,wide,tall*.065*sin(((i+1)%n)*7.),seed_value)
		var crown: Array = [a,peak,b,b,base,a]
		if not pointy:
			var c := a.lerp(peak,.29)+Vector3.UP*tall*.27
			var d := b.lerp(peak,.29)+Vector3.UP*tall*.27
			var e := a.lerp(base,.36)-Vector3.UP*tall*.17
			var f := b.lerp(base,.36)-Vector3.UP*tall*.17
			crown = [c,peak,d,a,c,d,a,d,b,b,f,e,b,e,a,f,base,e]
		for v in crown:
			var t: float = (v.y-base.y)/tall
			_put(st,v,tone.darkened(.26-.43*t),center,.05)


func _distance_tree(kind: String, far: bool, variant: int) -> ArrayMesh:
	var st := crops._start()
	var tone := Color(Hues[kind])
	if Grove.Cards.TINTS.has(kind):
		var swatch: Array = Grove.Cards.TINTS[kind]
		tone = Color(swatch[1]).lerp(Color(swatch[2]),.42)
	elif Grove.TONES.has(kind):
		tone=Color(Grove.TONES[kind][2])
	var wood := Color("d1c4a9" if kind=="birch" else "836346")
	var palm := kind=="palm"
	var pine := kind=="pine"
	var bamboo := kind=="bamboo_t"
	var broad := kind=="acacia"
	var foot := .73 if palm else .58 if broad else .46 if kind=="ancient" else .20
	var center := Vector3.UP*(foot+.08)
	var top := center+Vector3.UP*.18
	for i in 4:
		var a := _ring_point(i,4,.093,-.12,0.)
		var b := _ring_point(i+1,4,.093,-.12,0.)
		for p in [a,top,b]:
			_put(st,p,wood,center,0.)
	var trunk:ArrayMesh
	if kind!="ancient": # 远处的樱花也走树叶那一支，以前会变白
		trunk=crops._finish(st,1)
		st=crops._start()
	if palm:
		for i in (6 if far else 13):
			var d := _ring_point(i,6 if far else 13,.96,.02+.096*cos(i*2.),.37)
			var mid := center+Vector3.UP*.17+d*.51
			var across := Vector3.UP.cross(d)*.15
			for p in [center,mid+across,mid,mid,mid+across,center+d,center,mid,mid-across,mid,center+d,mid-across]:
				_put(st,p,tone,center,.09)
	elif pine:
		var n := 2 if far else 4
		for j in n:
			var t := j/float(n-1)
			_spray(st,Vector3.UP*(.145+.48*t),1.-.52*t,.55-.175*t,tone.darkened(.16-.21*t),j*1.6,6 if far else 8,true)
	elif bamboo:
		for j in 4:
			var d := _ring_point(j,4,.42,.02,.71)
			_spray(st,d,.54,.9+.08*sin(j*7.),tone,j*2.,5,false)
	else:
		# Keep the same branch tips as the mesh simplifies. Only reduce
		# subdivisions and omit the smaller secondary lobes at the horizon.
		var turn := variant*1.83
		_spray(st,Vector3.UP*foot,.74,1.-foot,tone,1.31+turn,6 if far else 9,false)
		for j in (4 if far else 7):
			var t := .48+.41*sin(j*3.9+turn)
			var start := _ring_point(j*3,7,.57-.10*t,foot+t*.38*(1.-foot),turn+.38)
			_spray(st,start,.49-.06*t,(.54+.07*t)*(1.-foot),tone.darkened(.09-.14*t),2.4*j+turn,4 if far else 6,false)
	if trunk:
		Grove.finish_fronds(st,trunk)
		return trunk
	return crops._finish(st,1)


func _mesh(id: int, lod: int, variant: int) -> ArrayMesh:
	if id>=100:return preload("res://terrain/places/kasa_boughs.gd").model(models,id-100,lod,variant)
	var key := Vector3i(id,lod,variant)
	if not models.has(key):
		if id==STATION_FIR:
			models[key]=Grove.fit(station_grove.model(crops,"fir",variant,lod>0))
			return models[key]
		var kind: String = species[id]
		models[key] = _near(kind,variant) if lod==0 else _distance_tree(kind,lod==2,variant)
	return models[key]


# Continue the evergreen belt into the surrounding wild survey. The town
# already uses tall firs on three in four wild sites. Keep the original
# stems, clearance radius and understorey flags. Never touch planted rows.
var ring_roots:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://terrain/tunnels/ring_roots.json"))

func _fringe(key:int, groups:Array, floats:PackedFloat32Array) -> Array:
	var base=Vector2(key%stride,key/stride)*span
	if preload("res://terrain/places/kasa_boughs.gd").BOUNDS.grow(150.).intersects(Rect2(base,Vector2.ONE*span)):return preload("res://terrain/places/kasa_boughs.gd").fringe(self,key,groups,floats)
	var evergreen := canopy_edge.has_area() and canopy_edge.grow(525.).intersects(Rect2(base,Vector2.ONE*span))
	var bank:Array=ring_roots.get(str(key),[])
	var mouth:=key==14872 or not bank.is_empty()
	var removed:=0
	if not mouth and not evergreen and not cherry.intersects(Rect2(base,Vector2.ONE*span)):
		return [groups,floats]
	var station=evergreen and preload("res://terrain/stations/trim.gd").enabled()
	var batches={}
	var index=0
	var pine=species.find("pine")
	for group in groups:
		var kind=int(group[0])
		for j in int(group[1]):
			var row=floats.slice(index,index+16)
			index+=16
			# Roots in the two walls above the lower carriageways.
			if key==14872 and (Vector2(row[3],row[11]).distance_to(Vector2(3508.5,8462.))<.02 or Vector2(row[3],row[11]).distance_to(Vector2(3508.4,8457.6))<.02):
				removed+=16
				continue
			var removed_root:=false
			for entry in bank:
				if absf(row[3]-entry[0])<.01 and absf(row[11]-entry[2])<.01:
					if entry[1]<0.:removed_root=true
					else:row[7]=entry[1]
					break
			if removed_root:
				removed+=16
				continue
			var output=kind
			if Grove.spring_species(species[kind],Vector2(row[3],row[11]),cherry)!=species[kind]:
				output=species.find("round")
			if evergreen and species[kind] in ["lime","round","pine"]:
				var at=Vector2(row[3],row[11])
				var d=(at-canopy_edge.get_center()).abs()/(canopy_edge.size*.5)
				var radius=pow(pow(d.x,4.)+pow(d.y,4.),.25)
				var ripple=.12*sin(at.x*.017+at.y*.009)+.085*sin(at.y*.027-at.x*.011)+.035*cos(at.x*.061)
				var strength=1.-smoothstep(1.08,1.61,radius+ripple)
				var pick=posmod(hash(at),10000)*.0001
				var near_station=station and at.distance_to(Vector2(3986.,7842.))<172.+posmod(hash(at),37)
				if near_station:
					strength=1.
					pick*=.72
				if pick<strength*.78:
					output=STATION_FIR if near_station else pine
					row[5]=lerpf(row[5],15.+5.*(posmod(hash(Vector2(at.y,at.x)),1000)*.001),strength)
			if not batches.has(output):batches[output]=[PackedFloat32Array(),PackedFloat32Array()]
			batches[output][0 if group.size()>2 and j<int(group[2]) else 1].append_array(row)
	var revised=[]
	var data_out=PackedFloat32Array()
	for kind in batches:
		var batch=batches[kind]
		revised.append([kind,(batch[0].size()+batch[1].size())>>4,batch[0].size()>>4])
		data_out.append_array(batch[0])
		data_out.append_array(batch[1])
	assert(data_out.size()+removed==floats.size())
	fringe_groups[key]=revised
	return [revised,data_out]

func _load_page(key: int) -> Array:
	var page: Array = pages[key]
	data.seek(int(page[1]))
	var floats := data.get_buffer(int(page[2])).decompress(int(page[3]),FileAccess.COMPRESSION_DEFLATE).to_float32_array()
	var nodes := []
	var start := 0
	var blended=_fringe(key,page[4],floats)
	floats=blended[1]
	for group in blended[0]:
		var size := int(group[1])
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_colors = true
		mm.instance_count = size
		mm.buffer = floats.slice(start,start+16*size)
		start += 16*size
		var node := MultiMeshInstance3D.new()
		node.multimesh = mm
		node.extra_cull_margin = 2.
		nodes.append(node)
		add_child(node)
	assert(start==floats.size())
	return nodes


# One sparse under-canopy layer per near page. Keep the 16-float tree
# instance layout; only stems on eligible soil are at each group's front.
func _ground_spray(st: SurfaceTool, p: Vector3, color: Color, tip: float, sequence: float) -> void:
	st.set_normal(Vector3.UP)
	st.set_color(color)
	st.set_uv(Vector2(tip,sequence))
	st.add_vertex(p)


func _grass() -> ArrayMesh:
	var st := crops._start()
	st.set_material(soil)
	for k in 17:
		var base := _ring_point(k,17,.46+.38*cos(k*2.376),-.061,2.31*k)
		var sequence := (k+.5)/17.
		var tint := Color("7da34e").lerp(Color("bccf51"),.44+.36*sin(k*4.3))
		if k%5==0:
			tint = Color("569255")
		for i in (10 if k%5==0 else 13):
			var dir := Vector3.RIGHT.rotated(Vector3.UP,i*2.4+k*.37)
			var a := base+dir*(.017+.086*absf(sin(i*5.3)))
			var side := dir.cross(Vector3.UP)*(.012+.009*absf(cos(i*4.)))
			var reach := .207+.095*sin(i*3.783+k)
			var end := a+dir*(reach*.405)+Vector3.UP*(reach+.035)
			var mid := a.lerp(end,.54)+Vector3.UP*(reach*.24)
			if k%5==0:
				side *= 1.36
			for v in [a-side*.58,a+side*.58,mid-side,mid-side,a+side*.58,mid+side,mid-side,mid+side,end]:
				var t := clampf((v.y-a.y)/reach,0.,1.)
				_ground_spray(st,v,tint.darkened(.41-.52*t),t,sequence)
		if k%4==1:
			for i in 4:
				var stem := base+_ring_point(i,4,.07,.24+.064*cos(i*4.+k),k)
				for v in [Vector3(-.005,-.26,0),Vector3(.005,-.26,0),Vector3.UP*.02]:
					_ground_spray(st,stem+v,Color("628338"),1.,sequence)
				for j in 5:
					var ray := _ring_point(j,5,.023,.017,k)
					var side := ray.cross(Vector3.UP)*.65
					for v in [stem,stem+ray-side,stem+ray+side]:
						_ground_spray(st,v,Color("ffe4a1") if k<9 else Color("f5ddf1"),1.,sequence)
	return st.commit()


func _sprout(key: int,nodes: Array) -> void:
	if not soil or understory.has(key):
		return
	var roots := PackedFloat32Array()
	for i in nodes.size():
		var group: Array = fringe_groups.get(key,pages[key][4])[i]
		if group.size()<3 or int(group[2])==0:
			continue
		roots.append_array(nodes[i].multimesh.buffer.slice(0,16*int(group[2])))
	# A clump can be several metres from its tree. The understorey
	# samples the coarse DEM instead of the local tunnel cut.
	if key in [4635,4636,4891,4892,14872] or ring_roots.has(str(key)):
		var clean:=PackedFloat32Array()
		var routes=JSON.parse_string(FileAccess.get_file_as_string("res://terrain/tunnels/bore.json"))
		for j in range(0,roots.size(),16):
			var inside=false
			var pt=Vector2(roots[j+3],roots[j+11])
			for root in ring_roots.get(str(key),[]):
				if pt.distance_squared_to(Vector2(root[0],root[2]))<.01:
					inside=true
					break
			for sample in routes[24 if key==14872 else 27]:
				if pt.distance_squared_to(Vector2(sample[0],sample[1]))<225. and absf(roots[j+7]-sample[2])<9.:
					inside=true
					break
			if not inside:clean.append_array(roots.slice(j,j+16))
		roots=clean
	if roots.is_empty():
		return
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.mesh = grass
	mm.instance_count = roots.size()>>4
	mm.buffer = roots
	var sprout := MultiMeshInstance3D.new()
	sprout.multimesh = mm
	sprout.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	sprout.extra_cull_margin = 4.
	understory[key] = sprout
	add_child(sprout)
	quality.scatter(sprout)


func focus(eye: Vector3) -> void:
	if not data or eye.distance_squared_to(last)<49.:
		return
	last = eye
	var here := Vector2(eye.x,eye.z)
	var around := Vector2i((here/span).floor())
	var next := {}
	var flight=get_parent().get("aerial_reach")
	var farthest=maxf(horizon,flight if flight!=null else 0.)
	var rise:float=get_parent().aerial_height if flight!=null and flight>0. else 0.
	var radius:=ceili(farthest/span)
	for j in range(maxi(0,around.y-radius),around.y+radius+1):
		for i in range(maxi(0,around.x-radius),around.x+radius+1):
			var key := j*stride+i
			if not pages.has(key):
				continue
			var distance := here.distance_to(Vector2(i+.5,j+.5)*span)
			if distance>farthest:
				continue
			var range_3d:=Vector2(distance,rise).length()
			var level := 0 if range_3d<crown_near else 1 if range_3d<crown_mid else 2
			var nodes: Array = active[key] if active.has(key) else _load_page(key)
			next[key] = nodes
			if range_3d<grass_start: _sprout(key,nodes)
			for k in nodes.size():
				var node: MultiMeshInstance3D = nodes[k]
				var model := _mesh(int(fringe_groups.get(key,pages[key][4])[k][0]),level,key%3)
				if node.multimesh.mesh!=model:
					node.multimesh.mesh = model
					node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED if level==0 else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for key in active:
		if not next.has(key):
			for node in active[key]:
				node.queue_free()
	for key in understory.keys():
		if rise>grass_keep or not next.has(key) or here.distance_to(Vector2(int(key)%stride+.5,int(int(key)/stride)+.5)*span)>grass_keep:
			understory[key].queue_free()
			understory.erase(key)
	active = next
