extends Node
## The only place in the game that decides how heavy the picture is.
## Autoload name: Quality. "High" returns every distance and size unchanged,
## so moving a scene onto this file must not alter its picture at High.
## Colours, light, sky, fog and exposure are never touched here.

signal changed(keys: Array)

const TABLE := "res://quality/levels.json"
const STORE := "user://little_leaf_settings.cfg"
const SECTION := "graphics"
const FALLBACK := "medium"
const GROUPS := ["quality_range", "quality_sun", "quality_lamp", "quality_scatter"]

var table: Dictionary
var level := {}
## Set by the settings owner, so audio and graphics share one save.
## Without it (review scenes) this file writes its own section and keeps the rest.
var writer := Callable()
var _screens := {}
var _airs := {}


func _init() -> void:
	table = JSON.parse_string(FileAccess.get_file_as_string(TABLE))
	level = _preset_levels(FALLBACK)


func _ready() -> void:
	var cfg := ConfigFile.new()
	if cfg.load(STORE) == OK and cfg.has_section(SECTION):
		load_from(cfg)
	else:
		use_preset(first_guess(), false)
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--quality="):
			use_preset(arg.get_slice("=", 1), false)
		elif arg.begins_with("--ground="):
			for kind in ["plants", "scenery"]:
				choose(kind, arg.get_slice("=", 1).to_int(), false)


# ---- Choosing -------------------------------------------------------------

func _preset_levels(id: String) -> Dictionary:
	var out := {}
	for key in table.settings:
		out[key] = int(table.presets[id][key])
	return out


func preset() -> String:
	for id in table.presets.order:
		var same := true
		for key in table.settings:
			# A hidden row must not turn a preset into "custom".
			if supported(key) and level[key] != int(table.presets[id][key]):
				same = false
				break
		if same:
			return id
	return "custom"


func use_preset(id: String, keep := true) -> void:
	if not id in table.presets.order:
		push_warning("Unknown quality preset: " + id)
		return
	_replace(_preset_levels(id), keep)


func choose(key: String, index: int, keep := true) -> void:
	var next := level.duplicate()
	next[key] = clampi(index, 0, table.settings[key].options.size() - 1)
	_replace(next, keep)


func _replace(next: Dictionary, keep: bool) -> void:
	var keys := []
	for key in next:
		if next[key] != level[key]:
			keys.append(key)
	level = next
	apply()
	if not keys.is_empty():
		changed.emit(keys)
	if keep:
		save()


## A cautious start. The renderer does not report the graphics card type in
## Compatibility, so an unknown card starts at Medium.
func first_guess() -> String:
	if OS.has_feature("mobile") or OS.has_feature("web_android") or OS.has_feature("web_ios"):
		return "low"
	if RenderingServer.get_video_adapter_type() == RenderingDevice.DEVICE_TYPE_DISCRETE_GPU:
		return "high"
	return FALLBACK


func forward() -> bool:
	return RenderingServer.get_current_rendering_method() == "forward_plus"


## Rows the running renderer cannot honour are hidden, not greyed out.
func supported(key: String) -> bool:
	if key == "corners":
		return RenderingServer.get_current_rendering_method() != "mobile"
	return true


# ---- Saving ---------------------------------------------------------------

func load_from(cfg: ConfigFile) -> void:
	var next := _preset_levels(FALLBACK)
	var id = cfg.get_value(SECTION, "preset", "custom")
	if id is String and id in table.presets.order:
		# A named preset follows later changes to the table.
		next = _preset_levels(id)
	else:
		for key in next:
			var stored = cfg.get_value(SECTION, key, next[key])
			if stored is int and stored >= 0 and stored < table.settings[key].options.size():
				next[key] = stored
	_replace(next, false)


func store_to(cfg: ConfigFile) -> void:
	cfg.set_value(SECTION, "version", int(table.version))
	cfg.set_value(SECTION, "preset", preset())
	for key in level:
		cfg.set_value(SECTION, key, level[key])


func save() -> void:
	if writer.is_valid():
		writer.call()
		return
	if OS.has_feature("web"):
		return
	var cfg := ConfigFile.new()
	var err := cfg.load(STORE)
	if err != OK and err != ERR_FILE_NOT_FOUND:
		push_warning("Settings could not be read; graphics choice not saved")
		return
	store_to(cfg)
	if cfg.save(STORE) != OK:
		push_warning("Graphics choice could not be saved")


