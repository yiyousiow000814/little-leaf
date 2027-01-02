extends "res://terrain/stream_quality.gd"
## Open country. The owning world provides the camera, terrain and daylight.
## All positions are absolute Godot metres. Read only the pages around the eye.
const ROOT := "res://terrain/crossings/"
const WARNING := 6.0
const TRAVEL := 3.1
var index: Dictionary
var library: FileAccess
var pages: FileAccess
# In the lit world all country lights (including held sites) are owned by
# WorldLamps. Standalone crossings and daylight-only previews use this archive.
var world_owns_lamps := false
var legacy_boats = preload("res://terrain/boats/legacy.gd").new()
var world_owns_grid := false
const STREET_LIGHTS := ["lamp","lantern","gaslamp"]
var loaded := {}
var catalogue := {}
var material := StandardMaterial3D.new()
var stripe := StandardMaterial3D.new()
var lens := StandardMaterial3D.new()
var arms := {}
var requests := {}
var rotors := {}
var clock := 0.0
var last_eye := Vector3.INF
signal bell_changed(crossing_id: int, active: bool)


func _ready():
	index=JSON.parse_string(FileAccess.get_file_as_string(ROOT+"index.json"))
	library=FileAccess.open(ROOT+"library.bin",FileAccess.READ)
	pages=FileAccess.open(ROOT+"pages.bin",FileAccess.READ)
	material.vertex_color_use_as_albedo=true
	material.vertex_color_is_srgb=true
	material.cull_mode=BaseMaterial3D.CULL_DISABLED
	material.roughness=.88
	stripe.albedo_color=Color("d73727")
	lens.albedo_color=Color("ff4332")
	lens.emission_enabled=true
	lens.emission=Color("ff3522")
	lens.emission_energy_multiplier=3.


# The roadside prop library also contains a few orchard and avenue trees.
# Retain each baked variant's actual footprint, height and instance transforms.
const Trees = preload("res://look/grove_town.gd")
const WOODY := ["round","birch","redmaple","orange_t","pine","jpine","sakura","olive","acacia","bamboo_t","palm","banana"]
# The crossings layer's orange_t is a bearing citrus, unlike orange_t
# autumn foliage in the town survey. Keep the oranges and green canopy.
class Citrus extends "res://look/grove_town.gd":
	func _fruit(at: Vector3, _r: float, _stretch: float, _hue: Color, bend:=.027):
		super._fruit(at,.042,1.,Color("ffa342"),bend)

var citrus := Citrus.new()
var tree_models := Trees.new()
var tree_materials

func street_tree(kind: String, vertices: PackedVector3Array) -> ArrayMesh:
	var species := kind.trim_suffix("_1").trim_suffix("_2")
	if species not in WOODY:return null
	if not tree_materials:
		tree_materials = preload("res://wheat/crops.gd").new()
		add_child(tree_materials)
		tree_exiting.connect(Trees.Cards.release,CONNECT_ONE_SHOT)
	var radius := .1
	var top := .1
	for p in vertices:
		radius = maxf(radius,Vector2(p.x,p.z).length())
		top = maxf(top,p.y)
	var variant := int(kind.right(1)) if kind!=species else 0
	if species=="orange_t":return Trees.fit(citrus.model(tree_materials,"apple",variant,false),radius,top)
	if species=="jpine":species="windpine"
	return Trees.fit(tree_models.model(tree_materials,species,variant,false),radius,top)

const SHRUBS=["bush","shrub","hedge"]
var entries:Array=[]

func reserve_store(door:Vector2,center:Vector2):
	entries.append([door+(door-center).normalized()*2.75,center,door.distance_to(center)])

func clear_entry(p:Array)->bool:
	var pos:=Vector2(p[0],p[2])
	var r:float=1.52*p[4]
	for e in entries:
		if pos.distance_squared_to(e[1])>144.:continue
		if pos.distance_to(e[1])<e[2]+r:return false
		if pos.distance_to(Geometry2D.get_closest_point_to_segment(pos,e[0],e[1]))<r+.63:return false
	return true

func model(kind: String) -> ArrayMesh:
	if catalogue.has(kind):return catalogue[kind]
	if kind.get_slice("_",0) in SHRUBS:
		catalogue[kind]=preload("res://terrain/cover/shrub.gd").new().build(kind,material)
		return catalogue[kind]
	var record: Array=index.meshes[kind]
	library.seek(int(record[0]))
	var data:=library.get_buffer(int(record[1])).decompress(int(record[2]),FileAccess.COMPRESSION_DEFLATE)
	var n:=int(data.size()/39)
	var pos:=data.slice(0,36*n).to_vector3_array()
	var tree := street_tree(kind,pos)
	if tree:
		catalogue[kind]=tree
		return tree
	var colors:=PackedColorArray()
	var normals:=PackedVector3Array()
	colors.resize(n*3)
	normals.resize(n*3)
	for i in n:
		var v:=i*3
		var offset:=n*36+v
		var c:=Color8(data[offset],data[offset+1],data[offset+2])
		var normal:=(pos[v+2]-pos[v]).cross(pos[v+1]-pos[v]).normalized()
		for j in 3:
			colors[v+j]=c
			normals[v+j]=normal
	var arrays:=[]
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX]=pos
	arrays[Mesh.ARRAY_COLOR]=colors
	arrays[Mesh.ARRAY_NORMAL]=normals
	var mesh:=ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
	mesh.surface_set_material(0,material)
	catalogue[kind]=mesh
	return mesh


