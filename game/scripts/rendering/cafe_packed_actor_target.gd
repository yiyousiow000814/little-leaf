extends Node2D
## Compiles authored actor shapes into ordered indexed parts. There are no
## drawable leaf nodes. The artist uses this target only while compiling a packet.

const Outline = preload("res://scripts/rendering/ordered_pocket_triangles.gd")
const Strokes = preload("res://scripts/rendering/retained_aa_strokes.gd")
const PoseShader = preload("res://shaders/packed_actor_pose.gdshader")
const TABLE_WIDTH := 1024
const MAX_POSE_BYTES := 16 * 1024 * 1024

class Geometry:
	var points: PackedVector2Array
	var colors: PackedColorArray
	var uv: PackedVector2Array
	var indices: PackedInt32Array

class Actor:
	var stop_at := 0
	var visual: Array
	var layout: Array
	var reference: Array[PackedVector2Array]
	var dynamic: PackedByteArray
	var mesh: ArrayMesh
	var upload: PackedByteArray
	var offset := 0
	var capacity := 0

class Slot extends Node2D:
	var item := RenderingServer.canvas_item_create()
	var mesh: ArrayMesh
	var frame := -1

	func _notification(what: int) -> void:
		if what == NOTIFICATION_PREDELETE:
			RenderingServer.free_rid(item)

var paint_opacity := 1.0
var contact_progress := NAN
var contacts: Array = []
var _source_textures: Array[Texture2D] = []
var _atlas: ImageTexture
var _origins: Array[Vector2] = []
var _atlas_size: Vector2
var _white: Vector2
var _table := ImageTexture.new()
var _image := Image.new()
var _material := ShaderMaterial.new()
var _rows := 0
var _packet: Array[Geometry] = []
var _supported := true
var _mesh_surfaces: Dictionary = {}
var _aa_vertices: Dictionary = {}
var _rigid_bodies: Dictionary = {}
var _actors: Dictionary[String, Actor] = {}
var _slots: Dictionary[int, Slot] = {}
var _vertices := PackedByteArray()
var _visible_pages: Dictionary[int, PackedByteArray] = {}
var _free_pages: Dictionary[int, Array] = {}
var _page_tail := 0
var _frame := 0
var accepted := 0
var missed := 0
var upload_bytes := 0

func begin(head: Texture2D, moving: Texture2D) -> bool:
	_frame += 1
	_visible_pages.clear()
	accepted = 0
	missed = 0
	upload_bytes = 0
	if head == null or moving == null:
		return false
	if _source_textures == [head, moving]:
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
	_source_textures = [head, moving]
	if _rows == 0:
		_rows = 1
		_table.set_image(Image.create_empty(TABLE_WIDTH, 1, false, Image.FORMAT_RGF))
	_material.shader = PoseShader
	_material.set_shader_parameter("pose_table", _table)
	_actors.clear()
	_rigid_bodies.clear()
	_free_pages.clear()
	_page_tail = 0
	for slot in _slots.values():
		slot.mesh = null
	return true

func finish() -> void:
	for order in _slots.keys():
		var slot: Slot = _slots[order]
		if slot.visible != (slot.frame == _frame):
			slot.visible = slot.frame == _frame
		if slot.frame < _frame - 120:
			_slots.erase(order)
			slot.queue_free()
	if _frame % 120 == 0:
		for key in _actors.keys():
			if _actors[key].stop_at < _frame:
				_release_page(_actors[key])
				_actors.erase(key)
	if _visible_pages.is_empty():
		return
	_vertices.clear()
	var offsets := _visible_pages.keys()
	offsets.sort()
	for offset: int in offsets:
		_vertices.resize(offset)
		_vertices.append_array(_visible_pages[offset])
	var rows := maxi(_rows, nearest_po2(ceili(float(_vertices.size()) / (TABLE_WIDTH * 8))))
	_vertices.resize(TABLE_WIDTH * rows * 8)
	upload_bytes = _vertices.size()
	_image.set_data(TABLE_WIDTH, rows, false, Image.FORMAT_RGF, _vertices)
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


