extends "res://town/spring_grove.gd"
## The trees of every other town with the same leaf cards as grove.gd.
## Conifers, palms and bamboo have no round boughs and stay as they are.
const Cards = preload("res://look/grove.gd")
var boughs: Array = []
var recording := false

# The giant trees keep the thick roots and elbow branches of the elf forest.
class Elder extends "res://town/elf_grove.gd":
	var tips := []
	func _crown(at: Vector3, size: float, depth: float, _a: float, seed_value: float, tier: float):
		tips.append([at,size,depth,seed_value,tier])

var elder := Elder.new()
const ALIASES := {"old":"round", "young":"round", "linden":"round", "willow":"round", "fruit":"apple", "bush":"round"}


func _crown(at: Vector3, size: float, depth: float, _a: float, seed_value: float, tier: float):
	if recording:
		boughs.append([at,size,depth,seed_value,tier])
	else:
		super._crown(at,size,depth,_a,seed_value,tier)

# #740 995fb006, 城外/房子/三间小车坊. The old tree survey predates
# the yards. Test trunk clearance at paving and the crown at the eaves.
const WORKSHOPS := [
	[20057, Vector2(11442.44,3678.80), Vector2(1.,.0096), [Rect2(-9,0,18,12)], [Rect2(-9.8,-20.8,19.6,20.78)]],
	[20058, Vector2(6966.34,1259.32), Vector2(-.2307,-.973), [Rect2(-9,0,18,12)], [Rect2(-9.8,-20.8,19.6,20.78)]],
	[13330, Vector2(14143.95,8797.27), Vector2(.9615,.2748), [Rect2(-8.4,0,16.8,12),Rect2(6,2.55,15.6,9.4)], [Rect2(-13.2,-15.8,39.6,15.78),Rect2(8.6,-.02,17.8,2.52)]]
]

# A stand is a 136 m square. Include the opposite corner and the longest yard.
static func near_workshop(x: float,z: float) -> bool:
	for site in WORKSHOPS:
		if Vector2(x,z).distance_squared_to(site[1]) < 240.*240.:return true
	return false

static func workshop(x: float,z: float,radius: float) -> int:
	var p := Vector2(x,z)
	for site in WORKSHOPS:
		var d: Vector2 = p-site[1]
		if d.length_squared()>1600.:continue
		var u: Vector2 = site[2]
		var local := Vector2(d.dot(u),d.dot(Vector2(u.y,-u.x)))
		for roof in site[3]:
			if roof.grow(.60 + radius*.81).has_point(local):return site[0]
		for apron in site[4]:
			if apron.grow(.65 + radius*.32).has_point(local):return site[0]
	return 0

# Resolve the season once per stand, before selecting any detail level.
static func spring_species(kind: String, position: Vector2, cherry: Rect2) -> String:
	if kind in ["orange_t","redmaple","ginkgo"] and cherry.has_point(position):
		return "round"
	return kind

func _cherry_cloud(at: Vector3, a: float, r: float, tier: float):
	boughs.append([at,r*1.12,.86,a,tier])

func model(crops, kind: String, variant: int, far: bool) -> ArrayMesh:
	if kind=="windleaf_adjacent":
		var original = preload("res://look/wild_stems.gd").CLOUD_SIGNAL_TREE
		return model(crops,"windleaf",posmod(hash(original),4),far)
	if kind=="windleaf_clear":
		return lifted_crown(model(crops,"windleaf",variant,far))
	kind = ALIASES.get(kind,kind)
	if kind=="pomegranate":
		return _orchard.model(crops,kind,variant,far)
	var tint := "canopy" if kind=="sakura" and month!=4 else kind
	if kind in ["date","palm","banana","fir","snowfir","sapling","bamboo_t"]:
		return super.model(crops,kind,variant,far)
	var key := "cards.%s.%s.%s.%s"%[kind,tint,variant,far]
	if not _cache.has(key):
		boughs = []
		recording = true
		var mesh: ArrayMesh
		if kind in ["ancient", "canopy"]:
			elder.tips = []
			mesh = elder.model(crops,kind,variant,far)
			boughs = elder.tips
		else:
			mesh = super.model(crops,kind,variant,far)
		recording = false
		var palette: Array = [] if Cards.TINTS.has(tint) else REGIONAL[tint].slice(1)
		_cache[key] = Cards.dress(mesh,boughs,tint,variant,far,palette)
	return _cache[key]

