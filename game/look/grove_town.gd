extends "res://town/spring_grove.gd"
## The trees of every other town with the same leaf cards as grove.gd.
## Conifers, palms and bamboo have no round boughs and stay as they are.
const Cards = preload("res://look/grove.gd")
var boughs: Array = []
var recording := false

func _crown(at: Vector3, size: float, depth: float, _a: float, seed_value: float, tier: float):
	if recording:
		boughs.append([at,size,depth,seed_value,tier])
	else:
		super._crown(at,size,depth,_a,seed_value,tier)

func _cherry_cloud(at: Vector3, a: float, r: float, tier: float):
	boughs.append([at,r*1.12,.86,a,tier])

func model(crops, kind: String, variant: int, far: bool) -> ArrayMesh:
	var tint := "round" if kind=="sakura" and month!=4 else kind
	if not Cards.TINTS.has(tint): return super.model(crops,kind,variant,far)
	var key := "cards.%s.%s.%s.%s"%[kind,tint,variant,far]
	if not _cache.has(key):
		boughs = []
		recording = true
		var mesh := super.model(crops,kind,variant,far)
		recording = false
		_cache[key] = Cards.dress(mesh,boughs,tint,variant,far)
	return _cache[key]

# The riverside trunks are part of a baked mesh. Keep those exact branches
# and build spatially batched fans rooted at their surveyed tips.
static func river(host: Node3D, tips: Array):
	var tiles := {}
	for item in tips:
		var p := Vector3(item[0],item[1],item[2])
		var cell := Vector2i(floori(p.x/60.),floori(p.z/60.))
		if not tiles.has(cell):tiles[cell]=[]
		tiles[cell].append([p,item[3],.79,hash(p)%1000,.6,item[4]])
	for cell in tiles:
		for lod in 2:
			var part := MeshInstance3D.new()
			part.mesh = Cards.dress(ArrayMesh.new(),tiles[cell],"redmaple",hash(cell),lod==1)
			part.visibility_range_begin=164. if lod else 0.
			part.visibility_range_end=0. if lod else 164.
			part.extra_cull_margin=2.5
			part.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED
			host.add_child(part)
