extends RefCounted
## Retained world geometry. The vertex shader scales centerlines,
## while preserving the reference renderer's screen-space antialias offsets.
const Original = preload("res://scripts/rendering/cafe_background_native.gd")
const Neighborhood = preload("res://scripts/world/exterior_environment.gd")
const Outline = preload("res://scripts/rendering/ordered_pocket_triangles.gd")
const Strokes = preload("res://scripts/rendering/retained_aa_strokes.gd")
var fallback = Original.new()
var canvas = RID()
var screen_canvas = RID()
var geometry_items: Array[RID] = []
var meshes: Array[ArrayMesh] = []
var material: ShaderMaterial
var signature = []
var rebuilds = 0
var command_count = 0
var used = false
var previous_scale = -1.0
var previous_grass: Mesh
# The opening camera only moves vertically. Reject whole primitives outside
# a conservative horizontal band, including screen-space AA and blade bend.
# Promote once to the full field before a wider view can see the boundary.
const BAND = 1280.0
var bounded := OS.has_feature("web") and not "--full-background-review" in OS.get_cmdline_user_args()
var visible_grass: Mesh

func _in_band(points: PackedVector2Array) -> PackedVector2Array:
	var result = PackedVector2Array()
	for i in range(0, points.size(), 2):
		if absf(points[i].x) <= BAND + 32.0:
			result.append(points[i])
			result.append(points[i + 1])
	return result


class Painter:
	extends RefCounted
	var origin = Vector2.ZERO
	var tile = Vector2(39, 19.5)
	var zoom = 1.0
	var ui_scale = 1.0
	var opacity = 1.0
	var valid = true
	var limit := INF
	var full = Outline.new()
	var center = Outline.new()

	func iso(x, z, h = 0.0):
		return Vector2((x - z) * 39, (x + z) * 19.5 - h)

	func get_viewport_rect():
		return Rect2(-100000, -100000, 200000, 200000)

	func render_bounds_visible(bounds):
		return bounds.end.x >= -limit and bounds.position.x <= limit

	func col(value):
		var color = Color(value) if value is String else value
		color.a *= opacity
		return color

	func poly(points: Array, value):
		var vertices = PackedVector2Array(points)
		var valid_full = full.append_contour(vertices, col(value), .7)
		var valid_center = center.append_contour(vertices, col(value), 0.0)
		valid = valid and valid_full and valid_center

	func line(a: Vector2, b: Vector2, value, width = 1.0):
		if minf(a.x, b.x) > limit or maxf(a.x, b.x) < -limit:return
		var solid = Strokes.new()
		var zero = Strokes.new()
		solid.add_line(a, b, col(value), width)
		zero.add_line(a, b, col(value), 0.0)
		full.append_triangles(solid.vertices, solid.colors, solid.indices)
		center.append_triangles(zero.vertices, zero.colors, zero.indices)

	func multiline(points: PackedVector2Array, value, width: float):
		for index in range(0, points.size(), 2):
			line(points[index], points[index + 1], value, width)

	func mesh() -> ArrayMesh:
		if not valid or full.vertices.size() != center.vertices.size():
			return null
		var offsets = PackedVector2Array()
		for index in range(full.vertices.size()):
			offsets.append(full.vertices[index] - center.vertices[index])
		var arrays = []
		arrays.resize(Mesh.ARRAY_MAX)
		arrays[Mesh.ARRAY_VERTEX] = center.vertices
		arrays[Mesh.ARRAY_TEX_UV] = offsets
		arrays[Mesh.ARRAY_COLOR] = full.colors
		arrays[Mesh.ARRAY_INDEX] = full.indices
		var result = ArrayMesh.new()
		if not center.vertices.is_empty():
			result.add_surface_from_arrays(
				Mesh.PRIMITIVE_TRIANGLES, arrays, [], {}, Mesh.ARRAY_FLAG_USE_2D_VERTICES
			)
		# Vertex expansion happens in the shader. Culling must include all legal
		# camera scales rather than relying on the unscaled mesh AABB.
		result.custom_aabb = AABB(Vector3(-100000, -100000, -1), Vector3(200000, 200000, 2))
		return result


func _new_item(parent: RID, index: int) -> RID:
	var item = RenderingServer.canvas_item_create()
	RenderingServer.canvas_item_set_parent(item, parent)
	RenderingServer.canvas_item_set_draw_index(item, index)
	return item


func hide():
	if terrain_quad.is_valid():RenderingServer.canvas_item_set_visible(terrain_quad,false)
	cached_floor = false
	fallback.hide()
	if canvas.is_valid():
		RenderingServer.canvas_item_set_visible(canvas, false)
	if screen_canvas.is_valid():
		RenderingServer.canvas_item_set_visible(screen_canvas, false)
	used = false


