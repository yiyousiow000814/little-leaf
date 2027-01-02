extends Node3D
## A12/A16 original whole-scene lifecycle. Both are in surveyed world coordinates.
## Ground/cell retirement is owned by the corresponding exact footprint adapters.
const GROUND_SCENE := "res://整平/麦丘村/整平.tscn"
const PAVEMENT_SCENE := "res://maiqiu_houses/street/pavement.tscn"
const STONE_SCRIPT := "res://terrain/places/mai_stone.gd"
const STONE_LEGACY_SCRIPT := "res://terrain/places/mai_stone_legacy.gd"
const HOUSE_SCENE := "res://maiqiu_houses/house_11090/house_11090.tscn"
const JOIN_SCENE := "res://maiqiu_houses/yard/yard_11090_join.tscn"
const LEGACY_YARD_SCENE := "res://maiqiu_houses/yard/yard_11090.tscn"
const GATE63_RAMP := "res://terrain/places/mai_gate63_ramp.gd"
const GATE63_SURFACE := "res://terrain/places/mai_surface.gdshader"
const GATE63_ORIGIN := Vector3(7060.0,0.0,8500.0)
const GRASS_SOURCE := "res://terrain/places/mai_batch2_grass.gd"
const MANUAL_EXCLUDED := [20, 21] # A15 automatic pairs; A12 v7 removes 42 and unlocks 59
const RETIRED_CELL_KINDS := [1, 2] # existing Wheat Hill yard/paving and props packets
var a12_scene: Node3D
var pavement_scene: Node3D
var _pair: Node3D
var _warm_pair: Node3D
var _warm_a12: Node3D
var _warm_pavement: Node3D
var _warm_ramp: Node3D
var install_checked := false
var install_valid := false # immutable after install_preflight, never tied to camera range
var runtime_fault := false
var preflight_ms := -1
var preflight_memory_delta := 0
var _failed := false
var _ground_pages := {} # only pages where the exact new cap was actually applied
var _bound_stone: Node3D
var _last_wet := NAN
var _lighting_valid := false
var _light_exposure := 0.0
var _light_aces := false
var _light_sky := Vector3.ZERO
var _light_sun := Vector3.ZERO
var _lit_join: Node3D

func _ready() -> void:
	set_process(false)

func is_ready() -> bool:
	return install_valid and is_instance_valid(_pair) and _pair.is_inside_tree() and is_instance_valid(a12_scene) and is_instance_valid(pavement_scene) and is_instance_valid(_warm_ramp) and _warm_ramp.get_parent()==_pair and _warm_ramp.is_inside_tree()

# This reproduces the existing places._stream predicate, after world.update_lod
# computed aerial_reach. We do not assign a new stream or per-model radius.
func wants_existing_cells(places, eye: Vector3) -> bool:
	var region: Array = places.districts.get("wheat", [])
	if region.is_empty():return false
	var air: float = places.flight_radius()
	var scenery_scale: float = places.scenery_scale
	var horizon_scale: float = places.horizon_scale
	# World quality callback may run before places refreshes its cached scales.
	var quality = places.get("quality")
	if is_instance_valid(quality):
		scenery_scale = quality.reach("scenery", 1.0)
		horizon_scale = quality.reach("horizon", 1.0)
	var skyline: float = 1700.0 * horizon_scale
	if not region[0].grow(maxf(skyline, air) + 180.0).has_point(Vector2(eye.x, eye.z)):
		return false
	var grace: float = places.HOUSE_GRACE * scenery_scale
	for i in range(region[1], region[2]):
		var cell: Array = places.cells[i]
		var kind: int = cell[1]
		if kind not in RETIRED_CELL_KINDS:continue
		var box: AABB = cell[0]
		var delta := eye - eye.clamp(box.position, box.end)
		var range_end: float = places.CELL_METRES[kind] * scenery_scale
		# Wheat is one of villages.NAMES in the existing places streamer.
		if kind == 1:range_end=maxf(range_end,790.0)
		if cell.size()>2 and cell[2]==17445738:range_end=maxf(skyline,air+120.0)
		if delta.length() <= range_end + (grace if places.active.has(i) else 0.0):
			return true
		if kind == 1 and air > 0.0 and Vector2(delta.x, delta.z).length() < air:
			return true
	return false