func _barrier(node: Node3D, row: Array):
	var id:=int(row[0])
	arms[id]=[]
	for gate in row[1]:
		var foot:=Node3D.new()
		node.add_child(foot)
		foot.position=Vector3(gate[0],gate[2],gate[1])
		foot.rotation.y=-gate[3]
		var arm:=Node3D.new()
		foot.add_child(arm)
		arm.position=Vector3(.436,1.,.295)
		var count:=ceili(gate[4]/.48)
		var bar:=BoxMesh.new()
		bar.size=Vector3(gate[4]/count,.124,.087)
		var ivory:=StandardMaterial3D.new()
		ivory.albedo_color=Color("fff1d8")
		for i in count:
			var slat:=MeshInstance3D.new()
			slat.mesh=bar
			slat.position.x=(i+.5)*bar.size.x
			slat.material_override=stripe if i%2==0 else ivory
			arm.add_child(slat)
		var pair:=[]
		for side in [-1,1]:
			var beam:=MeshInstance3D.new()
			beam.mesh=SphereMesh.new()
			beam.mesh.radius=.112
			beam.mesh.height=.224
			beam.mesh.radial_segments=12
			beam.mesh.rings=5
			beam.scale.z=.31
			beam.position=Vector3(.204*side,1.965,.234)
			beam.material_override=lens
			foot.add_child(beam)
			pair.append(beam)
		arms[id].append([arm,pair])
	animate(id)


# Nanmai's grader cut a working apron below the original field level.
# Keep the implements on that slab, clear of the central double doors.
# Coordinates here identify only the two legacy prop records on this page.
func seat_shed_equipment(data: Dictionary):
	var buildings=get_node_or_null("../outland")
	if not buildings or not buildings.anchors.has("13642"):return
	var row:Array=buildings.anchors["13642"]
	var origin:=Vector3(row[0],row[1],row[2])
	var across:=Vector3(cos(row[5]),0.,sin(row[5]))
	var into:=Vector3(across.z,0.,-across.x)
	# Slab is 11 mm below the sill. Tyres and bale extend 23 / 12 mm
	# below their authored pivots, so seat both a few mm into the slab.
	for p in data.get("tiller",[]):
		if p[0]!=5397.97 or p[2]!=8603.27:continue
		var at:=origin+across*2.14-into*2.04
		p[0]=at.x
		p[1]=at.y+.008
		p[2]=at.z
		p[3]=atan2(into.z,into.x)
	for p in data.get("hay",[]):
		if p[0]!=5396.57 or p[2]!=8597.71:continue
		var at:=origin-across*2.13-into*1.32
		p[0]=at.x
		p[1]=at.y-.003
		p[2]=at.z

