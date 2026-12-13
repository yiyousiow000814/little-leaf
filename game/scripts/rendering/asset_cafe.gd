extends "res://scripts/rendering/illustrated_cafe.gd"
## Installed only on the live cafe. The inherited artist owns all state,
## animation, floor, mat, threshold, opening frames, picking and painter order.
const BUNDLE = "res://cafe_planes.bin"
const STEAM = "res://steam.bin"
var layouts: Array = []
var pages := {}
var active_layout := {}
var wall_snapshot := []
var attachment_snapshot := []
var selected := false
var plane_count := 0
var fallback_count := 0
var switches := 0
var projected := PackedVector2Array()
var projection := Transform2D()
var height_scale := 0.0
var ribbons := false
var sprite_bytes := {}
var sprites := {}
var sprite_builds := 0
var decoded_bytes := 0
var sprite_draws := {}
var premult := CanvasItemMaterial.new()
var cap_material := ShaderMaterial.new()
var pairs := 0

# The generic ground picker deliberately rejects unknown materials. Narrow
# this exception to our own full-texture commands, retaining the original
# presented-frame checks, bilinear alpha threshold and parent modulation.
class SpritePicker extends "res://scripts/rendering/cafe_character_pick_geometry.gd":
	var surface: CanvasItemMaterial
	var caps: ShaderMaterial

	func _node_state(node: Node2D, state: int) -> int:
		state = super._node_state(node, state)
		if node.visible and node.get_script() == Shape and node.draw_method == &"draw_multimesh":
			var mm: MultiMesh = node.draw_arguments[0]
			state = hash([state, mm.mesh, mm.get_instance_transform_2d(0), mm.get_instance_transform_2d(1)])
		return state

	func _node_hit(node: Node2D, screen: Vector2, opacity: float, images: Dictionary) -> int:
		# The second endpoint has no draw command while both caps share
		# the first slot. Never accept an unfinished or unknown command.
		if (caps != null and node.get_script() == Shape and node.draw_method == &""
				and node.draw_arguments.is_empty() and node.paint_revision == node.painted_revision):
			return CLEAR
		if node.get_script() == Shape and caps != null and node.material == caps and node.draw_method == &"draw_multimesh":
			if not node.is_visible_in_tree():
				return CLEAR
			if node.paint_revision != node.painted_revision:
				return UNKNOWN
			var mm: MultiMesh = node.draw_arguments[0]
			var placement := node.get_global_transform_with_canvas()
			if not placement.is_finite() or is_zero_approx(placement.determinant()) or mm.instance_count != 2:
				return UNKNOWN
			for i in 2:
				var transform := placement * mm.get_instance_transform_2d(i)
				var scale := maxf(transform.x.length(), 1.0)
				var result := _mesh_hit(mm.mesh, transform.affine_inverse() * screen, opacity * node.modulate.a * node.self_modulate.a, minf(.7 * scale, 1.0) / scale)
				if result != CLEAR:
					return result
			return CLEAR
		if node.get_script() != Shape or node.material != surface or node.draw_method != &"draw_texture_rect":
			return super._node_hit(node, screen, opacity, images)
		if not node.is_visible_in_tree():
			return CLEAR
		var args: Array = node.draw_arguments
		var placement := node.get_global_transform_with_canvas()
		if node.paint_revision != node.painted_revision or not placement.is_finite() or is_zero_approx(placement.determinant()):
			return UNKNOWN
		if surface.blend_mode != CanvasItemMaterial.BLEND_MODE_PREMULT_ALPHA or args.size() != 3 or args[2]:
			return UNKNOWN
		var source := Rect2(Vector2.ZERO, args[0].get_size())
		var point := placement.affine_inverse() * screen
		return _texture_hit([args[0], args[1], source, Color.WHITE, false], point, opacity * node.modulate.a * node.self_modulate.a, images)


# Inherit update(), the solver, and fingertip repaint. These hooks are
# called in a different order on the far side of the body.
class Tablet extends "res://scripts/rendering/waiter_tablet_art.gd":
	func draw_case(a, origin: Vector2):
		var phase := "empty" if ordering else "stowed"
		var key := "case-%s-%s" % ["back" if back else "front", phase]
		if enabled and not a._equipment(key, origin):
			super.draw_case(a, origin)

	func draw_strap(a, origin: Vector2):
		if enabled and not a._equipment("strap-back" if back else "strap-front", origin):
			super.draw_strap(a, origin)

	func draw_tablet(a, origin: Vector2):
		if ordering and not a._equipment("tablet-back" if back else "tablet-front", origin, tablet_transform):
			super.draw_tablet(a, origin)


