extends Node2D
## Compiles authored actor shapes into ordered indexed parts. There are no
## drawable leaf nodes. The artist uses this target only while compiling a packet.

const HeadAtlas = preload("res://scripts/rendering/character_head_atlas.gd")
const Motion = preload("res://scripts/rendering/illustrated_motion.gd")
const Character = preload("res://scripts/rendering/directional_character_art.gd")
const Outline = preload("res://scripts/rendering/ordered_pocket_triangles.gd")
const Strokes = preload("res://scripts/rendering/retained_aa_strokes.gd")
const PoseShader = preload("res://shaders/packed_actor_pose.gdshader")
const TABLE_WIDTH := 1024
const MAX_ACTORS := 256
const ZOOM_TEMPLATES_PER_FRAME := 4
const MAX_TEMPLATES := 96
const MAX_TEMPLATE_DATA_BYTES := 8 * 1024 * 1024
const SEATED_ACTIONS := ["ordering", "waiting_meal", "waiting_drink"]
const STANDING_ACTIONS := ["walking", "idle", "standby", "carrying_to_pass", "carrying_plate", "carrying_drink", "carrying_dishes"]
const REGULAR_PAYLOADS := ["none", "plate", "drink", "dishes"]
const PAYLOAD_IDS := {"none": 0, "plate": 1, "drink": 2, "dishes": 3, "trash": 4}
enum Work { NONE, SWEEP, PAN, PAN_BODY, PAN_REACH }

enum Part {
	SHADOW, REAR_CASE, REAR_HANDLE, REAR_TRAY, REAR_CRUMBS, REAR_SHAFT, REAR_BRUSH, REAR_GRIP,
	FAR_ARM, FAR_LEG, FAR_SOLE, FAR_ACCENT, NEAR_LEG, TORSO, NEAR_SOLE, NEAR_ACCENT,
	APPAREL, STRAP, FRONT_CASE, NEAR_ARM, PROP,
	FRONT_HANDLE, FRONT_TRAY, FRONT_CRUMBS, FRONT_SHAFT, FRONT_BRUSH, FRONT_GRIP, NEAR_GRIP, HEAD,
}
# Painter order and transform ownership are independent. Body parts share one
# transform, as do front/rear tool slots that cannot coexist in a template.
enum Pose {
	SHADOW, BODY, FAR_ARM, FAR_LEG, FAR_SOLE, FAR_ACCENT, NEAR_LEG, NEAR_SOLE,
	NEAR_ACCENT, NEAR_ARM, PROP, HANDLE, TRAY, SHAFT, BRUSH, FAR_GRIP, NEAR_GRIP,
}
const PART_POSE := [
	Pose.SHADOW, Pose.BODY, Pose.HANDLE, Pose.TRAY, Pose.PROP, Pose.SHAFT, Pose.BRUSH, Pose.FAR_GRIP,
	Pose.FAR_ARM, Pose.FAR_LEG, Pose.FAR_SOLE, Pose.FAR_ACCENT, Pose.NEAR_LEG, Pose.BODY, Pose.NEAR_SOLE, Pose.NEAR_ACCENT,
	Pose.BODY, Pose.BODY, Pose.BODY, Pose.NEAR_ARM, Pose.PROP,
	Pose.HANDLE, Pose.TRAY, Pose.PROP, Pose.SHAFT, Pose.BRUSH, Pose.FAR_GRIP, Pose.NEAR_GRIP, Pose.BODY,
]
const POSE_STRIDE := 3
const POSE_BYTES := (Pose.NEAR_GRIP + 1) * POSE_STRIDE * 8
const SHAFT_LENGTH := 16.0

class Geometry:
	var points: PackedVector2Array
	var colors: PackedColorArray
	var uv: PackedVector2Array
	var indices: PackedInt32Array
	var posed_pan := false

class Actor:
	var item := RenderingServer.canvas_item_create()
	var material := ShaderMaterial.new()
	var parent_item: RID
	var slot: Slot
	var visible := false
	var stop_at := 0
	var template_id: Vector4i
	var mesh: ArrayMesh
	var pose := Character.EvaluatedPose.new()
	var pose_written := false
	var anchor := Vector2.INF
	var blink_offset := Vector2.ZERO
	var blink := false
	var frame := -1
	var offset: int
	var first_texel: int

	func _init(byte_offset: int) -> void:
		offset = byte_offset
		first_texel = byte_offset >> 3

	func _notification(what: int) -> void:
		if what == NOTIFICATION_PREDELETE:
			RenderingServer.free_rid(item)


class Slot extends Node2D:
	var frame := -1


var paint_opacity := 1.0
var contact_progress := NAN
var contacts: Array = []
var _source_textures: Array[Texture2D] = []
var _atlas: ImageTexture
var _pick_image: Image
var _origins: Array[Vector2] = []
var _atlas_size: Vector2
var _white: Vector2
var _table := ImageTexture.new()
var _image := Image.new()
var _rows := 0
var _packet: Array[Geometry] = []
var _supported := true
var _mesh_surfaces: Dictionary = {}
var _aa_vertices: Dictionary = {}
var _templates: Dictionary[Vector4i, ArrayMesh] = {}
var _pick_meshes: Dictionary[Vector4i, Array] = {}
var _template_sizes: Dictionary[Vector4i, int] = {}
# One previous zoom basis can keep unused packets under the same total limit.
var _alternate_templates: Dictionary[Vector4i, Array] = {}
var _alternate_basis := 0.0
var _alternate_bytes := 0
var template_data_bytes := 0
var _bake_basis := 0.0
var _previous_basis := 0.0
var _frame_basis := 0.0
var _mixed_frame_basis := false
var _refilling_zoom := false
var _zoom_budget := 0
var _deferred_zoom_template := false
var _author := Character.new()
var _walking_legs := Character.WalkingLegs.new()
var _last_frame: Array[Actor] = []
var _this_frame: Array[Actor] = []
var _actors: Dictionary[String, Actor] = {}
var _slots: Dictionary[int, Slot] = {}
var _palette := PackedVector2Array()
var _palette_dirty := false
var _free_offsets: Array[int] = []
var _page_tail := 0
var _frame := 0
var accepted := 0
var missed := 0
var upload_bytes := 0
var template_compilations := 0
var mesh_builds := 0
var mesh_submissions := 0
var depth_changes := 0