func _has_relevant(places, keys: Dictionary) -> bool:
	var region: Array = places.districts.get("wheat", [])
	if region.is_empty():return false
	for key in keys:
		if key >= region[1] and key < region[2] and places.cells[key][1] in RETIRED_CELL_KINDS:
			return true
	return false

# Before refresh_page can lower any authored terrain; this is synchronous.
func prepare(places, eye: Vector3) -> bool:
	if wants_existing_cells(places, eye) or not _ground_pages.is_empty():
		return _ensure_mounted()
	return is_ready()

# Actual places target dictionary guard also covers quality-driven direct focus.
# Call before wanted assignment, asynchronous decode or any old retirement.
func prepare_targets(places, targets: Dictionary) -> bool:
	if _has_relevant(places, targets) or not _ground_pages.is_empty():
		return _ensure_mounted()
	return is_ready()

func _fail(reason: String) -> bool:
	_failed = true
	push_error("Maiqiu batch2 did not mount: " + reason)
	return false

# Called once by places._ready, before the IO reader starts and before any
# entries / rooms owner tables are created. No camera or world LOD is forced.
func install_preflight(places) -> bool:
	if install_checked:return install_valid
	install_checked = true
	var started := Time.get_ticks_msec()
	var memory_before := OS.get_static_memory_usage()
	if not is_instance_valid(places) or not places.has_method("mai_batch2_sources_valid") or not places.call("mai_batch2_sources_valid"):
		return _fail("paving / A08 exact source preflight")
	if global_transform != Transform3D.IDENTITY:
		return _fail("world origin invariant")
	var gate63_material := _existing_gate63_material(places)
	if gate63_material==null:return _fail("gate63 exact original dirt-road material unavailable")
	if not _grass_source_ready():return _fail("exact authored grass eligibility source unavailable")
	var pages = get_parent().get("pages")
	if not pages is Dictionary or not pages.has("9_10.bin") or not pages.has("9_11.bin"):
		return _fail("required exact terrain lift pages unavailable")
	var terrain = get_parent().get("mai_batch2_terrain")
	if terrain == null or not terrain.load_data() or not terrain.is_valid():
		return _fail("terrain cap/grass source preflight")
	if not _preflight_a18():return _fail("A18 author 17 room / 1291 object preflight")
	if not _preflight_a15():return _fail("A15 exact home / join / legacy dependency preflight")
	if not _build_warm_pair(gate63_material):return false
	# A12/A16 pair is built exactly once, with no visible/process/physics activity
	# before its actual range activation. The installation snapshot is immutable.
	install_valid = true
	preflight_ms = Time.get_ticks_msec() - started
	preflight_memory_delta = OS.get_static_memory_usage() - memory_before
	print("MAI_BATCH2_INSTALL valid=true preflight_ms=",preflight_ms," static_memory_delta=",preflight_memory_delta)
	return true