static func create(digest: String):
	if digest.length() != 64 or not FileAccess.file_exists(BUNDLE) or FileAccess.get_sha256(BUNDLE) != digest:
		return null
	var file := FileAccess.open(BUNDLE, FileAccess.READ)
	if not file:
		return null
	var data = file.get_var(false)
	if not data is Dictionary or data.get("format") != 2 or data.get("tile") != Vector2(39, 19.5):
		return null
	var candidate = new()
	candidate.live_cast = ProjectSettings.get_setting("little_leaf/render/live_cast", false)
	candidate.persistent = candidate.live_cast and ProjectSettings.get_setting("little_leaf/render/persistent", false)
	if candidate.persistent:
		candidate.background_cache = GroundRanges.new()
	candidate.layouts = data.layouts
	candidate.sprite_bytes = data.get("sprites", {})
	var pixels := 0
	for source in candidate.sprite_bytes.values():
		pixels += source.size.x * source.size.y
	if candidate.sprite_bytes.size() > 75 or pixels > 30000000:
		candidate.free()
		return null
	candidate.premult.blend_mode = CanvasItemMaterial.BLEND_MODE_PREMULT_ALPHA
	if candidate.persistent or not candidate.sprite_bytes.is_empty():
		var picker := SpritePicker.new()
		picker.surface = candidate.premult
		if candidate.persistent:
			candidate.cap_material.shader = preload("res://shaders/retained_aa_geometry.gdshader")
			candidate.cap_material.set_shader_parameter("stroke_width", .7)
			picker.caps = candidate.cap_material
		candidate.character_pick_geometry = picker
		if candidate.sprite_bytes.has("tablet-front"):
			candidate.directional_character.waiter_tablet = Tablet.new()
	for key in data.pages:
		var image := Image.new()
		if image.load_png_from_buffer(data.pages[key]) != OK:
			candidate.free()
			return null
		candidate.pages[key] = ImageTexture.create_from_image(image)
	if data.steam != "":
		candidate.ribbons = preload("res://scripts/rendering/asset_steam.gd").install(candidate.furniture_art, true, STEAM, data.steam)
		if not candidate.ribbons:
			candidate.free()
			return null
	return candidate

func _draw() -> void:
	_select_layout()
	super._draw()
	if live_cast:
		cast_frames += 1
		if cast_frames % 60 == 0:
			if persistent:
				_release_absent()
			for key in cast.keys():
				if cast[key].seen < canvas_stream.frame_id - 60:
					cast.erase(key)

func _select_layout() -> void:
	plane_count = 0
	fallback_count = 0
	selected = false
	if not is_instance_valid(game) or game.editing or game.wall_detail or not use_native_object_nodes:
		return
	var walls: Array = game.model.built_walls
	var attachments: Array = game.model.wall_attachments
	if wall_snapshot != walls or attachment_snapshot != attachments:
		wall_snapshot = walls.duplicate(true)
		attachment_snapshot = attachments.duplicate(true)
		active_layout = {}
		projected.clear()
		switches += 1
		for layout in layouts:
			if _matches(layout.walls, walls) and _matches(layout.attachments, attachments):
				active_layout = layout
				break
	selected = not active_layout.is_empty()

func _draw_wall_slice(piece: Dictionary, alpha: float, tint: Color, wall_queries = null):
	if selected and alpha == 1.0 and tint == Color.WHITE and not piece.get("wall_preview", false):
		var slices = active_layout.entries.get(piece.entry.id)
		if slices != null:
			var row = slices[int(piece.wall_t0 * 4)]
			# JSON has a final decimal roundoff. The live depth and tie still
			# determine the slot. Never use the serialized depth to sort.
			if absf(row.depth - piece.depth) < 1e-12 and row.span == Vector2(piece.wall_t0, piece.wall_t1):
				var camera := Transform2D(Vector2(tile.x / 39.0, 0), Vector2(0, tile.y / 19.5), origin)
				if projected.is_empty() or projection != camera or height_scale != ui_scale * zoom:
					projection = camera
					height_scale = ui_scale * zoom
					projected.resize(active_layout.coordinates.size())
					for i in projected.size():
						var p = active_layout.coordinates[i]
						if p != null:
							projected[i] = iso(p[0], p[1], p[2])
				var key = ["asset-wall", switches, row.index, origin, tile, height_scale]
				if retain_native_local_object(_submit_plane.bind(row, projected), key, _art_transform):
					plane_count += 1
					return
	fallback_count += 1
	super._draw_wall_slice(piece, alpha, tint, wall_queries)

func _submit_plane(row: Dictionary, screen: PackedVector2Array) -> void:
	for batch in row.batches:
		var points := PackedVector2Array()
		points.resize(batch.indices.size())
		for i in points.size():
			points[i] = screen[batch.indices[i]]
		if batch.texture == "":
			native_draw_target.submit_shape(&"wall_solid_quads", [batch.triangles, points, batch.colors], native_command_transform)
		else:
			art_draw_polygon(points, batch.colors, batch.uv, pages[batch.texture])


# The exporter uses JSON numbers, while the live model uses integer cells.
# Compare each field on edits only, keeping floats and list order intact.
static func _matches(saved: Array, live: Array) -> bool:
	if saved.size() != live.size():
		return false
	for i in saved.size():
		if saved[i].size() != live[i].size():
			return false
		for key in saved[i]:
			if not live[i].has(key) or saved[i][key] != live[i][key]:
				return false
	return true