func begin(head: Texture2D, moving: Texture2D) -> bool:
	_frame += 1
	_palette_dirty = false
	accepted = 0
	missed = 0
	upload_bytes = 0
	mesh_submissions = 0
	depth_changes = 0
	var observed := 0.0 if _mixed_frame_basis else _frame_basis
	_frame_basis = 0.0
	_mixed_frame_basis = false
	if head == null or moving == null:
		_previous_basis = 0.0
		return false
	if not _source_textures.is_empty() and _source_textures[0] == head and _source_textures[1] == moving:
		# Wait for two completed frames at one scale. Until then the original
		# painter draws mismatched actors with their correct raster scale.
		if observed>0.0 and not is_equal_approx(observed,_bake_basis) and is_equal_approx(observed,_previous_basis):
			_retarget_basis(observed)
		_previous_basis = observed
		_zoom_budget = ZOOM_TEMPLATES_PER_FRAME
		_deferred_zoom_template = false
		return true
	var left := head.get_image()
	var right := moving.get_image()
	if left == null or right == null:
		return false
	var atlas := Image.create_empty(left.get_width() + right.get_width() + 12, maxi(left.get_height(), right.get_height()) + 4, false, Image.FORMAT_RGBA8)
	left.convert(Image.FORMAT_RGBA8)
	right.convert(Image.FORMAT_RGBA8)
	_origins = [Vector2(2, 2), Vector2(6 + left.get_width(), 2)]
	atlas.blit_rect(left, Rect2i(Vector2i.ZERO, left.get_size()), Vector2i(_origins[0]))
	atlas.blit_rect(right, Rect2i(Vector2i.ZERO, right.get_size()), Vector2i(_origins[1]))
	var dot := Vector2i(atlas.get_width() - 2, 2)
	atlas.fill_rect(Rect2i(dot - Vector2i.ONE, Vector2i(3, 3)), Color.WHITE)
	_atlas_size = Vector2(atlas.get_size())
	_white = (Vector2(dot) + Vector2(.5, .5)) / _atlas_size
	_atlas = ImageTexture.create_from_image(atlas)
	_pick_image = atlas.duplicate() as Image
	_pick_image.convert(Image.FORMAT_LA8)
	_source_textures = [head, moving]
	if _rows == 0:
		_rows = 1
		_palette.resize(TABLE_WIDTH)
		_table.set_image(Image.create_empty(TABLE_WIDTH, 1, false, Image.FORMAT_RGF))
	_last_frame.clear()
	_this_frame.clear()
	_actors.clear()
	_templates.clear()
	_pick_meshes.clear()
	_template_sizes.clear()
	template_data_bytes = 0
	_bake_basis = 0.0
	_previous_basis = 0.0
	_refilling_zoom = false
	_alternate_templates.clear()
	_alternate_basis = 0.0
	_alternate_bytes = 0
	_free_offsets.clear()
	_page_tail = 0
	return true

func _retarget_basis(basis: float) -> void:
	var previous := _alternate_templates
	var previous_bytes := _alternate_bytes
	_alternate_templates = {}
	_alternate_bytes = template_data_bytes - previous_bytes
	for key in _templates:
		_alternate_templates[key] = [_templates[key], _pick_meshes.get(key, []), _template_sizes.get(key, 0)]
	_templates.clear()
	_pick_meshes.clear()
	_template_sizes.clear()
	if is_equal_approx(basis, _alternate_basis):
		for key in previous:
			var packet: Array = previous[key]
			_templates[key] = packet[0]
			if packet[0] != null:
				_pick_meshes[key] = packet[1]
				_template_sizes[key] = packet[2]
	else:
		template_data_bytes -= previous_bytes
	_alternate_basis = _bake_basis
	_bake_basis = basis
	_mesh_surfaces.clear()
	_aa_vertices.clear()
	for actor in _actors.values():
		actor.mesh = null
	_refilling_zoom = true


func finish() -> void:
	if _refilling_zoom and not _deferred_zoom_template:
		_refilling_zoom = false
	for actor in _last_frame:
		if actor.frame != _frame:
			actor.visible = false
			RenderingServer.canvas_item_set_visible(actor.item, false)
	var available := _last_frame
	_last_frame = _this_frame
	_this_frame = available
	_this_frame.clear()
	if _frame % 120 == 0:
		for key in _actors.keys():
			var actor: Actor = _actors[key]
			if actor.stop_at < _frame:
				_free_offsets.append(actor.offset)
				_actors.erase(key)
		for order in _slots.keys():
			var slot: Slot = _slots[order]
			if slot.frame < _frame - 120:
				_slots.erase(order)
				slot.queue_free()
	if not _palette_dirty:
		return
	var bytes := _palette.to_byte_array()
	upload_bytes = bytes.size()
	var rows := _palette.size() / TABLE_WIDTH
	_image.set_data(TABLE_WIDTH, rows, false, Image.FORMAT_RGF, bytes)
	if rows != _rows:
		_table.set_image(_image)
		_rows = rows
	else:
		_table.update(_image)


func dispose() -> void:
	for slot in _slots.values():
		slot.hide()
		slot.queue_free()
	_slots.clear()
	_last_frame.clear()
	_this_frame.clear()
	_actors.clear()


