extends Node2D
## A procedural shape keeps Godot's original rasterization and cached _draw.
## Moving its parent or changing its transform does not rebuild its geometry.
static var floor_blend: CanvasItemMaterial
static var aa_materials = {}
static var aa_shader: Shader
static var contour_shader: Shader
var contour_material: ShaderMaterial
var contour_scale = -1.0
var generation: int = -1
var draw_method: StringName
var draw_arguments: Array = []
var paint_revision: int = 0
var painted_revision: int = -1


func configure(method: StringName, arguments: Array, placement: Transform2D) -> void:
	if method == &"retained_aa_mesh":
		var geometry_changed = (
			draw_method != method or draw_arguments.is_empty() or draw_arguments[0] != arguments[0]
		)
		var width = float(arguments[1]) if arguments.size() > 1 else .7
		if not aa_materials.has(width):
			if aa_shader == null:
				aa_shader = preload("res://shaders/retained_aa_geometry.gdshader")
			var created = ShaderMaterial.new()
			created.shader = aa_shader
			created.set_shader_parameter("stroke_width", width)
			aa_materials[width] = created
		# CanvasItem.set_material does not skip an unchanged resource: it queues
		# a render-tree update and a property-list notification on every call.
		if material != aa_materials[width]:
			material = aa_materials[width]
		if geometry_changed:
			var bounds = arguments[0].get_aabb()
			RenderingServer.canvas_item_set_custom_rect(
				get_canvas_item(),
				true,
				(
					Rect2(
						Vector2(bounds.position.x, bounds.position.y),
						Vector2(bounds.size.x, bounds.size.y)
					)
					. grow(5.0)
				)
			)
	elif method == &"scaled_contours":
		var geometry_changed = (
			draw_method != method or draw_arguments.is_empty() or draw_arguments[0] != arguments[0]
		)
		if contour_material == null:
			if contour_shader == null:
				contour_shader = preload("res://shaders/retained_contours.gdshader")
			contour_material = ShaderMaterial.new()
			contour_material.shader = contour_shader
		if material != contour_material:
			material = contour_material
		var scale_changed = contour_scale != arguments[1]
		if scale_changed:
			contour_scale = arguments[1]
			contour_material.set_shader_parameter("geometry_scale", contour_scale)
		if geometry_changed or scale_changed:
			var bounds = arguments[0].get_aabb()
			var rect = (
				Rect2(
					Vector2(bounds.position.x, bounds.position.y) * contour_scale,
					Vector2(bounds.size.x, bounds.size.y) * contour_scale
				)
				. grow(5.0)
			)
			RenderingServer.canvas_item_set_custom_rect(get_canvas_item(), true, rect)
		arguments = [arguments[0]]
	elif method == &"draw_texture_rect_region" and arguments[0] is ViewportTexture and arguments[0].has_meta(&"opening_floor"):
		# A transparent SubViewport has already weighted its AA pixels by
		# coverage. Applying source alpha a second time darkens the edges.
		if floor_blend == null:
			floor_blend = CanvasItemMaterial.new()
			floor_blend.blend_mode = CanvasItemMaterial.BLEND_MODE_PREMULT_ALPHA
		if material != floor_blend:
			RenderingServer.canvas_item_set_custom_rect(get_canvas_item(), false)
			material = floor_blend
	elif material != null:
		material = null
		RenderingServer.canvas_item_set_custom_rect(get_canvas_item(), false)
	if transform != placement:
		transform = placement
	if draw_method != method or draw_arguments != arguments:
		draw_method = method
		# Callers close outlines by appending to the same packed vertex array
		# after submitting its fill. Own the array snapshot, or the cached fill
		# changes too and appears dirty on every following frame. Godot's deep
		# array copy preserves Resource identities while isolating packed arrays.
		draw_arguments = arguments.duplicate(true)
		paint_revision += 1
		queue_redraw()
	show()


func _draw() -> void:
	if draw_method in [&"scaled_contours", &"retained_aa_mesh"]:
		draw_mesh(presentation_mesh(draw_arguments[0]), null)
	elif draw_method == &"scalable_polyline":
		draw_polyline(draw_arguments[0], draw_arguments[1], draw_arguments[2], true)
	elif draw_method == &"scalable_line":
		draw_line(draw_arguments[0], draw_arguments[1], draw_arguments[2], draw_arguments[3], true)
	elif draw_method in [&"ordered_triangles", &"wall_solid_quads"]:
		RenderingServer.canvas_item_add_triangle_array(
			get_canvas_item(), draw_arguments[0], draw_arguments[1], draw_arguments[2]
		)
	elif draw_method != &"":
		callv(draw_method, draw_arguments)
	painted_revision = paint_revision

# Only change the final draw command. Merging, CPU picking and other readers
# still use the original triangle list. Never retain mutable vertex streams.
static var strips_enabled := OS.has_feature("web") and "--strip-ellipses" in OS.get_cmdline_user_args()

static func presentation_mesh(mesh: Mesh) -> Mesh:
	if not strips_enabled or not mesh is ArrayMesh or mesh.has_meta("retained_dynamic"):
		return mesh
	if mesh.has_meta(&"presentation_strip"):
		var cached = mesh.get_meta(&"presentation_strip")
		return cached if cached is Mesh else mesh
	if mesh.get_surface_count()!=1 or mesh.surface_get_primitive_type(0)!=Mesh.PRIMITIVE_TRIANGLES or mesh.surface_get_array_index_len(0)<600:
		return mesh
	var arrays = mesh.surface_get_arrays(0)
	var ids: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
	var strip := PackedInt32Array()
	for i in range(0,ids.size(),3):
		var odd := strip.size()%2
		var first := ids[i+odd]
		var second := ids[i+1-odd]
		if i==0 or strip[-2]!=first or strip[-1]!=second:
			if i>0:
				strip.append(strip[-1])
				strip.append(first)
			strip.append(first)
			strip.append(second)
		strip.append(ids[i+2])
	if strip.size()>=ids.size():
		mesh.set_meta(&"presentation_strip",false)
		return mesh
	arrays[Mesh.ARRAY_INDEX] = strip
	var result := ArrayMesh.new()
	result.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLE_STRIP, arrays, [], {}, Mesh.ARRAY_FLAG_USE_2D_VERTICES)
	mesh.set_meta(&"presentation_strip",result)
	return result
