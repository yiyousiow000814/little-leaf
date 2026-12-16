extends RefCounted
## Rig, role and palette selection are separate. All actions share the body and blend channels.
const SKINS := "res://assets/characters/skins/"
const SWATCH = preload("res://assets/characters/wardrobe/daybook/cloth.png")
const LIGHT = preload("res://assets/characters/wardrobe/daybook/light.png")
const GUEST = [&"rabbit_guest", &"fox_guest", &"bear_guest"]
const CLERK = [&"rabbit_cashier", &"fox_cashier", &"bear_cashier"]
const COLORS = ["9cbbbd", "c98e83", "d6b16b", "a9b78a", "b68b92"]
const OUTFITS = {
	&"fox_guest": ["fox_guest", "FoxRig", 1],
	&"rabbit_cashier": ["rabbit_cashier", "RabbitRig", 0],
	&"bear_guest": ["bear", "BearRig", 2],
	&"bear_cashier": ["bear", "BearRig", 2],
	&"rabbit_guest": ["rabbit_cashier", "RabbitRig", 0],
	&"fox_cashier": ["fox_guest", "FoxRig", 1],
}

static func resolve(shape: int, staff: bool, options: Dictionary) -> StringName:
	if shape < 0 or shape >= GUEST.size():
		return &""
	for slot in ["appearance","headwear","outfit","held_item"]:
		if options.has(slot):
			return &""
	if options.get("chef_hat",false) or options.get("tool","none")!="none" or options.get("payload","none")!="none":
		return &""
	var tone := COLORS.find(options.get("shirt",""))
	if staff and options.get("role")=="cashier" and tone==4:
		return CLERK[shape]
	if not staff and options.get("role")=="customer" and tone>=0 and tone<4:
		return GUEST[shape]
	return &""

var _members: Array[MeshInstance3D] = []
var _tones: Dictionary = {}
var _tone := -1

## Imported meshes share the same source material; the instance overrides are local to the actor.
## The authored texture pages also cover the collar strip on Fox, not just the Uniform mesh.
func make(key: StringName) -> Node3D:
	if not OUTFITS.has(key) or not _members.is_empty():
		return null
	var spec: Array = OUTFITS[key]
	var path: String = SKINS+spec[0]+"/body.glb"
	if not ResourceLoader.exists(path):
		return null
	var body := load(path) as PackedScene
	if not body:
		return null
	var actor := body.instantiate() as Node3D
	if not actor:
		return null
	if actor.has_node(spec[1]+"/Skeleton3D") and _prepare(actor,spec[2],key in CLERK):
		return actor
	_members.clear()
	_tones.clear()
	actor.free()
	return null

func _prepare(actor: Node3D, shape: int, staff: bool) -> bool:
	var source: StandardMaterial3D
	for part: MeshInstance3D in actor.find_children("*","MeshInstance3D",true,false):
		if not part.mesh or part.mesh.get_surface_count()!=1:
			return false
		var original := part.get_active_material(0) as StandardMaterial3D
		if not original or (source and original!=source):
			return false
		source=original
		_members.append(part)
	if not source or not source.emission_enabled or source.uv1_scale!=Vector3.ONE or source.uv1_offset!=Vector3.ZERO:
		return false
	for tone in [4] if staff else [0,1,2,3]:
		var cloth := source.duplicate() as StandardMaterial3D
		cloth.albedo_texture=SWATCH
		cloth.emission_texture=LIGHT
		cloth.uv1_scale=Vector3(1,1./16.,1)
		cloth.uv1_offset=Vector3(0,(shape*5+tone)/16.,0)
		_tones[tone]=cloth
	return wear(4 if staff else 0)

func wear(tone: int) -> bool:
	if not _tones.has(tone):
		return false
	if tone!=_tone:
		for part in _members:
			part.set_surface_override_material(0,_tones[tone])
		_tone=tone
	return true

func matches(shirt: String) -> bool:
	return _tone>=0 and COLORS[_tone]==shirt