func present(artist: Node2D, key: String, placement: Transform2D, at: Vector2, species: int, shirt_id: int, back: bool, staff: bool, walking: bool, phase: float, options: Dictionary, shared: Character.EvaluatedPose=null) -> bool:
	var action: String = options.action
	var payload: String = options.payload
	var seat_mix: float = options.seat_mix
	var quiet_seated := seat_mix == 1.0 and not walking and not staff and payload == "none" and action in SEATED_ACTIONS
	var unseated := seat_mix == 0.0 and action in STANDING_ACTIONS
	var sweeping: bool = seat_mix == 0.0 and staff and action == "sweeping" and options.tool == "broom" and payload in ["none", "trash"]
	var regular: bool = (quiet_seated or unseated) and options.tool == "none" and payload in REGULAR_PAYLOADS
	var pan: bool = staff and seat_mix == 0.0 and action in ["disposing_trash", "carrying_trash"] and (options.tool == "dustpan" or payload == "trash")
	var overlay: bool = options.get("reach_overlay", false)
	var hide: bool = options.get("hide_reach", false)
	if (not regular and not sweeping and not pan) or options.get("dismounting", false) or ((hide or overlay) and not pan):
		missed += 1
		return false
	var work := Work.SWEEP if sweeping else Work.NONE
	if pan:
		work = Work.PAN_REACH if overlay else Work.PAN_BODY if hide else Work.PAN
	var actor := _admit(artist, key + ":reach" if overlay else key, placement, species, shirt_id, options.shirt, back, staff, options.chef_hat, staff and options.role == "waiter", quiet_seated, "none" if sweeping else payload, work, options.blink)
	if actor == null:
		return false
	if not quiet_seated or not actor.pose_written or actor.anchor != at:
		var blend := clampf(float(options.get("blend", 1.0 if walking else 0.0)), 0.0, 1.0)
		var solution := shared if shared != null else actor.pose
		if shared == null or not solution.ready:
			Character.evaluate_pose(solution, at, back, false, walking, phase, staff, options, action, float(options.progress), payload, options.tool, seat_mix, (sin(phase*TAU)*2.0 if walking else 0.0)*blend*(1.0-seat_mix), not sweeping and not pan)
		var body: Vector2 = at + solution.legs.body
		if work == Work.PAN_REACH:
			_write_part(actor.first_texel, Pose.NEAR_ARM, body + solution.near_shoulder,
				(solution.near_tip - solution.near_shoulder).normalized())
		else:
			_write_transforms(actor, at, back, sweeping, payload != "none" and not sweeping and not pan, solution, payload == "trash")
		if pan and work != Work.PAN_BODY:
			_write_pan(actor.first_texel, body, solution, back)
		actor.pose_written = true
		actor.anchor = at
		_palette_dirty = true
	_submit(artist, actor, placement)
	return true


func present_seated_guest(artist: Node2D, key: String, placement: Transform2D, species: int, shirt_id: int, shirt: String, back: bool, blink: bool, action: String, motion: Motion, mirror: float) -> Vector2:
	var actor := _admit(artist, key, placement, species, shirt_id, shirt, back, false, false, false, true, "none", Work.NONE, blink)
	if actor == null:
		return Vector2.INF
	if not actor.pose_written or actor.anchor != Vector2.ZERO:
		# The original seated solve only needs this sample when the actor
		# first acquires a template or changes facing.
		var settings := motion.sample(key)
		settings["seat_mix"] = 1.0
		settings["mirror"] = mirror
		Character.evaluate_pose(actor.pose, Vector2.ZERO, back, false, false, settings.phase, false, settings, action, 0.0, "none", "none", 1.0, 0.0, true)
		_write_transforms(actor, Vector2.ZERO, back, false, false)
		actor.pose_written = true
		actor.anchor = Vector2.ZERO
		_palette_dirty = true
	_submit(artist, actor, placement)
	return actor.pose.legs.body


func present_walker(artist: Node2D, key: String, placement: Transform2D, species: int, shirt_id: int, shirt: String, back: bool, staff: bool, chef_hat: bool, waiter: bool, blink: bool, state: Motion.Actor, mirror: float) -> bool:
	var actor := _admit(artist, key, placement, species, shirt_id, shirt, back, staff, chef_hat, waiter, false, "none", Work.NONE, blink)
	if actor == null:
		return false
	Motion.walking_legs(state, mirror, _walking_legs)
	Character.solve_walking_legs(_walking_legs, back)
	_write_walker(actor.first_texel, _walking_legs, back, (sin(state.phase * TAU) * 2.0) * clampf(state.blend, 0.0, 1.0))
	actor.pose_written = true
	actor.anchor = Vector2.ZERO
	_palette_dirty = true
	_submit(artist, actor, placement)
	return true


func _admit(artist: Node2D, key: String, placement: Transform2D, species: int, shirt_id: int, shirt: String, back: bool, staff: bool, chef_hat: bool, waiter: bool, quiet_seated: bool, payload: String, work: Work, blink: bool) -> Actor:
	var outer := artist.get_global_transform_with_canvas() * placement
	var basis := outer.x.length()
	# AA geometry is baked for one uniform raster scale at a time.
	if not artist.use_cached_heads or not artist.use_cached_moving_art or basis > 3.0 or basis <= 0.0 or not is_equal_approx(basis, outer.y.length()) or not is_zero_approx(outer.x.dot(outer.y)):
		missed += 1
		return null
	if _frame_basis == 0.0:
		_frame_basis = basis
	elif not is_equal_approx(basis,_frame_basis):
		_mixed_frame_basis = true
	if _bake_basis == 0.0:
		_bake_basis = basis
	if not is_equal_approx(basis, _bake_basis):
		missed += 1
		return null
	var flags := int(back) | (int(staff) << 1) | (int(chef_hat) << 2) | (int(waiter) << 3) | (int(quiet_seated) << 4) | (int(work) << 5)
	var template_id := _template_key(species, shirt_id, flags, PAYLOAD_IDS[payload])
	var actor: Actor = _actors.get(key)
	if actor != null and actor.frame == _frame:
		missed += 1
		return null
	if actor == null or actor.mesh == null or actor.template_id != template_id:
		if _templates.has(template_id):
			if _templates[template_id] == null:
				missed += 1
				return null
		else:
			if _refilling_zoom:
				if _zoom_budget == 0:
					_deferred_zoom_template = true
					missed += 1
					return null
				_zoom_budget -= 1
			if not _ensure_template(template_id, _compile_template.bind(artist, placement, species, shirt, back, staff, chef_hat, waiter, quiet_seated, payload, work)):
				missed += 1
				return null
	if actor == null:
		if _free_offsets.is_empty() and _page_tail >= MAX_ACTORS * POSE_BYTES:
			missed += 1
			return null
		var byte_offset := _page_tail
		if _free_offsets.is_empty():
			_page_tail += POSE_BYTES
			var rows := nearest_po2(ceili(float(_page_tail) / (TABLE_WIDTH * 8)))
			if rows * TABLE_WIDTH > _palette.size():
				_palette.resize(rows * TABLE_WIDTH)
		else:
			byte_offset = _free_offsets.pop_back()
		actor = Actor.new(byte_offset)
		actor.material.shader = PoseShader
		actor.material.set_shader_parameter(&"pose_table", _table)
		# Compatible canvas mesh batches can read an adjacent item's
		# instance uniform on Web. Material state separates those batches,
		# while the mesh itself remains shared.
		actor.material.set_shader_parameter(&"pose_offset", actor.first_texel)
		RenderingServer.canvas_item_set_material(actor.item, actor.material.get_rid())
		RenderingServer.canvas_item_set_default_texture_filter(actor.item, RenderingServer.CANVAS_ITEM_TEXTURE_FILTER_LINEAR)
		_actors[key] = actor
	actor.frame = _frame
	actor.stop_at = _frame + 120
	if actor.mesh == null or actor.template_id != template_id:
		actor.mesh = _templates[template_id]
		actor.template_id = template_id
		RenderingServer.canvas_item_clear(actor.item)
		RenderingServer.canvas_item_add_mesh(actor.item, actor.mesh.get_rid(), Transform2D.IDENTITY, Color.WHITE, _atlas.get_rid())
		mesh_submissions += 1
		actor.pose_written = false
		var open: Rect2 = artist.head_atlas.regions[HeadAtlas.key(species, back, false, chef_hat, false)]
		var shut: Rect2 = artist.head_atlas.regions[HeadAtlas.key(species, back, true, chef_hat, false)]
		actor.blink_offset = (shut.position - open.position) / _atlas_size
		actor.blink = not blink
	if actor.blink != blink:
		actor.blink = blink
		_palette[(actor.first_texel) + Pose.BODY * POSE_STRIDE + 2] = actor.blink_offset if actor.blink else Vector2.ZERO
		_palette_dirty = true
	return actor