func read_page(name: String, far: bool) -> Node3D:
	var page:=Node3D.new()
	add_child(page)
	var span: Array=index.pages[name]
	pages.seek(int(span[0]))
	var data: Dictionary=JSON.parse_string(pages.get_buffer(int(span[1])).get_string_from_utf8())
	if legacy_boats.rural.has(name):legacy_boats.retire_page(name,data)
	if name=="17_47":preload("res://terrain/boats/cape.gd").equipment(data)
	if name=="35_17":preload("res://terrain/power/dam/main.gd").remove_legacy(data)
	data.erase("solarrow")
	preload("res://terrain/trainbridges/rescue.gd").equipment(data)
	preload("res://terrain/power/solar/parking.gd").level(name,data,page if not far else null)
	if name=="25_56":preload("res://terrain/places/park48.gd").retire(data)
	if name=="21_33":seat_shed_equipment(data)
	if name=="16_45" and not far:preload("res://terrain/cape/yard_gate.gd").mount(page,data,model("bgate"))
	if name in ["19_30","32_32"]:preload("res://terrain/places/rail_fixtures.gd").rural(name,data)
	if name=="45_15" and data.has("cbay"):
		# The old parking bay sits across the new 2505 tunnel mouth.
		for bay in data.cbay:
			if Vector2(bay[0],bay[2]).distance_to(Vector2(11585.57,4023.33))<.03:
				data.cbay.erase(bay)
				break
	var ids:=[]
	for k in data:
		if world_owns_lamps and k in STREET_LIGHTS:continue
		if world_owns_grid and (k in ["mast","turbine","turbase"] or k.begins_with("footing_") or k.begins_with("wire_")):continue
		if index.landmarks.has(k)!=far:continue
		var list: Array=data[k]
		if k=="solcan" and not list.is_empty():
			preload("res://terrain/power/solar/parking.gd").place(page,model(k),list)
			continue
		if k.get_slice("_",0) in SHRUBS and not entries.is_empty():
			list=list.filter(clear_entry)
			if list.is_empty():continue
		var multi:=MultiMesh.new()
		multi.transform_format=MultiMesh.TRANSFORM_3D
		multi.mesh=model(k)
		multi.instance_count=list.size()
		for i in list.size():
			var p: Array=list[i]
			var basis:=Basis(Vector3.UP,-p[3])
			if p.size()>5:basis=Basis(Quaternion(Vector3.UP,Vector3(-p[5],1.,-p[6]).normalized()))*basis
			var transform3:=Transform3D(basis.scaled(Vector3.ONE*p[4]),Vector3(p[0],p[1],p[2]))
			multi.set_instance_transform(i,transform3)
			if k=="bollard" and name=="19_30":
				preload("res://terrain/places/rail_fixtures.gd").post_contact(page,transform3,multi.mesh)
			if k=="turbine":
				var wheel:=MeshInstance3D.new()
				page.add_child(wheel)
				wheel.mesh=model("rotor")
				wheel.transform=transform3.translated_local(Vector3(3.8,53.6,0.))
				rotors[wheel]=[wheel.basis,fposmod(p[0]*.018+p[2]*.013,TAU)]
		var batch:=MultiMeshInstance3D.new()
		batch.multimesh=multi
		if k.begins_with("wire_"):batch.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		page.add_child(batch)
		if index.barriers.has(k):
			_barrier(page,index.barriers[k])
			ids.append(int(index.barriers[k][0]))
	page.set_meta("gate_ids",ids)
	return page


func _quality_changed(keys: Array):
	last_eye=Vector3.INF
	super(keys)

func _stream(eye: Vector3):
	if eye.distance_squared_to(last_eye)<24.:return
	last_eye=eye
	var active:={}
	var col:=floori(eye.x/256.)
	var row:=floori(eye.z/256.)
	# Custom high detail + short horizon must keep the base under active details.
	var near_load := 485. * scenery_scale
	var near_keep := near_load + 42. * scenery_scale
	var far_load := maxf(970. * horizon_scale, near_load)
	var far_keep := maxf((970. + 42.) * horizon_scale, near_keep)
	var radius := ceili(far_keep / 256.)
	for y in range(row-radius,row+radius+1):
		for x in range(col-radius,col+radius+1):
			var key:="%d_%d"%[x,y]
			if not index.pages.has(key):continue
			var distance:=Vector2(x*256.+128.-eye.x,y*256.+128.-eye.z).length()
			for far in [true,false]:
				var tag:=key+("f" if far else "n")
				var extent := near_keep if loaded.has(tag) else near_load
				if far:
					extent = far_keep if loaded.has(tag) else far_load
				if distance > extent:continue
				active[tag]=true
				if not loaded.has(tag):loaded[tag]=read_page(key,far)
	for tag in loaded.keys():
		if not active.has(tag):
			for id in loaded[tag].get_meta("gate_ids"):arms.erase(id)
			for wheel in rotors.keys():
				if wheel.get_parent()==loaded[tag]:rotors.erase(wheel)
			loaded[tag].queue_free()
			loaded.erase(tag)
	# Mesh instances hold the models they still need independently.
	if catalogue.size()>180:catalogue.clear()


func closure(id: int) -> float:
	if not requests.has(id):return 0.
	var t: Array=requests[id]
	var u:=clampf((clock-float(t[0]))/TRAVEL,0.,1.)
	return lerpf(t[1],t[2],smoothstep(0.,1.,u))


func set_train_approaching(id: int, approaching: bool):
	# Do not invent a service schedule. Caller owns the route and the train.
	if requests.has(id) and (requests[id][2]>0.)==approaching:return
	if not requests.has(id) and not approaching:return
	var progress:=closure(id)
	requests[id]=[clock+(WARNING if approaching else 0.),progress,1. if approaching else 0.]
	bell_changed.emit(id,approaching)
	if arms.has(id):animate(id)


func animate(id: int):
	var amount:=closure(id)
	var flash: bool=requests.has(id) and requests[id][2]>0.
	for gate in arms[id]:
		gate[0].rotation.z=1.484*(1.-amount)
		for i in 2:gate[1][i].visible=flash and i==floori(clock*2.5)%2


func _process(delta: float):
	clock+=delta
	for wheel in rotors:
		var rotor: Array=rotors[wheel]
		wheel.basis=rotor[0]*Basis(Vector3.RIGHT,clock*.76+rotor[1])
	for id in requests.keys():
		if arms.has(id):animate(id)
		if requests[id][2]==0. and clock>=requests[id][0]+TRAVEL:requests.erase(id)