func _sprite(key: String) -> Array:
	if sprites.has(key):
		return sprites[key]
	if not sprite_bytes.has(key):
		return []
	var source = sprite_bytes[key]
	var image := Image.new()
	if image.load_png_from_buffer(source.png) != OK or image.get_size() != source.size:
		return []
	# The roster may cycle through every shirt on each redraw. Bound
	# admission by the reviewed pack, then decode each used key once.
	decoded_bytes += image.get_data_size()
	var rect := Rect2(-Vector2(source.pivot) / source.scale, Vector2(source.size) / source.scale)
	var sprite = [ImageTexture.create_from_image(image), rect, premult]
	source.erase("png")
	sprites[key] = sprite
	sprite_builds += 1
	return sprite

func _equipment(key: String, at: Vector2, frame := Transform2D.IDENTITY) -> bool:
	if native_draw_target == null or opacity != 1.0:
		return false
	var sprite := _sprite(key)
	if sprite.is_empty():
		return false
	_sprite_command(key, sprite, Transform2D(0, at) * frame)
	return true

func _sprite_command(key: String, sprite: Array, local := Transform2D.IDENTITY) -> void:
	# A retained slot can later be used for unrelated objects. Configure
	# first to reset its previous material and custom bounds. Only this
	# one child receives premultiplied sampling, never its siblings.
	native_draw_target.submit_shape(&"draw_texture_rect", [sprite[0], sprite[1], false], native_command_transform * local)
	var child = native_draw_target.shapes[native_draw_target.shape_cursor - 1]
	child.material = sprite[2]
	sprite_draws[key] = int(sprite_draws.get(key, 0)) + 1

func retain_native_local_object(callback: Callable, shape: Array, placement: Transform2D) -> bool:
	if persistent and use_native_object_nodes and canvas_stream.active and not shape.is_empty():
		if game.editing or not _bind_resident(shape):
			_restore_slot(canvas_stream.cursor)
			return super.retain_native_local_object(callback, shape, placement)
		if shape[0] == "station-part" and station_id >= 0 and shape[3]:
			# Only atlas layers are zoom independent. Vessel, heat, payload
			# and front equipment are still submitted in live sequence order.
			var owner = native_object_nodes[canvas_stream.cursor]
			var next = [shape, furniture_art.static_atlas.texture, opacity]
			if owner.appearance == next:
				station_hits += 1
			owner.generation = canvas_stream.frame_id
			owner.configure(self, callback, next, placement)
			_next_objects.append(owner)
			canvas_stream.cursor += 1
			return true
		if shape[0] == "staff-ground-ring" and not sprite_bytes.has("ring"):
			var owner = native_object_nodes[canvas_stream.cursor]
			owner.generation = canvas_stream.frame_id
			owner.configure(self, _ring_batch, [shape, opacity], placement)
			_next_objects.append(owner)
			canvas_stream.cursor += 1
			return true
	# Only the simple chairs have a single immutable atlas command on
	# both sides of a diner. Consult the same scale boundary as the artist.
	# Preserve separate depth slots for the seat and the back.
	if (live_cast and use_native_object_nodes and canvas_stream.active
			and shape.size() == 6 and shape[0] == "furniture" and shape[2].kind == "chair"
			and shape[4] == "basic" and furniture_art.expanded_parts_enabled
			and opacity == 1.0 and furniture_art._can_cache(self)):
		var order = canvas_stream.cursor
		var node = native_object_nodes.get(order)
		if node != null:
			var rear: bool = shape[1] == "chair_back"
			var turn: int = int(shape[3]) if rear else _chair_rotation(shape[2])
			var key = [["chair-atlas", rear, turn], furniture_art.static_atlas.texture]
			if node.appearance == key:
				retained_world += 1
			else:
				callback = _chair_layer.bind(rear, turn)
			node.configure(self, callback, key, placement)
			node.generation = canvas_stream.frame_id
			node.draw_order = order
			_next_objects.append(node)
			canvas_stream.cursor += 1
			return true
	if not shape.is_empty() and shape[0] == "staff-ground-ring" and sprite_bytes.has("ring"):
		var ring := _sprite("ring")
		if not ring.is_empty():
			return super.retain_native_local_object(_sprite_command.bind("ring", ring), ["asset-ring", shape[1]], placement)
	return super.retain_native_local_object(callback, shape, placement)

func _chair_layer(rear: bool, turn: int):
	furniture_art._cached_part(self, "chair_back" if rear else "chair_seat", Vector2.ZERO, turn)