# Catalog IDs occupy independent fields. The other fields describe the
# visible layout and equipment, never the current animation phase or action.
static func _template_key(species: int, clothing: int, layout: int, equipment: int) -> Vector4i:
	return Vector4i(species, clothing, layout, equipment)


func _ensure_template(template_id: Vector4i, bake: Callable) -> bool:
	if _templates.has(template_id):
		return _templates[template_id] != null
	if not _reserve_template_space(0):
		return false
	var parts: Array = bake.call()
	if parts.is_empty():
		_templates[template_id] = null
		return false
	var bytes := 0
	for packets: Array in parts:
		for geometry: Geometry in packets:
			bytes += 20 * geometry.points.size() + 8 * geometry.uv.size()
			bytes += 4 * geometry.colors.size() + 4 * geometry.indices.size()
	if not _reserve_template_space(bytes):
		return false
	var mesh := _make_template_mesh(parts, template_id)
	if mesh == null:
		return false
	var pick: Array = _pick_meshes[template_id]
	bytes += pick[0].size()
	if not _reserve_template_space(bytes):
		_pick_meshes.erase(template_id)
		return false
	_templates[template_id] = mesh
	_template_sizes[template_id] = bytes
	template_data_bytes += bytes
	return true


func _reserve_template_space(bytes: int) -> bool:
	if _template_has_space(bytes):
		return true
	if bytes > MAX_TEMPLATE_DATA_BYTES:
		return false
	for key in _alternate_templates.keys():
		var discarded: int = _alternate_templates[key][2]
		_alternate_templates.erase(key)
		_alternate_bytes -= discarded
		template_data_bytes -= discarded
		if _template_has_space(bytes):
			return true
	# Scan only on a cold miss under pressure. Current actor commands retain
	# their exact mesh, even if that actor is between visible frames.
	var in_use: Dictionary[Vector4i, bool] = {}
	for actor in _actors.values():
		if actor.mesh != null:
			in_use[actor.template_id] = true
	for template_id in _templates.keys():
		if in_use.has(template_id):
			continue
		template_data_bytes -= _template_sizes.get(template_id, 0)
		_template_sizes.erase(template_id)
		_templates.erase(template_id)
		_pick_meshes.erase(template_id)
		if _template_has_space(bytes):
			return true
	return false


func _template_has_space(bytes: int) -> bool:
	return _templates.size() + _alternate_templates.size() < MAX_TEMPLATES and template_data_bytes + bytes <= MAX_TEMPLATE_DATA_BYTES


func _submit(artist: Node2D, actor: Actor, placement: Transform2D) -> void:
	var order: int = artist.canvas_stream.cursor
	var slot: Slot = _slots.get(order)
	if slot == null:
		slot = Slot.new()
		artist._insert_native_canvas_child(slot, order)
		_slots[order] = slot
	artist.canvas_stream.cursor += 1
	slot.frame = _frame
	if slot.transform != placement:
		slot.transform = placement
	var parent := slot.get_canvas_item()
	if actor.parent_item != parent:
		RenderingServer.canvas_item_set_parent(actor.item, parent)
		actor.parent_item = parent
		actor.slot = slot
		depth_changes += 1
	if not actor.visible:
		RenderingServer.canvas_item_set_visible(actor.item, true)
		actor.visible = true
	_this_frame.append(actor)
	accepted += 1


func pick_state(first: int, end: int, state: int) -> int:
	state = hash([state, _frame, _last_frame.size()])
	for actor in _last_frame:
		if not is_instance_valid(actor.slot):
			return hash([state, -1])
		var order: int = actor.slot.get_meta(&"native_painter_order", -1)
		if order >= first and order < end:
			state = hash([state, order, actor.frame, actor.visible, actor.slot.visible,
				actor.slot.get_global_transform_with_canvas(), actor.slot.modulate, actor.slot.self_modulate])
	return state