# ---- What scenes ask for --------------------------------------------------

func number(key: String, field: String) -> Variant:
	return table.settings[key][field][level[key]]


## Metres at High in, metres for the current choice out.
## kind: "scenery", "plants" or "horizon".
func reach(kind: String, metres: float) -> float:
	return metres * float(number(kind, "reach"))


## Share of grass, rain, lamps or passers-by to show. 1.0 at High.
func amount(kind: String) -> float:
	return float(number(kind, "amount"))


## Longest side for a colour texture. Never pass height or collision data.
func fit_texture(image: Image) -> Image:
	var limit := int(number("textures", "longest"))
	var longest := maxi(image.get_width(), image.get_height())
	if longest <= limit:
		return image
	if image.is_compressed():
		push_warning("Resize compressed textures when they are baked, not here")
		return image
	var small: Image = image.duplicate()
	var ratio := float(limit) / longest
	small.resize(maxi(1, roundi(image.get_width() * ratio)), maxi(1, roundi(image.get_height() * ratio)), Image.INTERPOLATE_LANCZOS)
	if image.has_mipmaps():
		small.generate_mipmaps()
	return small


# ---- What scenes hand over ------------------------------------------------
# Give High values once. They are applied now and again after every change.

## Near and far models must be given the same metre at the join.
func distance(node: GeometryInstance3D, kind: String, begin: float, end: float, margin := 0.) -> void:
	node.set_meta("quality_range", [kind, begin, end, margin])
	node.add_to_group("quality_range")
	_range(node)


func sun(light: DirectionalLight3D, metres: float) -> void:
	if not light.has_meta("sun_splits"):
		light.set_meta("sun_splits", [light.directional_shadow_mode, light.directional_shadow_split_1])
	light.set_meta("quality_sun", metres)
	light.add_to_group("quality_sun")
	_sun(light)


## main: the one light of a room or street that keeps its shadow at Medium.
func lamp(light: Light3D, casts: bool, main := false) -> void:
	light.set_meta("quality_lamp", [casts, main])
	light.add_to_group("quality_lamp")
	_lamp(light)


## Two distance levels partition the same ordered set of trees. No random
## thinning here. The corresponding node owns the matrices in each prefix.
static func partition_lod(middle: MultiMeshInstance3D, close: MultiMeshInstance3D, boundary: int) -> void:
	var count := middle.multimesh.instance_count
	assert(boundary >= 0 and boundary <= count)
	assert(close != null or boundary == count)
	middle.multimesh.visible_instance_count = boundary
	middle.visible = boundary > 0
	if close:
		assert(close.multimesh.instance_count == count)
		close.multimesh.visible_instance_count = count - boundary
		close.visible = boundary < count


## Grass, flowers and rain only. Trees, crops in rows, fences and anything a
## player can touch stay complete. Do not use visible_instance_count yourself.
func scatter(node: MultiMeshInstance3D, kind := "plants") -> void:
	if not node.has_meta("quality_scatter") and not node.get_meta("quality_random", false):
		_shuffle(node.multimesh)
	node.set_meta("quality_scatter", kind)
	node.add_to_group("quality_scatter")
	_scatter(node)


## The game view. Small views (icons, reflections) are not handed over.
func screen(view: Viewport) -> void:
	_screens[view.get_instance_id()] = weakref(view)
	_engine()
	_screen(view)


## Say what this air wants at this hour; the player's choice decides the rest.
func air(env: Environment, bloom: bool, corners: bool, mirror := false) -> void:
	_airs[env.get_instance_id()] = [weakref(env), bloom, corners, mirror]
	_air(env, bloom, corners, mirror)


# ---- Applying -------------------------------------------------------------

func apply() -> void:
	if not _screens.is_empty():
		_engine()
	if is_inside_tree():
		for group in GROUPS:
			for node in get_tree().get_nodes_in_group(group):
				match group:
					"quality_range": _range(node)
					"quality_sun": _sun(node)
					"quality_lamp": _lamp(node)
					"quality_scatter": _scatter(node)
	for id in _screens.keys():
		var view = _screens[id].get_ref()
		if view: _screen(view)
		else: _screens.erase(id)
	for id in _airs.keys():
		var row: Array = _airs[id]
		var env = row[0].get_ref()
		if env: _air(env, row[1], row[2], row[3])
		else: _airs.erase(id)