func _preflight_a18() -> bool:
	var author: Script = load("res://rooms/place_rooms.gd")
	var checker: Script = load("res://rooms/check_rooms.gd")
	if author == null or checker == null or not author.can_instantiate() or not checker.can_instantiate():return false
	var expected: Dictionary = checker.get_script_constant_map().get("WANT", {})
	var at: Dictionary = author.get_script_constant_map().get("AT", {})
	if expected.size()!=3 or at.size()!=3:return false
	var total_rooms := 0
	var total_objects := 0
	for id in ["11051","11084","11082"]:
		if not expected.has(id) or not at.has(id):return false
		var scene: PackedScene = load("res://rooms/maiqiu_%s/inside_%s.tscn" % [id,id])
		if scene == null or not scene.can_instantiate():return false
		var home: Node3D = scene.instantiate()
		if home == null:return false
		var seen := {}
		var good := true
		for room in home.get_children():
			var room_id := String(room.name).get_slice("_",0)
			var count := 0
			var empty := 0
			for group in ["房壳","家具和物品","会动的"]:
				if not room.has_node(group):continue
				for object in room.get_node(group).get_children():
					count += 1
					for mesh in object.find_children("*","MeshInstance3D",true,false):
						if mesh.mesh == null or mesh.mesh.get_surface_count()==0:empty += 1
			if seen.has(room_id) or expected[id].get(room_id,-1)!=count or empty!=0 or room.get("light_l0")==null or room.get("light_l1")==null or room.get("floor_map")==null:
				good = false
			seen[room_id] = true
			total_rooms += 1
			total_objects += count
		if seen.size()!=expected[id].size():good = false
		home.free()
		if not good:return false
	return total_rooms==17 and total_objects==1291

func _preflight_a15() -> bool:
	for path in [STONE_SCRIPT,STONE_LEGACY_SCRIPT]:
		var script: Script = load(path)
		if script == null or not script.can_instantiate():return false
	for path in [HOUSE_SCENE,JOIN_SCENE,LEGACY_YARD_SCENE]:
		var scene: PackedScene = load(path)
		if scene == null or not scene.can_instantiate():return false
		if path==JOIN_SCENE and not _scene_has_light(scene):return false
	return ResourceLoader.exists("res://terrain/places/mai_turf.res")

# Check the actual PackedScene root script during the immutable preflight,
# without separately loading or instantiating the joined yard a second time.
func _scene_has_light(scene: PackedScene) -> bool:
	var state := scene.get_state()
	if state==null or state.get_node_count()==0:return false
	for i in state.get_node_property_count(0):
		if state.get_node_property_name(0,i)!=&"script":continue
		var script=state.get_node_property_value(0,i)
		if script is Script and script.can_instantiate():
			for method in script.get_script_method_list():
				if method.get("name")==&"set_light":return true
	return false

# Validate the shared source once on the main thread before any authored
# ownership can be published. The grass worker uses the same shared object.
# No separate data decode, worker/Node access or grass geometry lives here.
func _grass_source_ready() -> bool:
	var source: Script=load(GRASS_SOURCE)
	if source==null or not source.can_instantiate():return false
	for method in source.get_script_method_list():
		if method.get("name")==&"shared":return source.call("shared") is RefCounted
	return false

# Places reserves this exact slot before install_preflight. The original
# junctions.bin Foot@7010570 uses it; do not create or modify a material.
func _existing_gate63_material(places) -> Material:
	var materials=places.get("materials")
	var slot=places.get("mai_paving")
	if not materials is Array or not slot is int or slot<0 or slot>=materials.size():return null
	var material=materials[slot]
	if not material is ShaderMaterial or material.shader==null or material.shader.resource_path!=GATE63_SURFACE:return null
	return material