func pick_hit(picker, screen: Vector2, opacity: float, first: int, end: int) -> int:
	if _pick_image == null or _last_frame.size() != accepted:
		return picker.UNKNOWN
	var images := {_atlas: _pick_image}
	var uncertain := false
	for actor in _last_frame:
		if not is_instance_valid(actor.slot) or actor.frame != _frame or not actor.visible:
			return picker.UNKNOWN
		var order: int = actor.slot.get_meta(&"native_painter_order", -1)
		if order < 0:
			return picker.UNKNOWN
		if order < first or order >= end or not actor.slot.is_visible_in_tree():
			continue
		var xf := actor.slot.get_global_transform_with_canvas()
		if not xf.is_finite() or is_zero_approx(xf.determinant()):
			return picker.UNKNOWN
		var point := xf.affine_inverse() * screen
		# The render server uses the same fixed local bounds for the shader-
		# deformed mesh, independent of the pose or original source packet.
		if not Rect2(-100, -150, 200, 250).has_point(point):
			continue
		var stored: Array = _pick_meshes.get(actor.template_id, [])
		if stored.is_empty():
			return picker.UNKNOWN
		var encoded: PackedByteArray = stored[0]
		var arrays = bytes_to_var(encoded.decompress(stored[1],FileAccess.COMPRESSION_FASTLZ))
		if not arrays is Array or arrays.size() != Mesh.ARRAY_MAX:
			return picker.UNKNOWN
		var source: PackedVector2Array = arrays[Mesh.ARRAY_VERTEX]
		var vertices := PackedVector2Array()
		vertices.resize(source.size())
		var uv: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV].duplicate()
		var selectors: PackedFloat32Array = arrays[Mesh.ARRAY_CUSTOM0]
		for i in source.size():
			var address := actor.first_texel + int(selectors[i*2])
			var kind := selectors[i*2+1]
			var local := source[i]
			if kind > 2.5:
				vertices[i] = _palette[address] + _pan_vertex(local, _palette[address+2])
				continue
			if kind > 1.5:
				uv[i] += _palette[address+2]
			elif kind > 0.5:
				local.x += _palette[address+2].x
			var axis := _palette[address+1]
			vertices[i] = _palette[address] + axis*local.x + Vector2(-axis.y,axis.x)*local.y
		var hit: int = picker._triangles_hit(vertices, arrays[Mesh.ARRAY_COLOR], arrays[Mesh.ARRAY_INDEX], point,
			opacity * actor.slot.modulate.a, _atlas, uv, images, 1.0/255.0)
		if hit == picker.HIT:
			return hit
		uncertain = uncertain or hit == picker.UNKNOWN
	return picker.UNKNOWN if uncertain else picker.CLEAR


func _write_walker(first: int, legs: Character.WalkingLegs, back: bool, swing: float) -> void:
	var body := legs.body
	var far_shoulder := Vector2(-6, -26.5) if back else Vector2(6, -26.5)
	var near_shoulder := Vector2(7, -24) if back else Vector2(-7, -24)
	var far_tip := far_shoulder + Vector2(-1 - swing, 10).normalized() * 10.5
	var near_tip := near_shoulder + ((near_shoulder + Vector2(1 + swing, 10)) - near_shoulder).normalized() * 10.5
	_write_part(first, Pose.SHADOW, Vector2.ZERO, Vector2.RIGHT)
	_write_part(first, Pose.FAR_ARM, body + far_shoulder, (far_tip - far_shoulder).normalized())
	_write_part(first, Pose.NEAR_ARM, body + near_shoulder, (near_tip - near_shoulder).normalized())
	_write_body(first, body, legs.far_hip, legs.near_hip, legs.far_foot, legs.near_foot, legs.far_axis, legs.near_axis, back)


func _write_transforms(actor: Actor, at: Vector2, back: bool, sweeping: bool, has_prop: bool, evaluated: Character.EvaluatedPose=null, sweep_loaded: bool=false) -> void:
	var pose := evaluated if evaluated != null else actor.pose
	var legs := pose.legs
	var body: Vector2 = at + legs.body
	var first := actor.first_texel
	_write_part(first, Pose.SHADOW, at, Vector2.RIGHT)
	_write_part(first, Pose.FAR_ARM, body + pose.far_shoulder, (pose.far_tip - pose.far_shoulder).normalized())
	_write_part(first, Pose.NEAR_ARM, body + pose.near_shoulder, (pose.near_tip - pose.near_shoulder).normalized())
	_write_body(first, body, legs.far_hip, legs.near_hip, legs.far_foot, legs.near_foot, legs.far_axis, legs.near_axis, back)
	if has_prop:
		_write_part(first, Pose.PROP, body + pose.carry, Vector2.RIGHT)
	if sweeping:
		var sweep := pose.cleaning_pose
		var axis: Vector2 = sweep.axis
		var tray: Vector2 = body + sweep.pan
		var brush: Vector2 = body + sweep.brush
		_write_segment(first, Pose.HANDLE, body + pose.far_tip, tray + axis * 3.5 + Vector2(0,-2))
		_write_part(first, Pose.TRAY, tray, Vector2.RIGHT)
		# Collapsed crumb triangles retain painter order and cover no area.
		_write_part(first, Pose.PROP, tray, Vector2.RIGHT if sweep_loaded else Vector2.ZERO)
		_write_segment(first, Pose.SHAFT, body + sweep.shaft_top, brush)
		_write_part(first, Pose.BRUSH, brush, Vector2.RIGHT)
		_write_part(first, Pose.FAR_GRIP, body + pose.far_tip, Vector2.RIGHT)
		_write_part(first, Pose.NEAR_GRIP, body + pose.near_tip, Vector2.RIGHT)


func _write_pan(first: int, body: Vector2, pose: Character.EvaluatedPose, back: bool) -> void:
	var pan := pose.disposal_pose
	if pan.is_empty():
		pan = Character.CleaningPose.carried_pan(pose.near_tip,back,0.0,false)
	var center: Vector2 = body + pan.pan
	var axis: Vector2 = pan.axis
	_write_segment(first, Pose.HANDLE, body + pan.hand, center + axis*3.5 + Vector2(0,-2))
	_write_part(first, Pose.TRAY, center, Vector2.RIGHT)
	_palette[first + POSE_STRIDE * Pose.TRAY + 2] = axis
	_write_segment(first, Pose.SHAFT, center + _pan_corner(0,axis), center + _pan_corner(1,axis))
	_write_segment(first, Pose.BRUSH, center + _pan_corner(3,axis), center + _pan_corner(2,axis))
	_write_part(first, Pose.NEAR_GRIP, body + pose.near_tip, Vector2.RIGHT)