func _paint_furniture_body(part: String, d: Dictionary, rotation: int, variant: String, art_kind: String = "") -> void:
	if native_draw_target != null and part == "item" and d.kind == "register" and opacity == 1.0 and not sprite_bytes.is_empty():
		var state = CheckoutArt.register_visual_state(self, int(d.id))
		var phase = "recent" if state.recent else ("paying" if state.light == "e2c973" else "idle")
		var key = "register-%s-%s" % [int(d.rot), phase]
		var sprite = _sprite(key)
		if not sprite.is_empty():
			_sprite_command(key, sprite)
			return
	var previous := station_id
	if persistent:
		station_id = int(d.get("id", -1))
	super._paint_furniture_body(part, d, rotation, variant, art_kind)
	station_id = previous

func retain_native_body_group(callback: Callable, shape: Array, placement: Transform2D) -> bool:
	# The parent selects the atlas or the original inspection artwork
	# again on every scale change. Within the atlas, only placement changes.
	if live_cast and native_draw_target != null and shape.size() == 8 and shape[0] == "head" and shape[7]:
		native_draw_target.submit_group(self, callback, [shape, opacity, head_atlas.texture], placement)
		return true
	# Keep production pose and clipping. Profile paints have their own
	# silhouette and cannot use the three-quarter source. The native key
	# must never hit an original scalable-mesh cache entry.
	if native_draw_target != null and opacity == 1.0 and not sprite_bytes.is_empty() and shape.size() == 6 and not shape[5]:
		var facing = "back" if shape[4] else "front"
		var key = ""
		if shape[0] == "torso":
			key = "shirt-%s-%s-%s" % [shape[1], facing, shape[2]]
		elif shape[0] == "apparel" and shape[3]:
			key = "apron-%s-%s" % [shape[1], facing]
		if not key.is_empty():
			var sprite = _sprite(key)
			if not sprite.is_empty():
				native_draw_target.submit_group(self, _sprite_command.bind(key, sprite), [["asset-body", key], opacity], placement)
				return true
	return super.retain_native_body_group(callback, shape, placement)

# Live cast shares the native painter slots and the same pick tree. A rig
# follows the model identity. A slot may change owners at any depth crossing.
var live_cast := false
var cast := {}
var presented := 0
var original := 0
var reused := 0
var fallbacks := {}
var witness_frame := -1
var cast_frames := 0
var retained_world := 0
var cap_meshes := {}
var cap_hits := 0

# Same scalable coverage and premultiplied contour as ellipse(), without
# rebuilding the local circle or looking up the raster matrix at each joint.
func _cap(point: Vector2, radius: Vector2, tint: Color):
	var cached = cap_meshes.get(tint)
	var mesh
	if cached == null:
		mesh = ellipse_geometry.get_scalable_mesh(_ellipse_vertices(Vector2.ZERO, radius), radius, tint)
		if mesh == null:
			ellipse(point, radius, tint)
			return
		cap_meshes[tint] = [mesh, radius]
	else:
		if cached[1] != radius:
			ellipse(point, radius, tint)
			return
		mesh = cached[0]
		cap_hits += 1
	native_draw_target.submit_shape(&"retained_aa_mesh", [mesh], Transform2D(0, point))

func _segment(start: Vector2, finish: Vector2, tint: Color, width: float):
	var direction := finish - start
	var line_frame := Transform2D(direction.angle(), start)
	var scale_px := art_stroke_scale(native_draw_target.get_global_transform_with_canvas() * line_frame)
	var end := Vector2(direction.length(), 0)
	if scale_px > 1.0:
		line_frame = line_frame.scaled_local(Vector2.ONE / scale_px)
		end *= scale_px
		width *= scale_px
	native_draw_target.submit_shape(&"draw_line", [Vector2.ZERO, end, tint, width, true], line_frame)