func _build_warm_pair(gate63_material: Material) -> bool:
	var ground: PackedScene = load(GROUND_SCENE)
	var paving: PackedScene = load(PAVEMENT_SCENE)
	if ground == null or paving == null or not ground.can_instantiate() or not paving.can_instantiate():
		return _fail("one original scene is unavailable")
	var a: Node3D = ground.instantiate()
	var b: Node3D = paving.instantiate()
	if a == null or b == null:
		if a:a.free()
		if b:b.free()
		return _fail("original scene instantiation")
	if a.transform != Transform3D.IDENTITY or b.transform != Transform3D.IDENTITY:
		a.free()
		b.free()
		return _fail("original scene transform changed")
	# Actual original _ready runs once in the disabled, invisible staging group.
	# There is no await/frame, and physics bodies must remain out of space.
	var pair := Node3D.new()
	pair.name = "MaiqiuAuthoredPair"
	pair.hide()
	pair.process_mode = Node.PROCESS_MODE_DISABLED
	pair.add_child(a)
	pair.add_child(b)
	# The author's localized patch is built once as a third child of the
	# disabled group. Dynamic load preserves the old fallback if the helper
	# or its author data is unavailable, before any old geometry is retired.
	var ramp_script: Script=load(GATE63_RAMP)
	if ramp_script==null or not ramp_script.can_instantiate():
		pair.free()
		return _fail("gate63 exact source helper unavailable")
	var builder=ramp_script.new()
	if builder==null or not builder.has_method("build"):
		pair.free()
		return _fail("gate63 exact source helper API unavailable")
	var ramp: Node3D=builder.call("build",gate63_material)
	if not is_instance_valid(ramp) or ramp.get_parent()!=null or ramp.name!=&"MaiqiuGate63Ramp" or ramp.transform!=Transform3D(Basis.IDENTITY,GATE63_ORIGIN):
		if is_instance_valid(ramp) and ramp.get_parent()==null:ramp.free()
		pair.free()
		return _fail("gate63 exact source construction or placement")
	var visual:=ramp.get_node_or_null("AuthoredRamp") as MeshInstance3D
	var ramp_body:=ramp.get_node_or_null("AuthoredRampCollision") as StaticBody3D
	var collision:=ramp.get_node_or_null("AuthoredRampCollision/ExactSourceFaces") as CollisionShape3D
	if visual==null or visual.mesh==null or visual.mesh.get_surface_count()!=1 or visual.mesh.surface_get_material(0)!=gate63_material or ramp_body==null or ramp_body.collision_layer!=8 or ramp_body.collision_mask!=0 or collision==null or not collision.shape is ConcavePolygonShape3D or not collision.shape.backface_collision:
		ramp.free()
		pair.free()
		return _fail("gate63 exact source material or collision")
	pair.add_child(ramp)
	add_child(pair)
	var gates = a.get("gates")
	var leaf_count := 0
	if gates is Dictionary:
		for id in gates:leaf_count += gates[id].leaves.size()
	var valid: bool = gates is Dictionary and gates.size()==53 and leaf_count==93 and a.has_method("near_gate") and a.has_method("set_open") and a.has_method("is_open") and a.has_method("set_light")
	# V7 removed the single #42 leaf entirely; #59 is the authored 90-degree manual gate.
	if valid:valid = not gates.has(42) and gates.has(59) and gates[59].leaves.size()==1 and is_equal_approx(rad_to_deg(gates[59].leaves[0][2]),-90.0)
	valid = valid and b.get_child_count()==58 and b.has_method("set_wet") and not b.find_children("*","CollisionShape3D",true,false).is_empty()
	for body in pair.find_children("*","PhysicsBody3D",true,false):
		if PhysicsServer3D.body_get_space(body.get_rid()).is_valid():valid = false
	remove_child(pair)
	if not valid:
		pair.queue_free()
		return _fail("disabled author gate/tile count, collision/API or physics-space preflight")
	_warm_pair = pair
	_warm_a12 = a
	_warm_pavement = b
	_warm_ramp = ramp
	return true

func _ensure_mounted() -> bool:
	if is_ready():return true
	if _failed or not install_valid or not is_instance_valid(_warm_pair):return false
	if not is_instance_valid(_warm_ramp) or _warm_ramp.get_parent()!=_warm_pair:
		runtime_fault=true
		return _fail("gate63 validated warm source is no longer present")
	# Reuse the one prevalidated source pair. No second instantiate/_ready.
	_pair = _warm_pair
	a12_scene = _warm_a12
	pavement_scene = _warm_pavement
	add_child(_pair)
	_pair.process_mode = Node.PROCESS_MODE_INHERIT
	_pair.show()
	_last_wet = NAN
	_lighting_valid=false
	_lit_join=null
	var entries = get_parent().get_node_or_null("entries")
	if entries!=null and (not entries.has_method("ensure_batch_entries_for_ready") or not entries.call("ensure_batch_entries_for_ready")):
		# This is still before prepare returns and before any newly retired data.
		runtime_fault = true
		_release_pair()
		return _fail("existing wheat entry reconciliation failed")
	set_process(true)
	_update_wet()
	_bind_current_stone()
	_update_lighting()
	return true