# The tray is projected onto the ground plane with a fixed vertical lip.
# Each mesh vertex is a corner number and a signed AA join distance.
static func _pan_corner(corner: int, axis: Vector2) -> Vector2:
	var inner := corner >= 4
	var index := corner & 3
	var across := Vector2(-axis.y,axis.x)*Vector2(1,.42)
	var back := index>=2
	var width := (3.0 if inner else 4.0) if back else (5.0 if inner else 6.0)
	var sign := 1.0 if index in [1,2] else -1.0
	return axis*(3.5 if back else -3.5) + across*(width*sign) + Vector2(0,(-1.2 if inner else -2.0) if back else 0.0)


static func _pan_vertex(vertex: Vector2, axis: Vector2) -> Vector2:
	var corner := int(vertex.x)
	var point := _pan_corner(corner,axis)
	if vertex.y == 0.0:
		return point
	var base := corner & 4
	var next := _pan_corner(base+((corner+1)&3),axis)
	var previous := _pan_corner(base+((corner+3)&3),axis)
	return point + Outline.edge((next-point).normalized(),(point-previous).normalized())*vertex.y


func _pan_crumbs() -> void:
	for offset in [Vector2(-2,-1),Vector2(1,-1.5),Vector2(3,-.5)]:
		_author.ellipse(offset,Vector2(1.45,.95),"aa895d")


func _pan_contours(basis: float) -> Array[Geometry]:
	var baked := Outline.new()
	var width := Outline.f32(.7 * maxf(1.0,basis))
	var half := width*.5/maxf(1.0,basis)
	var feather := (Outline.f32(1.25*width) if width < 1.0 else 1.25)/maxf(1.0,basis)
	for layer in 2:
		var tint := Color("78958a") if layer == 0 else Color("a7beb0")
		var base := layer*4
		var fill := PackedVector2Array()
		for corner in 4:
			fill.append(Vector2(base+corner,0))
		baked.append_triangles(fill,PackedColorArray([tint,tint,tint,tint]),PackedInt32Array([0,1,2,0,2,3]))
		var clear := Color(tint,0.0)
		for strip in 3:
			var points := PackedVector2Array()
			var colors := PackedColorArray()
			for corner in 5:
				var index := base+(corner&3)
				points.append(Vector2(index,-half if strip == 2 else half))
				points.append(Vector2(index,-half if strip == 0 else (half+feather if strip == 1 else -half-feather)))
				colors.append(tint)
				colors.append(tint if strip == 0 else clear)
			baked.append_strip(points,colors)
	var result := Geometry.new()
	result.points = baked.vertices
	result.colors = baked.colors
	result.uv.resize(result.points.size())
	result.uv.fill(_white)
	result.indices = baked.indices
	result.posed_pan = true
	return [result]


func _write_body(first: int, body: Vector2, far_hip: Vector2, near_hip: Vector2, far_foot: Vector2, near_foot: Vector2, far_axis: Vector2, near_axis: Vector2, back: bool) -> void:
	var far_ankle := body + far_foot
	var near_ankle := body + near_foot
	_write_part(first, Pose.FAR_LEG, body + far_hip, (far_foot - far_hip).normalized())
	_write_part(first, Pose.FAR_SOLE, far_ankle, far_axis)
	_write_part(first, Pose.FAR_ACCENT, far_ankle + _shoe_accent_offset(far_axis, back), far_axis)
	_write_part(first, Pose.NEAR_LEG, body + near_hip, (near_foot - near_hip).normalized())
	_write_part(first, Pose.BODY, body, Vector2.RIGHT)
	_write_part(first, Pose.NEAR_SOLE, near_ankle, near_axis)
	_write_part(first, Pose.NEAR_ACCENT, near_ankle + _shoe_accent_offset(near_axis, back), near_axis)


func _write_part(first: int, part: int, origin: Vector2, axis: Vector2) -> void:
	var address := first + POSE_STRIDE * part
	_palette[address] = origin
	_palette[address + 1] = axis


func _write_segment(first: int, part: int, start: Vector2, end: Vector2) -> void:
	var direction := end - start
	_write_part(first, part, start, direction.normalized())
	_palette[first + POSE_STRIDE * part + 2] = Vector2(direction.length() - SHAFT_LENGTH, 0)


static func _shoe_accent_offset(axis: Vector2, back: bool) -> Vector2:
	return Vector2.ZERO if back else (-axis.orthogonal() - Vector2.DOWN) * .55