class Rig extends "res://scripts/rendering/directional_character_art.gd":
	var seen := -1
	var last_slot := 0
	var revision := -1
	var joints := [null, null, null]
	var endpoints := [null, null, null]
	var shoe_layers := [[], []]
	var basis := Transform2D.IDENTITY

	func footwear(foot: Vector2, near: bool, axis: Vector2):
		var slot = a.native_draw_target
		var i := int(near)
		var layer = shoe_layers[i]
		var start: int = slot.shape_cursor
		# Shoe outlines and accents have one local origin. Keep the actual
		# submitted commands, including AA widths. Never reuse across owners,
		# changed axes, missing revisions, or a changed raster basis.
		if not layer.is_empty() and layer[0] == axis and layer[1] == back and layer[2] == start:
			var point: Vector2 = origin + (foot + axis * 1.5)
			for j in range(start, layer[3]):
				var child = slot.shapes[j]
				if child.position != point:
					child.position = point
			slot.shape_cursor = layer[3]
			a.reused += 1
			return
		shoe(foot, near, axis)
		shoe_layers[i] = []
		var expected := Transform2D(0, origin + (foot + axis * 1.5))
		for j in range(start, slot.shape_cursor):
			if slot.shapes[j].transform.origin != expected.origin:
				return
		if slot.shape_cursor > start:
			shoe_layers[i] = [axis, back, start, slot.shape_cursor]

	func pair_inside(start: Vector2, finish: Vector2, width: float) -> bool:
		var transform: Transform2D = a.native_draw_target.get_global_transform_with_canvas()
		var safe: Rect2 = a.get_viewport_rect().grow(-(width * transform.x.length() + 5.0))
		return safe.has_point(transform * start) and safe.has_point(transform * finish)

	func limb(index: int, start: Vector2, finish: Vector2, color: String, width: float):
		var tint := Color(color)
		var radius := Vector2.ONE * width * .5
		a._segment(start, finish, tint, width)
		if a.persistent and pair_inside(start, finish, width):
			var source = a.cap_meshes.get(tint)
			if source == null:
				var mesh = a.ellipse_geometry.get_scalable_mesh(a._ellipse_vertices(Vector2.ZERO, radius), radius, tint)
				if mesh != null:
					source = [mesh, radius]
					a.cap_meshes[tint] = source
			if source != null and source[1] == radius and a.native_draw_target.has_meta(&"resident"):
				var pair: MultiMesh = joints[index]
				if pair == null:
					pair = MultiMesh.new()
					pair.transform_format = MultiMesh.TRANSFORM_2D
					pair.instance_count = 2
					joints[index] = pair
				if pair.mesh != source[0]:
					pair.mesh = source[0]
				# Preserve the authored endpoints and skip identical GPU writes.
				var previous = endpoints[index]
				if previous == null or previous[0] != start or previous[1] != finish:
					var bounds := Rect2(start, Vector2.ZERO).expand(finish).grow(5.0 + width)
					pair.custom_aabb = AABB(Vector3(bounds.position.x, bounds.position.y, -1), Vector3(bounds.size.x, bounds.size.y, 2))
					pair.set_instance_transform_2d(0, Transform2D(0, start))
					pair.set_instance_transform_2d(1, Transform2D(0, finish))
					endpoints[index] = [start, finish]
				var slot = a.native_draw_target
				var child = slot._child_at_cursor(slot.CafeShape)
				if child.draw_method != &"draw_multimesh" or child.draw_arguments[0] != pair:
					child.configure(&"draw_multimesh", [pair, null], Transform2D.IDENTITY)
					child.material = a.cap_material
				slot.shape_cursor += 1
				# Preserve sibling positions at the viewport boundary. The second
				# endpoint receives an empty list until it needs its own draw.
				var spare = slot._child_at_cursor(slot.CafeShape)
				if spare.draw_method != &"":
					spare.configure(&"", [], Transform2D.IDENTITY)
				slot.shape_cursor += 1
				a.pairs += 1
				return
		a._cap(start, radius, tint)
		a._cap(finish, radius, tint)

	func present(artist, at: Vector2, species: int, away: bool, walking: bool, phase: float, staff: bool, opts: Dictionary) -> Vector2:
		a = artist
		var slot = a.native_draw_target
		seen = slot.generation
		var outer: Transform2D = slot.get_global_transform_with_canvas()
		outer.origin = Vector2.ZERO
		if last_slot != slot.get_instance_id() or revision != slot.painted_revision or revision + 1 != slot.paint_revision or basis != outer:
			shoe_layers = [[], []]
		basis = outer
		last_slot = slot.get_instance_id()
		revision = slot.paint_revision
		back = away
		var seat := clampf(opts.seat_mix, 0, 1)
		var weight := 0.0 if opts.get("dismounting", false) else clampf(opts.get("blend", 1.0 if walking else 0.0), 0, 1) * (1.0 - seat)
		swing = (sin(phase * TAU) * 2.0 if walking else 0.0) * weight
		var legs := leg_pose(opts, walking, phase, back)
		var cooking := staff and str(opts.action) == "cooking"
		if cooking:
			legs = CookingPose.apply_body_weight(legs, opts.cooking_elapsed, LEG_LENGTH, opts.cooking_remaining, opts.cooking_strength)
		origin = at + legs.body
		var far := Vector2(-6, -26.5) if back else Vector2(6, -26.5)
		var near := Vector2(7, -24) if back else Vector2(-7, -24)
		var relaxed: bool = not walking and seat < .01 and opts.payload == "none" and opts.action in ["idle", "standby", "blocked"]
		var far_tip := far + (Vector2.DOWN if relaxed else Vector2(-1 - swing, 10).normalized()) * 10.5
		var goal := near + Vector2(1 + swing, 10)
		if relaxed:
			goal = near + Vector2.DOWN
		elif opts.action == "standby":
			goal = near + Vector2(3, 8 + sin(opts.progress * TAU) * .4)
		var tip := near + (goal - near).normalized() * 10.5
		var work := {}
		var overlay: bool = opts.get("reach_overlay", false)
		var hide: bool = opts.get("hide_reach", false)
		if cooking:
			if opts.get("cooking_grip", false):
				work = CookingPose.grip_pose(near, far, opts.reach - origin, opts.cooking_elapsed, opts.cooking_remaining, opts.cooking_strength)
			else:
				work = CookingPose.pose(near, opts.reach - origin, opts.cooking_elapsed, opts.cooking_remaining, opts.cooking_strength)
				work.use_near = true
			tip = work.hand if work.use_near else near + Vector2.DOWN * 10.5
		var cleaning := {}
		var shadow := "b77d42" if species == 1 else "ded2b0"
		if opts.action in ["sweeping", "mopping"]:
			cleaning = CleaningPose.floor_pose(near, far, opts.reach - origin + Vector2(3, -3), back, opts.progress, opts.action == "sweeping")
			tip = cleaning.near_hand
			if opts.action == "sweeping":
				far_tip = cleaning.far_hand
		elif not cooking and opts.payload != "none":
			var grip: Vector2 = opts.get("carry_hand", carry_anchor(back))
			tip = near + (grip - near).normalized() * 10.5
		if overlay:
			if not hide:
				if work.use_near:
					CookingPose.draw(a, origin, work, FUR[species], shadow)
				else:
					far_overlay_paw(work.shoulder, work.elbow, shadow, 3.7, species)
					far_overlay_paw(work.elbow, work.hand, shadow, 3.7, species)
					ellipse(work.hand, Vector2(1.6, 1.6), FUR[species])
			a = null
			return origin + tip
		a._cap(origin + (Vector2(2 * seat, 2) - legs.body), Vector2(10, 3.1), Color(.37, .42, .29, .12))
		var waiter: bool = staff and opts.role == "waiter"
		if waiter:
			waiter_tablet.update(true, opts.role, opts.action, opts.payload, opts.tool, opts.progress, back, near, far)
			if back:
				waiter_tablet.draw_case(a, origin)
		if back and not cleaning.is_empty():
			a._draw_floor_tools(origin, cleaning, opts.action, opts.payload)
			if opts.action == "sweeping":
				ellipse(far_tip, Vector2(2, 2), shadow)
		if cooking and not work.use_near:
			CookingPose.draw(a, origin, work, shadow, shadow)
		else:
			limb(0, origin + far, origin + (far + (far_tip - far).normalized() * 10.5), shadow, 4.4)
		limb(1, origin + legs.far_hip, origin + legs.far_foot, "938b6c", 3.8)
		footwear(legs.far_foot, false, legs.far_axis)
		limb(2, origin + legs.near_hip, origin + legs.near_foot, "a19774", 4.1)
		retain_body_part("torso", species, opts.shirt, staff)
		footwear(legs.near_foot, true, legs.near_axis)
		retain_body_part("apparel", species, opts.shirt, staff)
		if waiter:
			waiter_tablet.draw_strap(a, origin)
			if not back:
				waiter_tablet.draw_case(a, origin)
		if not cooking or not work.use_near:
			paw(near, tip, FUR[species], 4.8)
		elif not hide:
			CookingPose.draw(a, origin, work, FUR[species], shadow)
		if not cleaning.is_empty():
			if not back:
				a._draw_floor_tools(origin, cleaning, opts.action, opts.payload)
				if opts.action == "sweeping":
					ellipse(far_tip, Vector2(2, 2), shadow)
			ellipse(tip, Vector2(2.1, 2.1), FUR[species])
		elif not cooking and opts.payload != "none":
			a._action_prop(origin, opts.get("carry_hand", carry_anchor(back)), opts.action, opts.progress, opts.payload, opts.tool, tip, tip)
		a._draw_head(origin, species, back, opts.blink, opts.chef_hat, opts.action == "blocked", 3 if back else 0)
		a = null
		return origin + tip