# A post-install actual entry rejection is not a safe reason to remove already
# visible replacement geometry above cached/retired owners. Hold and report to
# the native acceptance manager; do not continue treating this run as a pass.
func reject_entries(reason: String) -> void:
	if runtime_fault:return
	runtime_fault = true
	push_error("Maiqiu batch2 actual entry rejection; HOLD full-game acceptance: " + reason)

# Called only by the exact terrain adapter after a cap actually succeeds, or
# when a page reloads without that cap. No guesses about terrain bounds here.
func note_ground_page(index: int, replaced: bool) -> void:
	if replaced:
		if not is_ready():
			push_error("Maiqiu attempted retirement without mounted author pair")
			return
		_ground_pages[index] = true
	else:
		_ground_pages.erase(index)

func _current_wheat_root() -> Node3D:
	var entries = get_parent().get_node_or_null("entries")
	if entries == null:return null
	var row: Array = entries.active.get("wheat", [])
	if row.is_empty() or not is_instance_valid(row[0]):return null
	return row[0]

func _current_stone() -> Node3D:
	var wheat := _current_wheat_root()
	return wheat.get_node_or_null("Stone11090") if is_instance_valid(wheat) else null

func _valid_stone(stone: Node3D, upgraded: bool) -> bool:
	if not is_instance_valid(stone):return false
	var home: Node3D=stone.get("home")
	var yard: Node3D=stone.get("yard")
	if not is_instance_valid(home) or not is_instance_valid(yard):return false
	if home.scene_file_path!=HOUSE_SCENE:return false
	if yard.scene_file_path!=(JOIN_SCENE if upgraded else LEGACY_YARD_SCENE):return false
	if not upgraded:return true
	if not yard.has_method("set_light"):return false
	if stone.get("flattened_yard")==a12_scene:
		_bound_stone=stone
		return true
	if not stone.has_method("bind_flattened_yard") or not stone.call("bind_flattened_yard",a12_scene):return false
	_bound_stone=stone
	return true

# Shared entries owner calls this on its current wheat root; never add a second
# Stone11090. If the pair is not mounted/valid, use the exact old wrapper.
# Detach the old instance before adding the desired one and retain it on failure.
func ensure_stone(wheat_root: Node3D) -> bool:
	if not is_instance_valid(wheat_root) or not wheat_root.is_inside_tree():return false
	var upgraded := is_ready()
	var wanted_path := STONE_SCRIPT if upgraded else STONE_LEGACY_SCRIPT
	var old := wheat_root.get_node_or_null("Stone11090")
	if is_instance_valid(old) and old.get_script().resource_path==wanted_path and _valid_stone(old,upgraded):return true
	var script: Script = load(wanted_path)
	if script == null or not script.can_instantiate():return false
	if is_instance_valid(old):wheat_root.remove_child(old)
	var stone: Node3D = script.new()
	wheat_root.add_child(stone)
	if _valid_stone(stone,upgraded):
		if is_instance_valid(old):old.queue_free()
		return true
	wheat_root.remove_child(stone)
	stone.queue_free()
	if is_instance_valid(old):wheat_root.add_child(old)
	return false

func _bind_current_stone() -> void:
	var stone := _current_stone()
	if not is_instance_valid(stone):
		_bound_stone=null
		return
	# Shared entries performs the all-owners transition; do not silently replace
	# one live old Stone alone if that complete transition was rejected.
	if stone.get_script().resource_path!=STONE_SCRIPT:
		reject_entries("legacy Stone11090 present with mounted batch")
		return
	if _bound_stone==stone and stone.get("flattened_yard")==a12_scene:return
	if not _valid_stone(stone,true):reject_entries("Stone11090 did not bind authored A12")