# Above the fork the branch spread and leaf size are unchanged. Grow
# only the stem beneath it, preserving the original bend and wind direction.
static func lifted_crown(original: ArrayMesh) -> ArrayMesh:
	var mesh:=ArrayMesh.new()
	var top:=0.
	for i in original.get_surface_count():
		var a:=original.surface_get_arrays(i)
		var pts:PackedVector3Array=a[Mesh.ARRAY_VERTEX]
		var corners=a[Mesh.ARRAY_CUSTOM0]
		for j in pts.size():
			var pad:=0. if corners==null else Vector2(corners[j*4],corners[j*4+1]).length()
			top=maxf(top,pts[j].y+pad)
	for i in original.get_surface_count():
		var a:=original.surface_get_arrays(i)
		var pts:PackedVector3Array=a[Mesh.ARRAY_VERTEX]
		for j in pts.size():
			pts[j].y+=smoothstep(0.,.85,pts[j].y)*top*(2.45/3.68)
		a[Mesh.ARRAY_VERTEX]=pts
		var fmt:=Mesh.ARRAY_CUSTOM_RGBA_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT if a[Mesh.ARRAY_CUSTOM0]!=null else 0
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a,[],{},fmt)
		mesh.surface_set_material(i,original.surface_get_material(i))
	return mesh

# Convert both sides of a town boundary to the same survey units.
static func fit(original: ArrayMesh, target_radius:=1., target_height:=1.) -> ArrayMesh:
	var unit := ArrayMesh.new()
	var radius := .01
	var height := .01
	var surfaces := []
	for i in original.get_surface_count():
		var a := original.surface_get_arrays(i)
		var points: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
		var corners = a[Mesh.ARRAY_CUSTOM0]
		for j in points.size():
			var p := points[j]
			var half := 0.
			if corners != null:
				half = Vector2(corners[4*j],corners[4*j+1]).length()
			radius = maxf(radius,Vector2(p.x,p.z).length()+half)
			height = maxf(height,p.y+half)
		surfaces.append(a)
	radius /= target_radius
	height /= target_height
	for i in surfaces.size():
		var a: Array = surfaces[i]
		var points: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
		var corners = a[Mesh.ARRAY_CUSTOM0]
		for j in points.size():
			var p := points[j]
			points[j] = Vector3(p.x/radius,p.y/height,p.z/radius)
			if corners != null:
				corners[j*4] /= radius
				corners[j*4+1] /= radius
		a[Mesh.ARRAY_VERTEX] = points
		a[Mesh.ARRAY_CUSTOM0] = corners
		var fmt := Mesh.ARRAY_CUSTOM_RGBA_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT if corners != null else 0
		unit.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a,[],{},fmt)
		unit.surface_set_material(i,original.surface_get_material(i))
	return unit


# The riverside trunks are part of a baked mesh. Keep those exact branches
# and build spatially batched fans rooted at their surveyed tips.
static func river(host: Node3D, tips: Array, streamed := false):
	var quality := preload("res://quality/access.gd").current()
	var tiles := {}
	for item in tips:
		var p := Vector3(item[0],item[1],item[2])
		var cell := Vector2i(floori(p.x/60.),floori(p.z/60.))
		if not tiles.has(cell):tiles[cell]=[]
		tiles[cell].append([p,item[3],.79,hash(p)%1000,.6,item[4]])
	for cell in tiles:
		for lod in (1 if streamed else 2):
			var part := MeshInstance3D.new()
			part.mesh = Cards.dress(ArrayMesh.new(),tiles[cell],"redmaple",hash(cell),lod==1)
			quality.distance(part,"scenery",164. if lod else 0.,0. if lod or streamed else 164.)
			part.extra_cull_margin=2.5
			part.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED
			host.add_child(part)