static func _supports(opts: Dictionary, staff: bool) -> bool:
	if opts.has("appearance") or opts.has("headwear") or opts.has("held_item") or opts.has("drink_pickup") or opts.has("pickup_grip"):
		return false
	if opts.action == "cooking":
		return staff and opts.role == "chef" and opts.has_all(["cooking_elapsed", "cooking_remaining", "cooking_strength"])
	if opts.get("reach_overlay", false) or opts.get("hide_reach", false):
		return false
	if opts.action in ["sweeping", "mopping"]:
		return opts.payload in ["none", "trash"]
	if opts.tool != "none":
		return false
	if opts.payload in ["plate", "covered_plate", "drink", "dishes"]:
		return opts.action in ["walking", "idle", "serving", "placing_plate", "collecting"]
	return opts.payload == "none" and opts.action in ["idle", "walking", "standby", "blocked", "ordering", "waiting_meal", "waiting_drink"]

func _paint_native_character(p: Vector2, id: int, staff: bool, moving: bool, species: int, away: bool, phase: float, action: String, progress: float, reach: Vector2, payload: String, options: Dictionary) -> Dictionary:
	if (live_cast and native_draw_target != null and use_local_character_geometry
			and opacity == 1.0 and use_retained_ellipse_geometry and _stroke_raster_scale > 0
			and _supports(options, staff)):
		var cooking: bool = options.action == "cooking"
		var layer := int(options.get("reach_overlay", false)) if options.has("reach_overlay") else 2
		var key := Vector3i(id, int(staff), layer)
		var rig: Rig = cast.get(key)
		if rig == null:
			rig = Rig.new()
			if sprite_bytes.has("tablet-front"):
				rig.waiter_tablet = Tablet.new()
			cast[key] = rig
		var tip := rig.present(self, p, species, away, moving, phase, staff, options)
		var carry: Vector2 = rig.origin + options.get("carry_hand", DirectionalCharacter.carry_anchor(away))
		witness_frame = native_draw_target.generation
		presented += 1
		return {"id":id, "staff":staff, "action":action, "progress":progress, "payload":payload,
			"arm_length":12.0 if cooking else 10.5, "leg_length":9.5, "limb_segments":2 if cooking else 1, "target_error":tip.distance_to(reach),
			"prop_target_error":carry.distance_to(reach), "pickup_pose":{}, "washing_pose":{}, "drop_pose":{},
			"dining_pose":{}, "payment_pose":{}, "payment_target_error":-1.0, "lean":0.0}
	if live_cast:
		original += 1
		fallbacks[action] = int(fallbacks.get(action, 0)) + 1
	return super._paint_native_character(p, id, staff, moving, species, away, phase, action, progress, reach, payload, options)