func present(artist: Node2D, key: String, shape: Array, placement: Transform2D, paint: Callable) -> bool:
	var actor: Actor = _actors.get(key)
	if actor == null:
		actor = Actor.new()
		_actors[key] = actor
	actor.stop_at = _frame + 120
	var visual := [shape, placement.x, placement.y]
	if actor.visual != visual:
		transform = placement
		_packet.clear()
		_supported = true
		artist.paint_native_object(self, paint)
		if not _supported or _packet.is_empty() or not _compact(actor):
			actor.mesh = null
			actor.visual.clear()
			missed += 1
			return false
		actor.visual = visual
	if actor.mesh == null:
		return false
	var order: int = artist.canvas_stream.cursor
	var slot: Slot = _slots.get(order)
	if slot == null:
		slot = Slot.new()
		artist._insert_native_canvas_child(slot, order)
		RenderingServer.canvas_item_set_parent(slot.item, slot.get_canvas_item())
		RenderingServer.canvas_item_set_material(slot.item, _material.get_rid())
		RenderingServer.canvas_item_set_default_texture_filter(slot.item, RenderingServer.CANVAS_ITEM_TEXTURE_FILTER_LINEAR)
		_slots[order] = slot
	artist.canvas_stream.cursor += 1
	slot.frame = _frame
	if slot.transform != placement:
		slot.transform = placement
	if slot.mesh != actor.mesh:
		RenderingServer.canvas_item_clear(slot.item)
		RenderingServer.canvas_item_add_mesh(slot.item, actor.mesh.get_rid(), Transform2D.IDENTITY, Color.WHITE, _atlas.get_rid())
		slot.mesh = actor.mesh
	if not actor.upload.is_empty():
		_visible_pages[actor.offset] = actor.upload
	accepted += 1
	return true

func _compact(actor: Actor) -> bool:
	var layout := []
	for part in _packet:
		layout.append([part.points.size(), part.colors, part.uv, part.indices])
	var rebuild := actor.mesh == null or actor.layout != layout
	if rebuild:
		actor.layout = layout
		actor.reference.clear()
		actor.dynamic.clear()
		actor.dynamic.resize(_packet.size())
		for part in _packet:
			actor.reference.append(part.points)
	actor.upload.clear()
	for i in _packet.size():
		var points := _packet[i].points
		if actor.dynamic[i] == 0 and actor.reference[i] != points:
			actor.dynamic[i] = 1
			rebuild = true
		if actor.dynamic[i] == 1:
			actor.upload.append_array(points.to_byte_array())
	if actor.upload.size() > actor.capacity:
		_release_page(actor)
		var capacity := nearest_po2(actor.upload.size())
		var free: Array = _free_pages.get(capacity, [])
		if free.is_empty():
			if _page_tail + capacity > MAX_POSE_BYTES:
				return false
			actor.offset = _page_tail
			_page_tail += capacity
		else:
			actor.offset = free.pop_back()
		actor.capacity = capacity
		rebuild = true
	if not rebuild:
		return true
	var positions := PackedVector2Array()
	var uv := PackedVector2Array()
	var colors := PackedColorArray()
	var indices := PackedInt32Array()
	var dynamic_index := actor.offset >> 3
	for i in _packet.size():
		var part := _packet[i]
		var base := positions.size()
		for index in part.indices:
			indices.append(base + index)
		colors.append_array(part.colors)
		uv.append_array(part.uv)
		if actor.dynamic[i] == 1:
			for j in part.points.size():
				positions.append(Vector2(-65537 - dynamic_index, 0))
				dynamic_index += 1
		else:
			positions.append_array(part.points)
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = positions
	arrays[Mesh.ARRAY_COLOR] = colors
	arrays[Mesh.ARRAY_TEX_UV] = uv
	arrays[Mesh.ARRAY_INDEX] = indices
	actor.mesh = ArrayMesh.new()
	actor.mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays, [], {}, Mesh.ARRAY_FLAG_USE_2D_VERTICES)
	actor.mesh.custom_aabb = AABB(Vector3(-220, -220, -1), Vector3(440, 440, 2))
	return true

func _release_page(actor: Actor) -> void:
	if actor.capacity > 0:
		if not _free_pages.has(actor.capacity):
			_free_pages[actor.capacity] = []
		_free_pages[actor.capacity].append(actor.offset)
		actor.capacity = 0
		actor.offset = 0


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

func submit_body(artist: Node2D, paint: Callable, key: Array, placement: Transform2D) -> bool:
	if not placement.x.is_equal_approx(Vector2.RIGHT) or not placement.y.is_equal_approx(Vector2.DOWN):
		return false
	var template: Array[Geometry] = []
	if _rigid_bodies.has(key):
		template = _rigid_bodies[key]
	else:
		var outer_packet := _packet
		var outer_transform: Transform2D = artist._art_transform
		_packet = []
		artist._set_art_matrix(Transform2D.IDENTITY)
		paint.call()
		artist._set_art_matrix(outer_transform)
		template = _packet
		_packet = outer_packet
		if _supported:
			if _rigid_bodies.size() >= 96:
				_rigid_bodies.clear()
			_rigid_bodies[key] = template
	for part in template:
		var translated := Geometry.new()
		translated.points = placement * part.points
		translated.uv = part.uv
		translated.colors = part.colors
		translated.indices = part.indices
		_packet.append(translated)
	return true


func uses_scalable_body() -> bool:
	return false

func _rigid_key_supported() -> bool:
	return false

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
				_mesh_surfaces[stamp] = mesh.surface_get_arrays(0)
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