func _compile_template(artist: Node2D, placement: Transform2D, species: int, shirt: String, back: bool, staff: bool, chef_hat: bool, waiter: bool, seated: bool, payload: String, work: Work) -> Array:
	var sweeping := work == Work.SWEEP
	# Only a new discrete costume/face template calls authored drawing.
	template_compilations += 1
	transform = Transform2D(placement.x, placement.y, Vector2.ZERO)
	_author.a = artist
	_author.origin = Vector2.ZERO
	_author.back = back
	_author.profile = false
	var tablet := Character.WaiterTabletArt.new()
	tablet.enabled = waiter
	tablet.back = back
	var fur: String = Character.FUR[species]
	var shadow := "b77d42" if species == 1 else "ded2b0"
	var length := Character.SEATED_LEG_REACH if seated else Character.LEG_LENGTH
	var sweep_parts := _sweep_parts(artist, back, fur, shadow) if sweeping else []
	var callbacks := [
		_author.ellipse.bind(Vector2(2 if seated else 0,2), Vector2(10,3.1), Color(.37,.42,.29,.12)),
		tablet.draw_case.bind(artist, Vector2.ZERO) if tablet.back else Callable(),
		sweep_parts[0] if sweeping and back else Callable(),
		sweep_parts[1] if sweeping and back else Callable(),
		_pan_crumbs if sweeping and back else Callable(),
		sweep_parts[2] if sweeping and back else Callable(),
		sweep_parts[3] if sweeping and back else Callable(),
		sweep_parts[4] if sweeping and back else Callable(),
		_author.paw.bind(Vector2.ZERO, Vector2.RIGHT * 10.5, shadow, 4.4),
		_author.leg.bind(Vector2.ZERO, Vector2.RIGHT * length, "938b6c", 3.8, 0.0, Vector2.RIGHT),
		_author.shoe.bind(Vector2.ZERO, false, Vector2.RIGHT, 1),
		_author.shoe.bind(Vector2.ZERO, false, Vector2.RIGHT, 2),
		_author.leg.bind(Vector2.ZERO, Vector2.RIGHT * length, "a19774", 4.1, 0.0, Vector2.RIGHT),
		_author.draw_torso.bind(species, shirt),
		_author.shoe.bind(Vector2.ZERO, true, Vector2.RIGHT, 1),
		_author.shoe.bind(Vector2.ZERO, true, Vector2.RIGHT, 2),
		_author.draw_apparel.bind(species, staff),
		tablet.draw_strap.bind(artist, Vector2.ZERO),
		tablet.draw_case.bind(artist, Vector2.ZERO) if not tablet.back else Callable(),
		_author.paw.bind(Vector2.ZERO, Vector2.RIGHT * 10.5, fur, 4.8),
		artist._action_prop.bind(Vector2.ZERO, Vector2.ZERO, "walking", 0.0, payload, "none") if not sweeping else Callable(),
		sweep_parts[0] if sweeping and not back else Callable(),
		sweep_parts[1] if sweeping and not back else Callable(),
		_pan_crumbs if sweeping and not back else Callable(),
		sweep_parts[2] if sweeping and not back else Callable(),
		sweep_parts[3] if sweeping and not back else Callable(),
		sweep_parts[4] if sweeping and not back else Callable(),
		sweep_parts[5] if sweeping else Callable(),
		artist._paint_retained_head.bind(species, back, false, chef_hat, false, 3 if back else 0, true),
	]
	if work == Work.PAN_BODY:
		callbacks[Part.NEAR_ARM] = Callable()
		callbacks[Part.PROP] = Callable()
		return _compile_parts(artist, callbacks)
	if work != Work.PAN and work != Work.PAN_REACH:
		return _compile_parts(artist, callbacks)
	if work == Work.PAN_REACH:
		var arm: Callable = callbacks[Part.NEAR_ARM]
		callbacks.fill(Callable())
		callbacks[Part.NEAR_ARM] = arm
	callbacks[Part.PROP] = Callable()
	callbacks[Part.FRONT_HANDLE] = _author.line.bind(Vector2.ZERO, Vector2.RIGHT * SHAFT_LENGTH, "809c8e", 1.8)
	callbacks[Part.FRONT_SHAFT] = _author.line.bind(Vector2.ZERO, Vector2.RIGHT * SHAFT_LENGTH, "d2d9bf", 1.0)
	callbacks[Part.FRONT_BRUSH] = _author.line.bind(Vector2.ZERO, Vector2.RIGHT * SHAFT_LENGTH, "668277", 1.3)
	callbacks[Part.NEAR_GRIP] = _author.ellipse.bind(Vector2.ZERO, Vector2(2.1,2.1), fur)
	callbacks[Part.FRONT_GRIP] = _pan_crumbs if payload == "trash" else Callable()
	var parts := _compile_parts(artist, callbacks)
	if not parts.is_empty():
		parts[Part.FRONT_TRAY] = _pan_contours(_bake_basis)
	return parts


func _compile_parts(artist: Node2D, callbacks: Array) -> Array:
	var parts := []
	_supported = true
	for paint: Callable in callbacks:
		_packet = []
		if paint.is_valid():
			artist.paint_native_object(self, _bake_part.bind(paint))
		if not _supported:
			_packet = []
			return []
		parts.append(_packet)
	_packet = []
	return parts


func _sweep_parts(artist: Node2D, back: bool, fur: String, shadow: String) -> Array:
	var axis := Vector2(1, -.45 if back else .45).normalized()
	return [
		_author.line.bind(Vector2.ZERO, Vector2.RIGHT * SHAFT_LENGTH, "809c8e", 1.8),
		artist._dustpan_tray.bind(Vector2.ZERO, axis, false),
		_author.line.bind(Vector2.ZERO, Vector2.RIGHT * SHAFT_LENGTH, "aa9161", 1.9),
		artist._broom_head.bind(Vector2.ZERO, axis, Vector2(-axis.y, axis.x)*Vector2(1,.42)),
		_author.ellipse.bind(Vector2.ZERO, Vector2(2,2), shadow),
		_author.ellipse.bind(Vector2.ZERO, Vector2(2.1,2.1), fur),
	]


static func _bake_part(paint: Callable) -> void:
	# Some authored helpers return contacts. This cold compiler only needs
	# their geometry, so never submit a synthetic contact to the live artist.
	paint.call()


func _make_template_mesh(parts: Array, template_id: Vector4i) -> ArrayMesh:
	mesh_builds += 1
	var vertices := PackedVector2Array()
	var uv := PackedVector2Array()
	var colors := PackedColorArray()
	var indices := PackedInt32Array()
	var selectors := PackedFloat32Array()
	var pan := (template_id.z >> 5) in [Work.PAN, Work.PAN_REACH]
	for i in parts.size():
		var part: int = Pose.TRAY if pan and i==Part.FRONT_GRIP else PART_POSE[i]
		var is_shaft := i in [Part.REAR_HANDLE, Part.REAR_SHAFT, Part.FRONT_HANDLE, Part.FRONT_SHAFT] or (pan and i==Part.FRONT_BRUSH)
		for primitive: Geometry in parts[i]:
			var base := vertices.size()
			for j in primitive.indices:
				indices.append(base + j)
			vertices.append_array(primitive.points)
			uv.append_array(primitive.uv)
			colors.append_array(primitive.colors)
			for point in primitive.points:
				selectors.append(float(POSE_STRIDE * part))
				selectors.append(3.0 if primitive.posed_pan else 2.0 if i == Part.HEAD else (1.0 if is_shaft and point.x > SHAFT_LENGTH * .5 else 0.0))

	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = vertices
	arrays[Mesh.ARRAY_TEX_UV] = uv
	arrays[Mesh.ARRAY_COLOR] = colors
	arrays[Mesh.ARRAY_CUSTOM0] = selectors
	arrays[Mesh.ARRAY_INDEX] = indices
	var mesh := ArrayMesh.new()
	var flags := Mesh.ARRAY_FLAG_USE_2D_VERTICES | (Mesh.ARRAY_CUSTOM_RG_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT)
	var pick_bytes := var_to_bytes(arrays)
	var compressed := pick_bytes.compress(FileAccess.COMPRESSION_FASTLZ)
	if compressed.is_empty():
		return null
	_pick_meshes[template_id] = [compressed, pick_bytes.size()]
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays, [], {}, flags)
	mesh.custom_aabb = AABB(Vector3(-100, -150, -1), Vector3(200, 250, 2))
	return mesh


