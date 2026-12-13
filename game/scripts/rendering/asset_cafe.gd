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

# The generic ground picker deliberately rejects unknown materials. Narrow
# this exception to our own full-texture commands, retaining the original
# presented-frame checks, bilinear alpha threshold and parent modulation.
class SpritePicker extends "res://scripts/rendering/cafe_character_pick_geometry.gd":
	var surface: CanvasItemMaterial

	func _node_hit(node: Node2D, screen: Vector2, opacity: float, images: Dictionary) -> int:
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
	candidate.layouts = data.layouts
	candidate.sprite_bytes = data.get("sprites", {})
	var pixels := 0
	for source in candidate.sprite_bytes.values():
		pixels += source.size.x * source.size.y
	if candidate.sprite_bytes.size() > 75 or pixels > 30000000:
		candidate.free()
		return null
	candidate.premult.blend_mode = CanvasItemMaterial.BLEND_MODE_PREMULT_ALPHA
	if not candidate.sprite_bytes.is_empty():
		var picker := SpritePicker.new()
		picker.surface = candidate.premult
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
	if not shape.is_empty() and shape[0] == "staff-ground-ring" and sprite_bytes.has("ring"):
		var ring := _sprite("ring")
		if not ring.is_empty():
			return super.retain_native_local_object(_sprite_command.bind("ring", ring), ["asset-ring", shape[1]], placement)
	return super.retain_native_local_object(callback, shape, placement)

func _paint_furniture_body(part: String, d: Dictionary, rotation: int, variant: String, art_kind: String = "") -> void:
	if native_draw_target != null and part == "item" and d.kind == "register" and opacity == 1.0 and not sprite_bytes.is_empty():
		var state = CheckoutArt.register_visual_state(self, int(d.id))
		var phase = "recent" if state.recent else ("paying" if state.light == "e2c973" else "idle")
		var key = "register-%s-%s" % [int(d.rot), phase]
		var sprite = _sprite(key)
		if not sprite.is_empty():
			_sprite_command(key, sprite)
			return
	super._paint_furniture_body(part, d, rotation, variant, art_kind)

func retain_native_body_group(callback: Callable, shape: Array, placement: Transform2D) -> bool:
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