func release():
	_clear_plants()
	if tile_item.is_valid():RenderingServer.free_rid(tile_item);tile_item = RID()
	if terrain_quad.is_valid():RenderingServer.free_rid(terrain_quad);terrain_quad = RID()
	fallback.release()
	for item in geometry_items:
		RenderingServer.free_rid(item)
	geometry_items.clear()
	meshes.clear()
	if canvas.is_valid():
		RenderingServer.free_rid(canvas)
		canvas = RID()
	if screen_canvas.is_valid():
		RenderingServer.free_rid(screen_canvas)
		screen_canvas = RID()
	signature = []
	used = false
	previous_scale = -1.0
	previous_grass = null
	visible_grass = null
	material = null


func _notification(what):
	if what == NOTIFICATION_PREDELETE:
		for item in geometry_items:
			RenderingServer.free_rid(item)
		if canvas.is_valid():
			RenderingServer.free_rid(canvas)
		if screen_canvas.is_valid():
			RenderingServer.free_rid(screen_canvas)


func update(artist, landed_origin = null, presentation_offset = Vector2.ZERO) -> bool:
	if (
		artist.material != null
		or artist.use_parent_material
		or artist.self_modulate != Color.WHITE
		or artist.clip_children != CanvasItem.CLIP_CHILDREN_DISABLED
		or artist.light_mask != 1
		or artist.visibility_layer != 1
		or artist.y_sort_enabled
		or not artist.use_batched_ground
		or not artist.use_grass_mesh
		or artist.get_global_transform_with_canvas() != Transform2D.IDENTITY
		or artist._art_transform != Transform2D(0, presentation_offset)
	):
		hide()
		return fallback.update(artist, landed_origin, presentation_offset)
	fallback.hide()
	var size = artist.get_viewport_rect().size
	artist.prepare_grass(size)
	var pitch: float = artist.tile.x / 39.0
	var dx: float = artist.origin.x + presentation_offset.x
	if bounded and (pitch <= 0 or maxf(absf(dx), absf(size.x - dx)) + 32.0 > BAND * pitch):
		bounded = false
	var key = [
		bounded,
		artist._parking_owned(),
		artist.ui_scale,
		artist.opacity,
		size,
		artist.grass_mesh,
		artist.ground_art.pavement_mesh
	]
	if not canvas.is_valid():
		canvas = _new_item(artist.get_canvas_item(), -1)
		RenderingServer.canvas_item_set_draw_behind_parent(canvas, true)
		screen_canvas = _new_item(artist.get_canvas_item(), -2)
		RenderingServer.canvas_item_set_draw_behind_parent(screen_canvas, true)
		var shader = preload("res://shaders/retained_contours.gdshader")
		material = ShaderMaterial.new()
		material.shader = shader
		for index in range(3):
			var item = _new_item(canvas, index)
			RenderingServer.canvas_item_set_material(item, material.get_rid())
			RenderingServer.canvas_item_set_custom_rect(
				item, true, Rect2(-100000, -100000, 200000, 200000)
			)
			geometry_items.append(item)
	if signature != key:
		var ground = Painter.new()
		ground.limit = BAND if bounded else INF
		ground.ui_scale = artist.ui_scale
		ground.opacity = artist.opacity
		Neighborhood.draw_ground(ground, artist._parking_owned())
		var paving = Painter.new()
		paving.limit = ground.limit
		paving.ui_scale = artist.ui_scale
		for index in range(2):
			paving.multiline(
				artist.ground_art.pavement_edges[index],
				artist.ground_art.PAVEMENT_COLORS[index],
				.7
			)
		paving.multiline(artist.ground_art.pavement_grid, Color("c7cbae"), .7)
		var crossing = Painter.new()
		crossing.ui_scale = artist.ui_scale
		crossing.opacity = artist.opacity
		Neighborhood.draw_crossing(crossing, artist._parking_owned())
		var next_meshes: Array[ArrayMesh] = [ground.mesh(), paving.mesh(), crossing.mesh()]
		if null in next_meshes:
			hide()
			return fallback.update(artist, landed_origin, presentation_offset)
		meshes = next_meshes
		for index in range(3):
			RenderingServer.canvas_item_clear(geometry_items[index])
			if index == 1:
				RenderingServer.canvas_item_add_mesh(
					geometry_items[index],
					artist.ground_art.pavement_mesh.get_rid(),
					Transform2D.IDENTITY,
					Color.WHITE
				)
			if meshes[index].get_surface_count() > 0:
				RenderingServer.canvas_item_add_mesh(geometry_items[index], meshes[index].get_rid())
		RenderingServer.canvas_item_clear(screen_canvas)
		RenderingServer.canvas_item_add_rect(
			screen_canvas, Rect2(Vector2.ZERO, size), Color("c6d5ad")
		)
		if bounded:
			visible_grass = preload("res://scripts/rendering/exterior_grass_art.gd").make_mesh(
				_in_band(artist._grass_left), _in_band(artist._grass_right), artist.opacity
			)
		else:
			visible_grass = artist.grass_mesh
		signature = key.duplicate()
		rebuilds += 1
		command_count = 6
	var scale = artist.tile.x / 39.0
	if previous_scale != scale:
		material.set_shader_parameter("geometry_scale", scale)
	if not terrain_quad.is_valid():
		RenderingServer.canvas_item_set_transform(canvas, Transform2D(0, artist.origin + presentation_offset))
	# Grass uses its original world-space tapered mesh, including its original
	# scale-dependent feather. Keep it outside the screen-width shader.
	if previous_scale != scale or previous_grass != visible_grass:
		RenderingServer.canvas_item_clear(canvas)
		RenderingServer.canvas_item_add_mesh(
			canvas,
			visible_grass.get_rid(),
			Transform2D(0, Vector2.ONE * scale, 0, Vector2.ZERO),
			Color.WHITE
		)
		previous_scale = scale
		previous_grass = visible_grass
	RenderingServer.canvas_item_set_visible(canvas, true)
	RenderingServer.canvas_item_set_visible(screen_canvas, true)
	if is_instance_valid(terrain):
		_opening(artist,size,presentation_offset,scale)
		if terrain_quad.is_valid():RenderingServer.canvas_item_set_visible(terrain_quad,true)
		else:RenderingServer.canvas_item_set_transform(canvas, Transform2D(0, artist.origin + presentation_offset))
	used = true
	return true