func _append(points: PackedVector2Array, colors: PackedColorArray, uvs: PackedVector2Array, indices: PackedInt32Array, xf: Transform2D, tint: Color, texture: Texture2D = null) -> void:
	if points.is_empty() or indices.is_empty():
		return
	var part := Geometry.new()
	part.points = xf * points
	part.indices = indices
	if colors.is_empty():
		part.colors.resize(points.size())
		part.colors.fill(tint)
	elif tint == Color.WHITE:
		part.colors = colors
	else:
		for c in colors:
			part.colors.append(c * tint)
	if texture == null:
		part.uv.resize(points.size())
		part.uv.fill(_white)
	else:
		var index := _source_textures.find(texture)
		if index < 0 or uvs.size() != points.size():
			_supported = false
			return
		var size := Vector2(texture.get_size())
		for uv in uvs:
			part.uv.append((_origins[index] + uv * size) / _atlas_size)
	_packet.append(part)

func uses_scalable_body() -> bool:
	return false

func _rigid_key_supported() -> bool:
	return false

# The ellipse compiler already has the CPU geometry. Reading a temporary
# ArrayMesh back here forces a GPU synchronization in Web Compatibility.
func submit_ellipse(arrays: Array, placement: Transform2D) -> void:
	if not _supported:
		return
	if arrays.is_empty():
		_supported = false
		return
	var scale := maxf((global_transform * placement).x.length(), 1.0)
	var factor := minf(.7 * scale, 1.0) / scale
	var points: PackedVector2Array = arrays[Mesh.ARRAY_VERTEX]
	var offsets: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
	for i in points.size():
		points[i] += offsets[i] * factor
	_append(points, arrays[Mesh.ARRAY_COLOR], PackedVector2Array(), arrays[Mesh.ARRAY_INDEX], placement, Color.WHITE)


func submit_shape(method: StringName, args: Array, placement: Transform2D) -> void:
	if not _supported:
		return
	match method:
		&"draw_colored_polygon":
			_append(args[0], PackedColorArray(), args[2], Geometry2D.triangulate_polygon(args[0]), placement, args[1], args[3])
		&"draw_line":
			if args[3] <= 0.0 or not args[4]:
				_supported = false
				return
			var stroke := Strokes.new()
			stroke.add_line(args[0], args[1], args[2], args[3])
			_append(stroke.vertices, stroke.colors, PackedVector2Array(), stroke.indices, placement, Color.WHITE)
		&"draw_polyline":
			var points: PackedVector2Array = args[0]
			if args[2] <= 0.0 or not args[3] or points.size() < 3 or not points[0].is_equal_approx(points[-1]):
				_supported = false
				return
			var outline := Outline.new()
			outline.append_closed_outline(points, args[1], args[2])
			_append(outline.vertices, outline.colors, PackedVector2Array(), outline.indices, placement, Color.WHITE)
		&"retained_aa_mesh", &"draw_mesh":
			var mesh: ArrayMesh = args[0]
			if mesh.get_surface_count() != 1:
				_supported = false
				return
			var stamp := mesh.get_instance_id()
			if not _mesh_surfaces.has(stamp):
				if _mesh_surfaces.size() >= 256:
					_mesh_surfaces.clear()
					_aa_vertices.clear()
				var decoded := mesh.surface_get_arrays(0)
				_mesh_surfaces[stamp] = decoded
			var arrays: Array = _mesh_surfaces[stamp]
			var surface_points = arrays[Mesh.ARRAY_VERTEX]
			var points := PackedVector2Array()
			if surface_points is PackedVector2Array:
				points = surface_points
			else:
				for point: Vector3 in surface_points:
					points.append(Vector2(point.x, point.y))
			if method == &"retained_aa_mesh":
				var scale := maxf((global_transform * placement).x.length(), 1.0)
				var width := float(args[1]) if args.size() > 1 else .7
				var factor := minf(width * scale, 1.0) / scale
				var cached: Array = _aa_vertices.get(stamp, [])
				if cached.is_empty() or cached[0] != factor:
					var uv: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
					points = points.duplicate()
					for i in points.size():
						points[i] += uv[i] * factor
					_aa_vertices[stamp] = [factor, points]
				else:
					points = cached[1]
				_append(points, arrays[Mesh.ARRAY_COLOR], PackedVector2Array(), arrays[Mesh.ARRAY_INDEX], placement, Color.WHITE)
			else:
				_append(points, arrays[Mesh.ARRAY_COLOR] if arrays[Mesh.ARRAY_COLOR] != null else PackedColorArray(), arrays[Mesh.ARRAY_TEX_UV] if arrays[Mesh.ARRAY_TEX_UV] != null else PackedVector2Array(), arrays[Mesh.ARRAY_INDEX], placement * args[2], args[3], args[1])
		&"draw_texture_rect_region":
			var texture: Texture2D = args[0]
			var rect: Rect2 = args[1]
			var source: Rect2 = args[2]
			var size := Vector2(texture.get_size())
			var first := source.position / size
			var last := source.end / size
			var points := PackedVector2Array([rect.position, Vector2(rect.end.x, rect.position.y), rect.end, Vector2(rect.position.x, rect.end.y)])
			var uv := PackedVector2Array([first, Vector2(last.x, first.y), last, Vector2(first.x, last.y)])
			if args[4]:
				var corner := uv[1]
				uv[1] = uv[3]
				uv[3] = corner
			_append(points, PackedColorArray(), uv, PackedInt32Array([0, 1, 2, 0, 2, 3]), placement, args[3], texture)
		_:
			_supported = false