# The model supplies identity. Depth only determines a position among
# siblings, as in the replay painter. Keep anonymous slots separate so
# a wall or vehicle can never take over an articulated subtree.
var persistent := false
var residents := {}
var anonymous := {}
var ring_packet := []
var relocations := 0
# Traffic uses the same resident meshes and the same conservative margin
# as CafeShape. Leave its reserved painter order intact when outside the
# viewport, so entry or exit never shifts later world or character commands.
var vehicle_bounds := {}
var skipped_vehicles := 0

func draw_scaled_contours(mesh: ArrayMesh, ground: Vector2, scale: float):
	if (persistent and scale > 0 and canvas_stream.active and not game.editing
			and _presentation_offset == Vector2.ZERO and canvas_stream.transform == Transform2D.IDENTITY
			and get_global_transform_with_canvas() == Transform2D.IDENTITY):
		if not vehicle_bounds.has(mesh):
			if vehicle_bounds.size() >= 64:
				vehicle_bounds.clear()
			var box := mesh.get_aabb()
			vehicle_bounds[mesh] = Rect2(box.position.x, box.position.y, box.size.x, box.size.y)
		var local: Rect2 = vehicle_bounds[mesh]
		var rect := Rect2(ground + local.position * scale, local.size * scale)
		if not rect.grow(6.0).intersects(get_viewport_rect(), true):
			canvas_stream.cursor += 1
			skipped_vehicles += 1
			return
	super.draw_scaled_contours(mesh, ground, scale)

var station_id := -1
var station_hits := 0
var batches := 0

func _identity(shape: Array):
	match shape[0]:
		"bus", "shelter-back", "shelter-front":
			# One fixed stop in ExteriorEnvironment.draw_props. Keep the
			# two roof cuts separate when pedestrians cross under them.
			return shape[0]
		"character":
			var pose: Dictionary = shape[12]
			var layer := 2 if not pose.has("reach_overlay") else int(pose.reach_overlay)
			return Vector3i(shape[2], int(shape[3]), layer)
		"furniture":
			return Vector3i(int(shape[2].id), 2, int(shape[1] == "chair_back"))
		"station-part":
			if station_id >= 0:
				return [station_id, shape[1]]
		"staff-ground-ring":
			return Vector3i(shape[1], 3, 0)
	return null

func _place_resident(node: Node2D, order: int):
	if node.draw_order == order:
		return
	var old: int = node.draw_order
	if native_object_nodes.get(old) == node:
		native_object_nodes.erase(old)
	var before := node.get_index()
	var low := 0
	var high := get_child_count()
	while low < high:
		var mid := (low + high) >> 1
		if int(get_child(mid).get_meta(&"native_painter_order", -1)) <= order:
			low = mid + 1
		else:
			high = mid
	var target := low - int(low > before)
	if target != before:
		move_child(node, target)
		relocations += 1
	node.set_meta(&"native_painter_order", order)
	if _painter_order_frame == canvas_stream.frame_id and _painter_orders.size() == get_child_count():
		_painter_orders.remove_at(before)
		_painter_orders.insert(target, order)
	node.draw_order = order

func _restore_slot(order: int):
	var current = native_object_nodes.get(order)
	if current != null and current.has_meta(&"resident"):
		if anonymous.has(order):
			native_object_nodes[order] = anonymous[order]
		else:
			native_object_nodes.erase(order)

func _bind_resident(shape: Array) -> bool:
	var order: int = canvas_stream.cursor
	var key = _identity(shape)
	if key == null:
		return false
	var node = residents.get(key)
	if node != null and node.generation == canvas_stream.frame_id:
		return false
	var current = native_object_nodes.get(order)
	if current != null and not current.has_meta(&"resident"):
		anonymous[order] = current
	if node == null:
		node = NativeDrawNode.new()
		node.set_meta(&"resident", key)
		_insert_native_canvas_child(node, order)
		node.draw_order = order
		residents[key] = node
	else:
		_place_resident(node, order)
	native_object_nodes[order] = node
	return true