# Render only invariant layers. Street actors and the shelter remain between
# ground and floor. Furniture, wall occlusion, moving customers and HUD stay live.
var terrain: SubViewport
var tiles: SubViewport
var terrain_quad := RID()
var tile_item := RID()
var bake_key := []
var bake_count := 0
var top_padding := 0
var band_size := Vector2i.ZERO
var tile_rect := Rect2()
var baked_frame := -1
var cached_floor := false

# The review profile can keep an exact, viewport-sized copy at the settled
# camera. A camera move, zoom, edit or resize returns to live rendering.
var settled_review := false

func prepare_opening(owner, settled := false):
	if "--live-ground-review" in OS.get_cmdline_user_args():return
	var size := Vector2i(owner.get_viewport().get_visible_rect().size)
	settled_review = settled
	top_padding = 0 if settled else ceili(size.y * 1.16) + 2
	if size.x <= 0 or size.y <= 0 or size.x > 4096 or size.y+top_padding > 4096 or size.x*(2*size.y+top_padding)>8000000:return
	terrain = _layer(owner, Vector2i(size.x,size.y+top_padding),false)
	band_size = size
	tiles = _layer(owner,Vector2i(2,2),true)
	tiles.get_texture().set_meta(&"opening_floor",true)
	tile_item = _new_item(tiles.world_2d.canvas,0)

func _layer(owner, pixels: Vector2i, transparent: bool) -> SubViewport:
	var layer := SubViewport.new()
	layer.disable_3d = true
	layer.transparent_bg = transparent
	layer.world_2d = World2D.new()
	layer.size = pixels
	layer.render_target_update_mode = SubViewport.UPDATE_DISABLED
	owner.add_child(layer)
	return layer

func end_opening(artist):
	_clear_plants()
	if terrain_quad.is_valid():
		RenderingServer.canvas_item_set_parent(canvas,artist.get_canvas_item())
		RenderingServer.canvas_item_set_parent(screen_canvas,artist.get_canvas_item())
		RenderingServer.free_rid(terrain_quad)
		terrain_quad = RID()
		# The full meshes are still resident. Restore just the flat backdrop
		# so the hand-off cannot trigger a geometry rebuild on its first frame.
		RenderingServer.canvas_item_clear(screen_canvas)
		RenderingServer.canvas_item_add_rect(screen_canvas,Rect2(Vector2.ZERO,artist.get_viewport_rect().size),Color("c6d5ad"))
	if tile_item.is_valid():
		RenderingServer.free_rid(tile_item)
		tile_item = RID()
	for layer in [terrain,tiles]:
		if is_instance_valid(layer):layer.queue_free()
	terrain = null
	tiles = null
	cached_floor = false
	bake_key.clear()