## Engine-wide values. Left alone until a 3D scene hands over its view, so the
## 2D café and its small icon views keep the picture they have.
func _engine() -> void:
	RenderingServer.directional_shadow_atlas_set_size(int(number("shadows", "atlas")), true)
	RenderingServer.directional_soft_shadow_filter_set_quality(int(number("shadows", "soft")))
	RenderingServer.positional_soft_shadow_filter_set_quality(int(number("shadows", "soft")))
	if forward():
		RenderingServer.environment_set_ssao_quality(int(number("corners", "samples")), bool(number("corners", "half")), .5, 2, 50., 300.)


func _range(node: GeometryInstance3D) -> void:
	var row: Array = node.get_meta("quality_range")
	node.visibility_range_begin = reach(row[0], row[1])
	node.visibility_range_end = reach(row[0], row[2])
	node.visibility_range_end_margin = row[3]


func _sun(light: DirectionalLight3D) -> void:
	light.shadow_enabled = true
	if light.has_meta("sun_splits"):
		var initial = light.get_meta("sun_splits")
		var compact := int(number("shadows","cascades")) == 2
		light.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS if compact else initial[0]
		light.directional_shadow_split_1 = .18 if compact else initial[1]
	light.directional_shadow_max_distance = float(light.get_meta("quality_sun")) * float(number("shadows", "reach"))


func _lamp(light: Light3D) -> void:
	var row: Array = light.get_meta("quality_lamp")
	var allowed := int(number("shadows", "lamp_shadows"))
	light.shadow_enabled = row[0] and (allowed == 2 or (allowed == 1 and row[1]))


func _scatter(node: MultiMeshInstance3D) -> void:
	var share := amount(node.get_meta("quality_scatter")) * float(node.get_meta("quality_density", 1.0))
	node.multimesh.visible_instance_count = -1 if share >= 1. else ceili(node.multimesh.instance_count * share)


## Rows are stored corner to corner. Without this, fewer blades would clear
## one side of a field instead of thinning all of it. Same order every time.
func _shuffle(mm: MultiMesh) -> void:
	var count := mm.instance_count
	if count < 2:
		return
	var old := mm.buffer
	if old.is_empty():
		return # The headless renderer keeps no buffer.
	var stride := old.size() / count
	var order := range(count)
	var rng := RandomNumberGenerator.new()
	rng.seed = 740
	for i in range(count - 1, 0, -1):
		var j := rng.randi_range(0, i)
		var swap = order[i]
		order[i] = order[j]
		order[j] = swap
	var fresh := PackedFloat32Array()
	for i in order:
		fresh.append_array(old.slice(i * stride, (i + 1) * stride))
	mm.buffer = fresh


func release(view: Viewport) -> void:
	_screens.erase(view.get_instance_id())


func _screen(view: Viewport) -> void:
	var scale := float(number("resolution", "scale"))
	view.scaling_3d_scale = scale
	view.scaling_3d_mode = Viewport.SCALING_3D_MODE_FSR if forward() and scale < 1. else Viewport.SCALING_3D_MODE_BILINEAR
	view.use_taa = forward() and scale >= 1. and bool(number("smoothing", "temporal"))
	view.msaa_3d = int(number("smoothing", "msaa"))
	view.mesh_lod_threshold = float(number("scenery", "mesh_error"))
	view.anisotropic_filtering_level = int(number("textures", "anisotropy"))
	view.positional_shadow_atlas_size = int(number("shadows", "lamp_atlas"))


func _air(env: Environment, bloom: bool, corners: bool, mirror: bool) -> void:
	env.glow_enabled = bloom and bool(number("bloom", "on"))
	env.ssao_enabled = corners and bool(number("corners", "on")) and supported("corners")
	var steps := int(number("water", "screen_steps"))
	env.ssr_enabled = mirror and steps > 0 and forward()
	if steps > 0:
		env.ssr_max_steps = steps