func _release_absent():
	for key in residents.keys():
		var node = residents[key]
		if node.generation >= canvas_stream.frame_id - 60:
			continue
		if native_object_nodes.get(node.draw_order) == node:
			native_object_nodes.erase(node.draw_order)
		residents.erase(key)
		node.queue_free()

func _ring_batch():
	if ring_packet.is_empty():
		var mesh = preload("res://scripts/rendering/ordered_pocket_triangles.gd").new()
		for arc in StaffGroundRing._geometry:
			var colors := PackedColorArray()
			colors.resize(arc.size())
			colors.fill(Color(1, 1, 1, .82))
			mesh.append_triangles(arc, colors, Geometry2D.triangulate_polygon(arc))
		ring_packet = [mesh.indices, mesh.vertices, mesh.colors]
	native_draw_target.submit_shape(&"ordered_triangles", ring_packet, Transform2D.IDENTITY)
	batches += 1

# Keep authored triangle order. Index ranges are independent visibility
# units, never sorted by center, clipped or sampled as a different texture.
class GroundRanges extends "res://scripts/rendering/cafe_background_cache.gd":
	const RANGE := 6144
	var built := -1
	var packets := []
	var total := 0
	var submitted := 0
	var last_view := Rect2()
	var last_scale := -1.0

	func clear_ranges():
		for packet in packets:
			RenderingServer.free_rid(packet[0])
		packets.clear()
		total = 0
		built = -1
		last_scale = -1.0

	func release():
		clear_ranges()
		super.release()

	func _notification(what):
		if what == NOTIFICATION_PREDELETE:
			for packet in packets:
				RenderingServer.free_rid(packet[0])

	func _partition(index: int, paving: Mesh):
		var source = meshes[index]
		if source.get_surface_count() != 1:
			return
		var data: Array = source.surface_get_arrays(0)
		var elements: PackedInt32Array = data[Mesh.ARRAY_INDEX]
		if elements.size() <= RANGE:
			return
		var parent: RID = geometry_items[index]
		RenderingServer.canvas_item_clear(parent)
		if index == 1:
			RenderingServer.canvas_item_add_mesh(parent, paving.get_rid(), Transform2D.IDENTITY, Color.WHITE)
		for start in range(0, elements.size(), RANGE):
			var ids := elements.slice(start, mini(start + RANGE, elements.size()))
			var low := ids[0]
			var high := low
			for id in ids:
				low = mini(low, id)
				high = maxi(high, id)
			for n in ids.size():
				ids[n] -= low
			var arrays := []
			arrays.resize(Mesh.ARRAY_MAX)
			for channel in [Mesh.ARRAY_VERTEX, Mesh.ARRAY_TEX_UV, Mesh.ARRAY_COLOR]:
				arrays[channel] = data[channel].slice(low, high + 1)
			arrays[Mesh.ARRAY_INDEX] = ids
			var edge := 1.0
			for offset in arrays[Mesh.ARRAY_TEX_UV]:
				edge = maxf(edge, maxf(absf(offset.x), absf(offset.y)) + 1.0)
			var part := ArrayMesh.new()
			part.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays, [], {}, Mesh.ARRAY_FLAG_USE_2D_VERTICES)
			var box := part.get_aabb()
			var bounds := Rect2(box.position.x, box.position.y, box.size.x, box.size.y)
			var item := _new_item(parent, packets.size())
			RenderingServer.canvas_item_set_material(item, material.get_rid())
			RenderingServer.canvas_item_set_custom_rect(item, true, Rect2(-100000, -100000, 200000, 200000))
			RenderingServer.canvas_item_add_mesh(item, part.get_rid())
			packets.append([item, part, bounds, edge, true, ids.size()])
			total += ids.size()
		meshes[index] = null

	func update(artist, landed_origin = null, presentation_offset = Vector2.ZERO) -> bool:
		var cached := super.update(artist, landed_origin, presentation_offset)
		if not used:
			return cached
		if built != rebuilds:
			clear_ranges()
			# Layer 1 has the original pavement under its AA commands.
			for index in [0, 1, 2]:
				_partition(index, artist.ground_art.pavement_mesh)
			built = rebuilds
		var view: Rect2 = artist.get_viewport_rect()
		view.position -= artist.origin + presentation_offset
		if view == last_view and previous_scale == last_scale:
			return cached
		last_view = view
		last_scale = previous_scale
		submitted = 0
		for packet in packets:
			var screen := Rect2(packet[2].position * previous_scale, packet[2].size * previous_scale)
			var active := screen.grow(packet[3]).intersects(view, true)
			if active != packet[4]:
				RenderingServer.canvas_item_set_visible(packet[0], active)
				packet[4] = active
			if active:
				submitted += packet[5]
		return cached
