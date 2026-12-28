extends "res://town/spring_grove.gd"
## The trees of every other town with the same leaf cards as grove.gd.
## Conifers, palms and bamboo have no round boughs and stay as they are.
const Cards = preload("res://look/grove.gd")
var boughs: Array = []

func _crown(at: Vector3, size: float, depth: float, _a: float, seed_value: float, tier: float):
	boughs.append([at,size,depth,seed_value,tier])

func _cherry_cloud(at: Vector3, a: float, r: float, tier: float):
	boughs.append([at,r*1.12,.86,a,tier])

func model(crops, kind: String, variant: int, far: bool) -> ArrayMesh:
	var tint := "round" if kind=="sakura" and month!=4 else kind
	if not Cards.TINTS.has(tint): return super.model(crops,kind,variant,far)
	var key := "cards.%s.%s.%s"%[tint,variant,far]
	if not _cache.has(key):
		boughs = []
		_cache[key] = Cards.dress(super.model(crops,kind,variant,far),boughs,tint,variant,far)
	return _cache[key]