func _opening(artist,size:Vector2,offset:Vector2,scale:float):
	cached_floor = false
	if not is_instance_valid(terrain):return
	var intro = artist.game.cafe_intro
	var shift:Vector2 = intro.render_offset(size)
	var base:Vector2 = artist.origin + (offset-shift)
	var ground = artist.ground_art
	if not bake_key.is_empty() and base.distance_to(bake_key[1])<.001:
		base = bake_key[1]
	var plant_mode := not "--live-plants" in OS.get_cmdline_user_args()
	var retain_plants = plant_mode and shift == Vector2.ZERO and artist.canvas_stream.active and artist.use_native_object_nodes
	var key = [rebuilds,base,scale,ground.floor_rebuilds,retain_plants,artist.zoom]
	var invalidated = settled_review and not bake_key.is_empty() and key!=bake_key
	if band_size!=Vector2i(size) or invalidated or (not settled_review and not intro.preparing and not intro.web_active):
		end_opening(artist)
		return
	if key!=bake_key:
		# During startup, final viewport insets can change after the first draw.
		# Refill both layers before presenting a changed projection.
		if terrain_quad.is_valid():
			RenderingServer.free_rid(terrain_quad)
			RenderingServer.canvas_item_clear(tile_item)
		bake_key = key
		bake_count += 1
		if retain_plants and top_padding>0:
			top_padding = 0
			terrain.size = band_size
		var padding := Vector2(0,top_padding)
		terrain_quad = _new_item(artist.get_canvas_item(),-2)
		RenderingServer.canvas_item_set_draw_behind_parent(terrain_quad,true)
		RenderingServer.canvas_item_set_parent(screen_canvas,terrain.world_2d.canvas)
		RenderingServer.canvas_item_set_parent(canvas,terrain.world_2d.canvas)
		RenderingServer.canvas_item_clear(screen_canvas)
		RenderingServer.canvas_item_add_rect(screen_canvas,Rect2(Vector2.ZERO,terrain.size),Color("c6d5ad"))
		RenderingServer.canvas_item_set_transform(canvas,Transform2D(0,base+padding))
		RenderingServer.canvas_item_add_texture_rect(terrain_quad,Rect2(-padding,terrain.size),terrain.get_texture().get_rid())
		_clear_plants()
		if retain_plants:
			plant_translation = base + padding - artist.origin
			collecting_plants = true
			Neighborhood.draw_planting(artist)
			collecting_plants = false
			plants_ready = true
		terrain.render_target_update_mode = SubViewport.UPDATE_ONCE
		# Only allocate the occupied bounds, including ground above the final
		# viewport which is visible earlier in the descent. Snap the texture
		# offset to whole pixels, not the world anchor or camera motion.
		var bounds: AABB = ground.floor_mesh.get_aabb()
		var low := (base + Vector2(bounds.position.x,bounds.position.y)*scale).floor()-Vector2(4,4)
		var high := (base + Vector2(bounds.end.x,bounds.end.y)*scale).ceil()+Vector2(4,4)
		tile_rect = Rect2(low,high-low).intersection(Rect2(-padding,Vector2(terrain.size)))
		if not tile_rect.has_area() or ground.floor_cells.is_empty():
			tile_rect = Rect2()
			RenderingServer.canvas_item_set_transform(terrain_quad,Transform2D(0,shift))
			return
		tiles.size = Vector2i(tile_rect.size)
		RenderingServer.canvas_item_set_transform(tile_item,Transform2D(0,Vector2.ONE*scale,0,base-tile_rect.position))
		RenderingServer.canvas_item_add_mesh(tile_item,ground.floor_mesh.get_rid())
		ground._prepare_ordered_floor(scale)
		var lines = ground._ordered_floor
		if not lines.indices.is_empty():
			RenderingServer.canvas_item_add_triangle_array(tile_item,lines.indices,lines.vertices,lines.colors)
		tiles.render_target_update_mode = SubViewport.UPDATE_ONCE
		baked_frame = Engine.get_frames_drawn()
	RenderingServer.canvas_item_set_transform(terrain_quad,Transform2D(0,shift))
	cached_floor = tile_rect.has_area() and Engine.get_frames_drawn()>baked_frame

# Keep the original meshes and screen-space contour shader. These plants
# precede every elevated prop, person and vehicle in the world painter.
var collecting_plants := false
var plants_ready := false
var plant_translation := Vector2.ZERO
var plant_shapes := []

func add_plant(mesh:ArrayMesh,ground:Vector2,scale:float):
	var shape = preload("res://scripts/rendering/cafe_shape_2d.gd").new()
	terrain.add_child(shape)
	shape.configure(&"scaled_contours",[mesh,scale],Transform2D(0,ground+plant_translation))
	plant_shapes.append(shape)

func _clear_plants():
	for shape in plant_shapes:
		if is_instance_valid(shape):
			shape.hide()
			shape.queue_free()
	plant_shapes.clear()
	plants_ready = false