# Actual active/target packets, not a new radius. A graded page may outlive
# the street stream, so retain the pair until its existing page release.
func finish(places, loaded: Dictionary) -> void:
	for index in _ground_pages.keys():
		if not loaded.has(index) or loaded[index] == null:_ground_pages.erase(index)
	if not is_ready():return
	var pending: bool = places.has_method("mai_batch2_has_pending") and places.call("mai_batch2_has_pending")
	if _has_relevant(places, places.wanted) or _has_relevant(places, places.active) or pending or not _ground_pages.is_empty() or is_instance_valid(_current_stone()):
		_bind_current_stone()
		return
	_release_pair()

func _release_pair() -> void:
	if is_instance_valid(_bound_stone):_bound_stone.set("flattened_yard",null)
	_bound_stone = null
	_lighting_valid=false
	_lit_join=null
	if is_instance_valid(_pair):
		# A newly streamed authored scene originally starts closed. Reset the
		# existing warm instance to that exact author state before detaching it.
		for id in a12_scene.gates:
			var gate = a12_scene.gates[id]
			if a12_scene.call("is_open",id) or absf(gate.t)>0.00001:a12_scene.call("set_open",id,false,0.0)
		_pair.hide()
		_pair.process_mode=Node.PROCESS_MODE_DISABLED
		remove_child(_pair)
	_pair = null
	a12_scene = null
	pavement_scene = null
	set_process(false)

func _exit_tree() -> void:
	# Detached nodes are not owned by the tree. Free only our own retained pair.
	if is_instance_valid(_warm_pair) and _warm_pair.get_parent()==null:_warm_pair.free()
	_warm_pair=null
	_warm_a12=null
	_warm_pavement=null
	_warm_ramp=null

func _process(_delta: float) -> void:
	if not is_ready():return
	_update_wet()
	_bind_current_stone()
	_update_lighting()

func _update_wet() -> void:
	var sky = get_parent().get("sky")
	if sky == null:return
	var wet: float = sky.rain
	if wet != _last_wet:
		_last_wet = wet
		pavement_scene.call("set_wet", wet)

# Author A12 and joined A15 now provide their own set_light methods. Pass
# the same four existing environment parameters as the houses; neither this
# adapter nor the shared house registry owns their separate materials.
func _update_lighting() -> void:
	if not is_ready():return
	var sky=get_parent().get("sky")
	if sky==null or sky.env==null:return
	var exposure: float=sky.env.tonemap_exposure
	var aces: bool=sky.env.tonemap_mode==Environment.TONE_MAPPER_ACES
	var fill: Vector3=sky.wheat_fill()
	var sun: Vector3=sky.wheat_sun()
	var changed: bool=not _lighting_valid or exposure!=_light_exposure or aces!=_light_aces or fill!=_light_sky or sun!=_light_sun
	if changed:
		a12_scene.call("set_light",exposure,aces,fill,sun)
		_light_exposure=exposure
		_light_aces=aces
		_light_sky=fill
		_light_sun=sun
		_lighting_valid=true
	var yard: Node3D
	if is_instance_valid(_bound_stone) and _bound_stone.is_inside_tree() and _bound_stone.get("flattened_yard")==a12_scene:
		var joined=_bound_stone.get("yard")
		if is_instance_valid(joined) and joined.scene_file_path==JOIN_SCENE:yard=joined
	if is_instance_valid(yard):
		if changed or not is_instance_valid(_lit_join) or _lit_join!=yard:
			yard.call("set_light",exposure,aces,fill,sun)
		_lit_join=yard
	else:
		_lit_join=null

# No key is assigned here. Root must connect this only to the approved action.
# Near_gate's original default 2.2m and the author's 0.9s are unmodified.
# If the nearest gate is excluded, do not seek a different gate beyond it.
func try_toggle_gate(player_pos: Vector3) -> bool:
	if not is_ready():return false
	var id: int = a12_scene.call("near_gate", player_pos)
	if id < 0 or id in MANUAL_EXCLUDED:return false
	a12_scene.call("set_open", id, not bool(a12_scene.call("is_open", id)), 0.9)
	return true
