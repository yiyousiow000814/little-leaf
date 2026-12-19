extends "res://scripts/rendering/guest_cue_presenter.gd"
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
var cap_material := ShaderMaterial.new()
var pairs := 0
# Preserve primitive-line half precision when the native accents join a
# color8 contour. The submitted mesh keeps its actual coverage in local
# coordinates so the picker can query that same topology without a shader.
var bundled := false
# llvmpipe changes edge coverage on projected shadows and compiled shoes.
# Choose once at setup. Keep the original scalable shadow and shoe commands.
var native_edges := false
var shoe_count := 0
var shoe_surface := ShaderMaterial.new()
const SHOE_SHADER = """
shader_type canvas_item;
void vertex() {
	if (UV.x > 6.0) {
		vec3 step_size = exp2(floor(log2(max(COLOR.rgb,vec3(0.001)))) - 10.0);
		COLOR.rgb = floor(COLOR.rgb/step_size)*step_size;
	} else {
		VERTEX += UV * 0.7;
	}
	UV = vec2(0.0);
}
"""

func _join_shoe(packet: Array):
	if packet[0].size() != 1:
		return null
	var segment = packet[0][0]
	var data = segment[0].surface_get_arrays(0)
	var vertices: PackedVector2Array = data[Mesh.ARRAY_VERTEX]
	var uv: PackedVector2Array = data[Mesh.ARRAY_TEX_UV]
	var indices: PackedInt32Array = data[Mesh.ARRAY_INDEX]
	var colors: PackedColorArray = data[Mesh.ARRAY_COLOR]
	# CPU picking uses the same opaque core, AA offsets and ordered line
	# triangles. Never infer ownership from a raster rectangle.
	if segment[1] != .7:
		return null
	var visible := vertices.duplicate()
	for i in vertices.size():
		visible[i] += uv[i]*segment[1]
	for entry in packet[1]:
		var line := LinePacket.new()
		var args = entry.draw_arguments
		line.add_line(args[0],args[1],args[2],args[3])
		for id in line.indices:
			indices.append(id+vertices.size())
		vertices.append_array(line.vertices)
		visible.append_array(line.vertices)
		colors.append_array(line.colors)
		for i in line.vertices.size():
			uv.append(Vector2(8,0))
	data[Mesh.ARRAY_VERTEX]=vertices
	data[Mesh.ARRAY_TEX_UV]=uv
	data[Mesh.ARRAY_INDEX]=indices
	data[Mesh.ARRAY_COLOR]=colors
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,data,[],{},Mesh.ARRAY_FLAG_USE_2D_VERTICES)
	mesh.set_meta(&"pick", [visible,colors,indices])
	return mesh


# The generic ground picker deliberately rejects unknown materials. Narrow
# this exception to our own full-texture commands, retaining the original
# presented-frame checks, bilinear alpha threshold and parent modulation.
class SpritePicker extends "res://scripts/rendering/cafe_character_pick_geometry.gd":
	var caps: ShaderMaterial
	var shoes: ShaderMaterial

	func command_hit(method:StringName,args:Array,point:Vector2,opacity:float,transform:Transform2D,material:Material,images:Dictionary)->int:
		if method==&"draw_mesh" and args[0].has_meta(&"work_palm"):
			# Keep the procedural hit regions, including the original AA edge.
			var outline:Array=args[0].get_meta(&"work_palm")
			var fill:=super.command_hit(&"draw_colored_polygon",[outline[0],args[3],PackedVector2Array(),null],point,opacity,transform,material,images)
			if fill!=CLEAR:return fill
			return super.command_hit(&"draw_polyline",[outline[1],args[3],.7,true],point,opacity,transform,material,images)
		if method == &"ordered_triangles" and args.size() == 6:
			for center in args[3]:
				if args[5].a * opacity > ALPHA and point.distance_to(center) <= args[4]:
					return HIT
			return CLEAR
		return super.command_hit(method,args,point,opacity,transform,material,images)

	func _node_state(node: Node2D, state: int) -> int:
		state = super._node_state(node, state)
		if node.get_script() == Native and node.has_meta(&"atlas_prefix"):
			state = hash([state,node.get_meta(&"atlas_prefix")])
		if node.get_script() == Native and node.has_meta(&"frame_sprite"):
			var sprite: Sprite2D = node.appearance[2]
			state = hash([state,sprite.visible,sprite.transform,sprite.texture,sprite.region_rect,sprite.offset,sprite.modulate,sprite.self_modulate,sprite.get_meta(&"opening",Transform2D.IDENTITY)])
		if node.visible and node.get_script() == Shape and node.draw_method == &"draw_multimesh":
			var mm: MultiMesh = node.draw_arguments[0]
			state = hash([state, mm.mesh, mm.get_instance_transform_2d(0), mm.get_instance_transform_2d(1)])
		return state

	func _node_hit(node: Node2D, screen: Vector2, opacity: float, images: Dictionary) -> int:
		if node.get_script() == Native and node.has_meta(&"atlas_prefix") and node.is_visible_in_tree():
			var prefix: Array = node.get_meta(&"atlas_prefix")
			if node.paint_revision != node.painted_revision:return UNKNOWN
			if prefix[0] == node.draw_count:
				var world := node.get_global_transform_with_canvas()
				var alpha := opacity * node.modulate.a * node.self_modulate.a
				for command in prefix[1]:
					var at: Transform2D = world * command[0]
					if not at.is_finite() or is_zero_approx(at.determinant()):return UNKNOWN
					var result := _texture_hit(command[1],at.affine_inverse()*screen,alpha,images)
					if result != CLEAR:return result
		if node.get_script() == Native and node.has_meta(&"frame_sprite"):
			var sprite: Sprite2D = node.appearance[2]
			if not sprite.is_visible_in_tree():return CLEAR
			var cell = node.appearance[1]
			var local := node.get_global_transform_with_canvas()
			if not local.is_finite() or is_zero_approx(local.determinant()) or sprite.texture != cell.texture or sprite.region_rect != cell.region:return UNKNOWN
			var alpha := opacity * node.modulate.a * node.self_modulate.a * sprite.modulate.a * sprite.self_modulate.a
			var point := local.affine_inverse() * screen
			if sprite.has_meta(&"opening"):
				var opening: Transform2D = sprite.get_meta(&"opening")
				if (opening*point).length_squared() > 1.0:return CLEAR
			return HIT if cell.sample_alpha(point) * alpha > ALPHA else CLEAR
		if shoes != null and node.get_script() == Shape and node.material == shoes:
			if not node.is_visible_in_tree():
				return CLEAR
			var frame := node.get_global_transform_with_canvas()
			if node.paint_revision != node.painted_revision or node.draw_method != &"draw_mesh" or not frame.is_finite() or is_zero_approx(frame.determinant()):
				return UNKNOWN
			if node.draw_arguments.size() != 2 or not node.draw_arguments[0].has_meta(&"pick"):
				return UNKNOWN
			var packet = node.draw_arguments[0].get_meta(&"pick")
			return _triangles_hit(packet[0],packet[1],packet[2],frame.affine_inverse()*screen,opacity*node.modulate.a*node.self_modulate.a)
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
		return super._node_hit(node, screen, opacity, images)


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
	candidate.persistent = true
	candidate.compiled = ProjectSettings.get_setting("little_leaf/render/compiled", false)
	candidate.background_cache = GroundRanges.new()
	candidate.background_cache.compiled = candidate.compiled
	candidate.native_edges = RenderingServer.get_video_adapter_name().to_lower().begins_with("llvmpipe")
	candidate.packets_enabled = candidate.compiled and ProjectSettings.get_setting("little_leaf/render/packets", false)
	candidate.bundled = candidate.packets_enabled and ProjectSettings.get_setting("little_leaf/render/bundled", false)
	if candidate.packets_enabled:
		candidate.ellipse_geometry = CompactEllipses.new()
		candidate.background_cache.discard_source = true
	if data.has("frames"):
		if not data.frames is Dictionary:
			candidate.free()
			return null
		candidate.frame_library = Frames.new()
		if not candidate.frame_library.load_pack(data.frames):
			candidate.free()
			return null
	if data.has("frame_parts"):
		if not data.frame_parts is Array:
			candidate.free()
			return null
		candidate.frame_parts = data.frame_parts
	if candidate.frame_parts.is_empty() and candidate.frame_library == null:
		candidate.frame_parts = ["bookshelf","divider","lamp","plant","chair_seat","chair_back"]
	var traffic_hash = ProjectSettings.get_setting("little_leaf/render/traffic_sha256","")
	var path := "res://traffic.bin"
	if not traffic_hash is String or traffic_hash.length()!=64 or not FileAccess.file_exists(path) or FileAccess.get_sha256(path)!=traffic_hash:
		candidate.free()
		return null
	if candidate.frame_library == null:candidate.frame_library = Frames.new()
	var source := FileAccess.open(path,FileAccess.READ)
	var traffic = source.get_var(false) if source else null
	if not traffic is Dictionary or not candidate.frame_library.load_pack(traffic,true):
		candidate.free()
		return null
	candidate.layouts = data.layouts
	var picker := SpritePicker.new()
	candidate.cap_material.shader = preload("res://shaders/retained_aa_geometry.gdshader")
	candidate.cap_material.set_shader_parameter("stroke_width", .7)
	picker.caps = candidate.cap_material
	if candidate.bundled and not candidate.native_edges:
		candidate.shoe_surface.shader = Shader.new()
		candidate.shoe_surface.shader.code = SHOE_SHADER
		picker.shoes = candidate.shoe_surface
	candidate.character_pick_geometry = picker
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
	if live_world and _live_supported():return
	_drop_world()
	_select_layout()
	traffic_cursor = 0
	if frame_library != null and is_instance_valid(game):
		_sync_frame_inventory()
	super._draw()
	if compiled:
		previous_unit = ui_scale * zoom
	if live_cast or frame_library != null:
		cast_frames += 1
		if cast_frames % 60 == 0:
			if persistent:
				_release_absent()
			for key in cast.keys():
				if cast[key].seen < canvas_stream.frame_id - 60:
					cast.erase(key)

# The live camera and layout are constant throughout one sorted draw.
# A row stays bound until the authoritative wall or attachment snapshot changes.
var wall_commands := {}
var checked_projection := false

func _submit_current_plane(row: Dictionary):
	_submit_plane(row, projected)

func _select_layout() -> void:
	checked_projection = false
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
		wall_commands.clear()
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
				if not bundled or not checked_projection:
					checked_projection = true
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
				if bundled and not wall_commands.has(row.index):
					wall_commands[row.index] = _submit_current_plane.bind(row)
				var paint: Callable = wall_commands[row.index] if bundled else _submit_plane.bind(row, projected)
				if retain_native_local_object(paint, key, _art_transform):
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

func _equipment(key: String, at: Vector2, frame := Transform2D.IDENTITY) -> bool:
	if native_draw_target == null or opacity != 1.0:
		return false
	if frame_library != null:
		var cell = frame_library.cells.get("rig/"+key)
		if cell != null:
			var xf: Transform2D = native_command_transform * Transform2D(0,at) * frame
			_actor_texture(cell,cell.bounds,cell.region,Color.WHITE,xf)
			frame_pose_layers += 1
			return true
	return false

func retain_native_local_object(callback: Callable, shape: Array, placement: Transform2D) -> bool:
	if persistent and use_native_object_nodes and canvas_stream.active and not shape.is_empty():
		if frame_library != null and shape[0] == "staff-ground-ring" and opacity == 1.0:
			var ring_cell = frame_library.cells.get("ring")
			if ring_cell != null:
				_present_layer(["ring",shape[1]],ring_cell,placement)
				frame_rings += 1
				return true
			_fallback_frame("ring")
		if game.editing or not _bind_resident(shape):
			_restore_slot(canvas_stream.cursor)
			return super.retain_native_local_object(callback, shape, placement)
		if (directional_character is AtlasPose and shape[0] == "character" and opacity == 1.0
				and shape[8] in ["idle","ordering","walking","standby","waiting_meal","waiting_drink"]
				and _supports(shape[12],shape[3]) and shape[12].role != "waiter"):
			# Atlas-only poses are independent of camera scale. Still invalidate
			# on every pose input including blink, reach and contact clocks.
			var owner = native_object_nodes[canvas_stream.cursor]
			# Seated guests waiting empty-handed never extend an arm toward
			# the table. Camera roundoff changes reach, which is still used
			# by contact diagnostics. Keep all other pose inputs in the key.
			if (not shape[3] and not shape[4] and shape[8] in ["ordering","waiting_meal","waiting_drink"]
					and shape[11]=="none" and shape[12].seat_mix==1.0
					and owner.appearance.size()==2 and owner.appearance[1]==frame_library
					and not owner.appearance[0].is_read_only()
					and owner.paint_revision==owner.painted_revision and owner.contacts.size()==1
					and owner.has_meta(&"rest_contacts")):
				var previous: Array = owner.appearance[0]
				previous[10] = shape[10]
				previous[12].reach = shape[10]
				var anchors: Transform2D = owner.get_meta(&"rest_contacts")
				owner.contacts[0].target_error = anchors.x.distance_to(shape[10])
				owner.contacts[0].prop_target_error = anchors.y.distance_to(shape[10])
				owner.paint = callback
			# Moving, empty-handed atlas actors have a private motion sample
			# or a guest copy. Keep one immutable pose for paint and comparison.
			# Seated contact updates above still need their own writable snapshot.
			var transfer:bool=(shape[4] and shape[11]=="none" and shape[8] in ["idle","walking"]
					and (is_same(_submission_pose,shape[12]) or _native_indoor_guest_call))
			if transfer:
				shape[12].make_read_only()
				shape.make_read_only()
			var direct:=Callable()
			if transfer and not live_cast and _stride_allowed(shape[12]):
				direct=_paint_resident_stride
			owner.configure(self,callback,[shape,frame_library],placement,transfer,direct)
			owner.generation = canvas_stream.frame_id
			_next_objects.append(owner)
			canvas_stream.cursor += 1
			return true
		if compiled and shape[0] == "character" and _quiet_packet(shape, callback, placement):
			return true
		if (compiled and shape[0] == "furniture" and shape[2].kind == "table" and shape[4] == "basic"
				and opacity == 1.0 and furniture_art.expanded_parts_enabled and furniture_art._can_cache(self)
				and _stroke_raster_scale > 0.0 and _stroke_raster_scale <= 1.0 and use_retained_ellipse_geometry):
			# Below the one-pixel stroke threshold the table atlas, vase,
			# flowers and outlines are all in local coordinates.
			var owner = native_object_nodes[canvas_stream.cursor]
			var key = [shape, furniture_art.static_atlas.texture]
			if owner.appearance == key:
				fast_slots += 1
			owner.configure(self, callback, key, placement)
			owner.generation = canvas_stream.frame_id
			_next_objects.append(owner)
			canvas_stream.cursor += 1
			return true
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
		if shape[0] == "staff-ground-ring":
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
	return super.retain_native_local_object(callback, shape, placement)

func _chair_layer(rear: bool, turn: int):
	furniture_art._cached_part(self, "chair_back" if rear else "chair_seat", Vector2.ZERO, turn)

func _present_static_furniture(part: String, d: Dictionary, rotation: int, art_kind: String) -> void:
	if (bundled and not game.editing and use_native_object_nodes and canvas_stream.active
			and d.kind == art_kind and (art_kind == "chair" or art_kind == "table")
			and opacity == 1.0 and furniture_art.expanded_parts_enabled
			and _reuse_dining_layer(part, d, rotation)):
		return
	super._present_static_furniture(part, d, rotation, art_kind)

func _reuse_dining_layer(part: String, d: Dictionary, rotation: int) -> bool:
	# Inspect the actual painted snapshot before allocating a callback or key.
	# Seat direction and vase position can change without a layout edit.
	var rear := part == "chair_back"
	var id := int(d.id)
	var key := Vector3i(id, 2, int(rear))
	var node = residents.get(key)
	if (node == null or node.generation == canvas_stream.frame_id or not node.visible
			or node.paint_revision != node.painted_revision or node.modulate != self_modulate
			or node.light_mask != light_mask or node.visibility_layer != visibility_layer):
		return false
	var previous: Array = node.appearance
	if (previous.size() != 2 or previous[1] != furniture_art.static_atlas.texture
			or _dining_style(id, _drawing_furniture_variant(d)) != "basic" or not furniture_art._can_cache(self)):
		return false
	var layer: Array = previous[0]
	if d.kind == "chair":
		if (layer.size() != 3 or layer[0] != "chair-atlas" or layer[1] != rear
				or layer[2] != (rotation if rear else _chair_rotation(d))):
			return false
		retained_world += 1
	else:
		if (not use_retained_ellipse_geometry or _stroke_raster_scale <= 0.0 or _stroke_raster_scale > 1.0
				or layer.size() != 6 or layer[0] != "furniture" or layer[1] != part
				or layer[2] != d or layer[3] != rotation or layer[4] != "basic" or layer[5] != _table_vase_point(id)):
			return false
		fast_slots += 1
	var order: int = canvas_stream.cursor
	if node.draw_order != order or native_object_nodes.get(order) != node:
		_assign_resident(key, node, order)
	if node.transform != _art_transform:
		node.transform = _art_transform
	node.generation = canvas_stream.frame_id
	_next_objects.append(node)
	canvas_stream.cursor += 1
	return true

func _paint_furniture_body(part: String, d: Dictionary, rotation: int, variant: String, art_kind: String = "") -> void:
	if variant == "retro_single" and d.kind in ["chair", "table"]:
		var turn := _chair_rotation(d) if d.kind == "chair" and part != "chair_back" else rotation
		RetroDining.layer(d.kind, part == "chair_back", turn).paint(self, Vector2.ZERO)
		return
	var previous := station_id
	if persistent:
		station_id = int(d.get("id", -1))
	if frame_library != null:_count_legacy("item/" + str(d.kind) + "/" + part)
	super._paint_furniture_body(part, d, rotation, variant, art_kind)
	station_id = previous

func retain_native_body_group(callback: Callable, shape: Array, placement: Transform2D) -> bool:
	# The parent selects the atlas or the original inspection artwork
	# again on every scale change. Within the atlas, only placement changes.
	if live_cast and native_draw_target != null and shape.size() == 8 and shape[0] == "head" and shape[7]:
		native_draw_target.submit_group(self, callback, [shape, opacity, head_atlas.texture], placement)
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


class ShoeCommands extends RefCounted:
	var commands := []
	var use_local_character_geometry = true
	var canvas_stream = {"active": true}
	func art_local_begin(_offset):
		return Transform2D.IDENTITY
	func art_local_end(_saved):
		pass
	func rounded_poly(points, r, color):
		var smooth := PackedVector2Array()
		for i in points.size():
			var v: Vector2 = points[i]
			var prev: Vector2 = points[posmod(i - 1, points.size())]
			var next: Vector2 = points[(i + 1) % points.size()]
			var start := v + (prev - v).normalized() * minf(r, v.distance_to(prev) * .3)
			var end := v + (next - v).normalized() * minf(r, v.distance_to(next) * .3)
			for k in 6:
				var t := float(k) / 5.0
				smooth.append((1-t)*(1-t)*start + 2*(1-t)*t*v + t*t*end)
		commands.append({"transform": Transform2D.IDENTITY, "draw_method": &"draw_colored_polygon", "draw_arguments": [smooth, Color(color), PackedVector2Array(), null]})
		smooth.append(smooth[0])
		commands.append({"transform": Transform2D.IDENTITY, "draw_method": &"scalable_polyline", "draw_arguments": [smooth, Color(color), .7]})
	func line(start, finish, color, width):
		commands.append({"transform": Transform2D.IDENTITY, "draw_method": &"scalable_line", "draw_arguments": [start, finish, Color(color), width]})

class Rig extends "res://scripts/rendering/directional_character_art.gd":
	var seen := -1
	var last_slot := 0
	var revision := -1
	var contact_tip := Vector2.ZERO
	var joints := [null, null, null, null]
	var endpoints := [null, null, null, null]
	var shoe_layers := [[], []]
	var basis := Transform2D.IDENTITY
	var screen := Transform2D.IDENTITY
	var viewport := Rect2()

	func footwear(foot: Vector2, near: bool, axis: Vector2):
		var slot = a.native_draw_target
		var first: int = slot.shape_cursor
		_paint_foot(foot, near, axis)
		if not a.bundled:
			return
		# Fill, outline and up to two accents own four consecutive slots.
		# A joined mesh must not consume the next limb or torso's position.
		# NativeDrawNode shows the entire active prefix, so clear spare lists.
		while slot.shape_cursor < first + 4:
			var spare = slot._child_at_cursor(slot.CafeShape)
			if spare.draw_method != &"":
				spare.configure(&"", [], Transform2D.IDENTITY)
			slot.shape_cursor += 1

	func _paint_foot(foot: Vector2, near: bool, axis: Vector2):
		var slot = a.native_draw_target
		# Re-normalized grounded feet can differ by one ULP from the source
		# resting axis. Reuse the eligibility class, never round the key or
		# the coordinates. Turning and dismounting keep their native artist.
		var rest := Vector2(1, -.48 if back else .48).normalized()
		var canonical := axis == rest
		var supported: bool = a.bundled and (axis.is_equal_approx(rest)
				or axis.is_equal_approx(Vector2(1, -.5 if back else .5).normalized()))
		if (a.compiled and not a.native_edges and a._stroke_raster_scale <= 1.0 and (supported or canonical)
				and pair_inside(origin + foot, origin + foot, 12)):
			var joined = shoe_layers[int(near)]
			# A joined layer owns the full span. Native ranges also store an end.
			if (joined.size() == 3 and joined[0] == axis and joined[1] == back
					and joined[2] == slot.shape_cursor):
				var anchor: Vector2 = origin + (foot + axis * 1.5)
				var mesh_node = slot.shapes[slot.shape_cursor]
				if mesh_node.position != anchor:
					mesh_node.position = anchor
				slot.shape_cursor += 4
				a.compiled_shoes += 1
				a.shoe_count += 1
				return
			var key := [axis, back]
			var packet = a.shoes.get(key)
			if packet == null:
				# A new axis is painted by the source artist first. Compile
				# only recurrent axes, so turning cannot flood the mesh cache.
				if a.shoes.size() >= 128:
					a.shoes.erase(a.shoes.keys()[0])
				a.shoes[key] = false
			else:
				if packet is bool:
					packet = compile_shoe(axis)
					a.shoes[key] = packet
				if not packet.is_empty():
					var position := Transform2D(0, origin + (foot + axis * 1.5))
					if a.bundled and packet.size() == 2:
						packet.append(a._join_shoe(packet))
					if a.bundled and packet[2] != null:
						var node = slot._child_at_cursor(slot.CafeShape)
						if node.material != a.shoe_surface or node.draw_arguments[0] != packet[2]:
							node.configure(&"draw_mesh",[packet[2],null],position)
							node.material = a.shoe_surface
						elif node.transform != position:
							node.transform = position
						node.show()
						slot.shape_cursor += 1
						a.compiled_shoes += 1
						a.shoe_count += 1
						shoe_layers[int(near)] = [axis, back, slot.shape_cursor - 1]
						return
					for segment in packet[0]:
						slot.submit_shape(&"retained_aa_mesh", segment, position)
					for line in packet[1]:
						var args = line.draw_arguments
						var factor: float = maxf(1.0, a._stroke_raster_scale)
						slot.submit_shape(&"draw_line", [args[0]*factor, args[1]*factor, args[2], args[3]*factor, true], position.scaled_local(Vector2.ONE / factor))
					a.compiled_shoes += 1
					shoe_layers[int(near)] = []
					return
		var i := int(near)
		var layer = shoe_layers[i]
		var start: int = slot.shape_cursor
		# Shoe outlines and accents have one local origin. Keep the actual
		# submitted commands, including AA widths. Never reuse across owners,
		# changed axes, missing revisions, or a changed raster basis.
		if layer.size() == 4 and layer[0] == axis and layer[1] == back and layer[2] == start:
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

	func compile_shoe(axis: Vector2) -> Array:
		# Let the original shoe artist produce its rounded outline, line
		# colors and accents in local space, with no secondary scene tree.
		var recorder := ShoeCommands.new()
		var target = a
		a = recorder
		shoe(Vector2.ZERO, false, axis)
		a = target
		return [NativeDrawNode.BodyGeometry.build(recorder.commands, 2), recorder.commands.slice(2)]

	func pair_inside(start: Vector2, finish: Vector2, width: float) -> bool:
		var safe := viewport.grow(-(width * screen.x.length() + 5.0))
		return safe.has_point(screen * start) and safe.has_point(screen * finish)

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
		screen = slot.get_global_transform_with_canvas()
		viewport = a.get_viewport_rect()
		var outer := screen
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
			if a.compiled and not a.use_cached_moving_art:
				limb(3, origin + near, origin + (near + (tip - near).normalized() * 10.5), FUR[species], 4.8)
			else:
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

static func _stride_allowed(options:Dictionary)->bool:
	return (options.seat_mix==0.0 and options.has("blend") and not options.get("dismounting",false)
			and not options.has("water_empty_finish") and not options.has("water_east_withdraw"))

# The incoming immutable key already contains the art state. Atlas strides
# use local coordinates exclusively, so no global camera, stroke or canvas
# state has to be installed for each deferred character.
func _paint_resident_stride(owner:NativeDrawNode)->bool:
	if owner.appearance[1]!=frame_library or not directional_character is AtlasPose or live_cast:return false
	var start:=Time.get_ticks_usec()
	var row:Array=owner.appearance[0]
	_begin_atlas(owner)
	var geometry:=_draw_stride(row[1],row[5],row[6],row[7],row[3],row[12],true)
	if geometry.is_empty():
		_atlas_owner=null
		_atlas_prefix=[]
		return false
	_finish_atlas()
	_record_contact(owner,_character_contact(geometry,row[2],row[3],row[8],row[9],row[10],row[11]))
	frame_pose_calls+=1
	frame_actor_us+=Time.get_ticks_usec()-start
	return true

func _begin_atlas(owner:Node2D):
	_atlas_owner=owner
	_atlas_used=0
	_atlas_prefix=owner.get_meta(&"atlas_prefix")[1] if owner.has_meta(&"atlas_prefix") else []

func _finish_atlas():
	_atlas_owner.draw_set_transform_matrix(Transform2D.IDENTITY)
	_atlas_prefix.resize(_atlas_used)
	_atlas_owner.set_meta(&"atlas_prefix",[_atlas_owner.draw_count,_atlas_prefix])
	_atlas_owner=null
	_atlas_prefix=[]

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
			if frame_library != null and frame_library.cells.has("rig/tablet-front"):
				rig.waiter_tablet = Tablet.new()
			cast[key] = rig
		var tip := rig.present(self, p, species, away, moving, phase, staff, options)
		rig.contact_tip = tip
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
	if frame_library != null:
		if directional_character is AtlasPose:
			frame_pose_calls += 1
		else:_count_legacy(("staff/" if staff else "guest/") + str(species) + "/" + action)
	# A retained callback runs after character() returns. Inline callbacks
	# are already timed by the caller.
	var deferred := frame_library != null and native_draw_target != null
	var start := Time.get_ticks_usec() if deferred else 0
	if deferred and directional_character is AtlasPose:
		_begin_atlas(native_draw_target)
	var result := super._paint_native_character(p, id, staff, moving, species, away, phase, action, progress, reach, payload, options)
	if _atlas_owner != null:_finish_atlas()
	if deferred:frame_actor_us += Time.get_ticks_usec()-start
	return result

# The model supplies identity. Depth only determines a position among
# siblings, as in the replay painter. Keep anonymous slots separate so
# a wall or vehicle can never take over an articulated subtree.
var compiled := false
var fast_slots := 0
var pose_hits := 0
var shoes := {}
var compiled_shoes := 0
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

var _plant_cells := {}

func draw_scaled_contours(mesh: ArrayMesh, ground: Vector2, scale: float):
	# Only the exact meshes registered by the live greenery artist qualify.
	# Keep visibility, order, shadow, ground anchor and zoom under its control.
	if frame_library != null and opacity == 1.0 and scale > 0.0:
		if not _plant_cells.has(mesh):
			var known: Dictionary = Neighborhood.greenery.static_contours
			var key = known.find_key(mesh)
			if _plant_cells.size()>=64:_plant_cells.clear()
			_plant_cells[mesh] = frame_library.cells.get("rig/"+key[0]) if key != null and key[1] == 1.0 else null
		var cell = _plant_cells[mesh]
		if cell != null:
			var rect := Rect2(ground+cell.bounds.position*scale,cell.bounds.size*scale)
			art_draw_texture_rect_region(cell.texture,rect,cell.region)
			return
		_fallback_frame("contour/"+str(Neighborhood.greenery.static_contours.find_key(mesh)))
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
			var layer := int(pose.get("reach_overlay",false)) if _street_customer or pose.has("reach_overlay") else 2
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
	_ensure_painter_index()
	var upper:=_painter_orders.bsearch(order,false)
	var target:=upper-int(upper>before)
	if target!=before:
		_placing_child=true
		move_child(node,target)
		_placing_child=false
		relocations+=1
		_painter_orders.remove_at(before)
		_painter_orders.insert(target,order)
	else:
		_painter_orders[before]=order
	node.set_meta(&"native_painter_order",order)
	node.draw_order = order

func _restore_slot(order: int):
	var current = native_object_nodes.get(order)
	# Moving a resident erases its previous slot. Restore the displaced
	# anonymous owner even when that slot is now empty. Otherwise a new
	# owner replaces the only reference to a still-parented subtree.
	if current == null or current.has_meta(&"resident"):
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
	_assign_resident(key, node, order)
	return true

func _assign_resident(key, node, order: int) -> void:
	var current = native_object_nodes.get(order)
	if (bundled or frame_library != null) and node != null and current == node and node.draw_order == order:
		return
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

func _release_absent():
	for key in _table_commands.keys():
		if _table_commands[key].frame!=canvas_stream.frame_id:_table_commands.erase(key)
	# Anonymous painter slots follow depth rather than actor identity.
	# Retire cold subtrees after the same grace period as named residents.
	if frame_library != null:
		for slot in anonymous.keys():
			var owner = anonymous[slot]
			if fixed_nodes.has(owner) or owner.generation >= canvas_stream.frame_id - 60:continue
			anonymous.erase(slot)
			if native_object_nodes.get(slot) == owner:native_object_nodes.erase(slot)
			owner.queue_free()
	for key in residents.keys():
		var node = residents[key]
		if fixed_nodes.has(node) or node.generation >= canvas_stream.frame_id - 60:
			continue
		if native_object_nodes.get(node.draw_order) == node:
			native_object_nodes.erase(node.draw_order)
		residents.erase(key)
		waiting_poses.erase(key)
		resting_staff.erase(key)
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
	var compiled := false
	var built := -1
	var packets := []
	var total := 0
	var submitted := 0
	var last_view := Rect2()
	var last_scale := -1.0

	var discard_source := false
	var grass_data := []
	var grass_total := 0
	var grass_regions := []
	var grass_visible := 0
	var grass_view := Rect2()
	var blades: ArrayMesh

	func _grass_ranges(source: Mesh):
		grass_data = source.surface_get_arrays(0)
		var elements: PackedInt32Array = grass_data[Mesh.ARRAY_INDEX]
		grass_total = elements.size()
		var points: PackedVector2Array = grass_data[Mesh.ARRAY_VERTEX]
		# Preserve source order, even across translucent accent blades.
		for start in range(0, elements.size(), 72):
			var ids := elements.slice(start, mini(start + 72, elements.size()))
			var extent := Rect2(points[ids[0]], Vector2.ZERO)
			for id in ids:
				extent = extent.expand(points[id])
			grass_regions.append([extent.grow(1), ids])

	func _grass_packet(view: Rect2):
		var local := Rect2(view.position / previous_scale, view.size / previous_scale)
		var replace := not grass_view.encloses(local) or grass_view.size.x > local.size.x * 2.5
		if replace:
			grass_view = local.grow(maxf(64, local.size.x * .15))
			var ids := PackedInt32Array()
			for part in grass_regions:
				if part[0].intersects(grass_view, true):
					ids.append_array(part[1])
			grass_visible = ids.size()
			blades = null
			if not ids.is_empty():
				grass_data[Mesh.ARRAY_INDEX] = ids
				blades = ArrayMesh.new()
				blades.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, grass_data, [], {}, Mesh.ARRAY_FLAG_USE_2D_VERTICES)
		if replace or previous_scale != last_scale:
			RenderingServer.canvas_item_clear(canvas)
			if blades != null:
				RenderingServer.canvas_item_add_mesh(canvas, blades.get_rid(), Transform2D(0, Vector2.ONE * previous_scale, 0, Vector2.ZERO))

	func _free_grass():
		grass_data.clear()
		grass_regions.clear()
		grass_view = Rect2()
		blades = null

	func clear_ranges():
		_free_grass()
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

	# One command per depth layer. Cull small index runs, never reorder the
	# surviving triangles. Shader offsets (UV) are in screen pixels.
	func _index_layer(parent: RID, data: Array):
		var item := _new_item(parent, 0)
		RenderingServer.canvas_item_set_material(item, material.get_rid())
		RenderingServer.canvas_item_set_custom_rect(item, true, Rect2(-100000,-100000,200000,200000))
		var ids: PackedInt32Array = data[Mesh.ARRAY_INDEX]
		var points: PackedVector2Array = data[Mesh.ARRAY_VERTEX]
		var offsets: PackedVector2Array = data[Mesh.ARRAY_TEX_UV]
		var runs := []
		for start in range(0, ids.size(), 48):
			var run := ids.slice(start, mini(ids.size(), start + 48))
			var bounds := Rect2(points[run[0]], Vector2.ZERO)
			var margin := 1.0
			for id in run:
				bounds = bounds.expand(points[id])
				margin = maxf(margin, maxf(absf(offsets[id].x), absf(offsets[id].y)) + 1.0)
			runs.append([bounds, margin, run])
		total += ids.size()
		data[Mesh.ARRAY_INDEX] = PackedInt32Array()
		packets.append([item, null, data, runs, Rect2(), 0.0])

	func _submit_layer(packet: Array, view: Rect2) -> int:
		var local := Rect2(view.position / previous_scale, view.size / previous_scale)
		var data: Array = packet[2]
		if packet[4].encloses(local) and previous_scale >= packet[5] and previous_scale <= packet[5] * 2:
			return data[Mesh.ARRAY_INDEX].size()
		packet[4] = local.grow(local.size.x * .08)
		packet[5] = previous_scale * .8
		var selected := PackedInt32Array()
		for run in packet[3]:
			if run[0].intersects(packet[4].grow(run[1] / packet[5]), true):
				selected.append_array(run[2])
		if selected != data[Mesh.ARRAY_INDEX]:
			data[Mesh.ARRAY_INDEX] = selected
			RenderingServer.canvas_item_clear(packet[0])
			packet[1] = null
			if not selected.is_empty():
				var part := ArrayMesh.new()
				part.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, data, [], {}, Mesh.ARRAY_FLAG_USE_2D_VERTICES)
				packet[1] = part
				RenderingServer.canvas_item_add_mesh(packet[0], part.get_rid())
		return selected.size()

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
		if compiled:
			_index_layer(parent, data)
			# The range records own the extracted arrays until invalidation.
			# The full mesh has already been removed from the canvas.
			if discard_source:
				meshes[index] = null
			return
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
			if compiled:
				_grass_ranges(artist.grass_mesh)
			built = rebuilds
		var view: Rect2 = artist.get_viewport_rect()
		view.position -= artist.origin + presentation_offset
		if view == last_view and previous_scale == last_scale:
			return cached
		if compiled:
			_grass_packet(view)
		last_view = view
		last_scale = previous_scale
		submitted = 0
		for packet in packets:
			if compiled:
				submitted += _submit_layer(packet, view)
				continue
			var screen := Rect2(packet[2].position * previous_scale, packet[2].size * previous_scale)
			var active := screen.grow(packet[3]).intersects(view, true)
			if active != packet[4]:
				RenderingServer.canvas_item_set_visible(packet[0], active)
				packet[4] = active
			if active:
				submitted += packet[5]
		return cached


# In relaxed poses the simulation clock, reach and carry target can keep
# moving without affecting a single visible part. Retain the authored pose,
# continuing to publish its current contact distances to the gameplay owner.
func _quiet_packet(shape: Array, callback: Callable, placement: Transform2D) -> bool:
	var opts: Dictionary = shape[12]
	if (shape[4] or opts.action not in ["idle", "standby", "blocked", "ordering", "waiting_meal", "waiting_drink"]
			or (opts.action == "standby" and float(opts.get("seat_mix",0)) > 0.0)
			or opts.payload != "none" or opts.role == "waiter" or not _supports(opts, shape[3])
			or opacity != 1.0 or not use_local_character_geometry or not use_retained_ellipse_geometry
			or not use_cached_heads or not head_atlas.is_ready() or not use_retained_head_nodes
			or get_global_transform_with_canvas() != Transform2D.IDENTITY
			or _stroke_raster_scale <= 0.0 or _stroke_raster_scale > minf(1.0, HeadAtlas.BAKE_SCALE)
			or not get_viewport_rect().encloses(placement * Rect2(-50,-90,100,120))):
		return false
	# Store a compact visual signature separately. Keep the native shape
	# schema for picking and probes, including the current actor identity.
	var owner = native_object_nodes[canvas_stream.cursor]
	var visual := opts.duplicate()
	for field in ["progress", "reach", "phase", "cooking_elapsed", "cooking_remaining", "cooking_strength", "carry_hand"]:
		visual.erase(field)
	var key := [shape[1], shape[5], shape[6], shape[8], visual, head_atlas.texture, use_cached_moving_art, moving_atlas.texture, placement.x.sign()]
	if owner.appearance.size() == 2 and owner.appearance[1] == key and owner.contacts.size() == 1 and owner.painted_revision == owner.paint_revision:
		var contact = owner.contacts[0]
		var rig = cast.get(_identity(shape))
		if rig != null and rig.last_slot == owner.get_instance_id():
			contact.progress = shape[9]
			contact.target_error = rig.contact_tip.distance_to(shape[10])
			contact.prop_target_error = (rig.origin + opts.get("carry_hand", DirectionalCharacter.carry_anchor(shape[6]))).distance_to(shape[10])
			rig.seen = canvas_stream.frame_id
			pose_hits += 1
			owner.configure(self, callback, owner.appearance, placement)
		else:
			return false
	else:
		owner.configure(self, callback, [shape, key], placement)
	owner.generation = canvas_stream.frame_id
	_next_objects.append(owner)
	canvas_stream.cursor += 1
	return true

# Static command spans are owned by their actual native nodes. A different
# slot, camera, paint state, or skipped generation forces fresh submission.
var spans := {}
var previous_unit := -1.0
var span_hits := 0

func _span_current(key: Array) -> bool:
	var first: int = canvas_stream.cursor
	var packet = spans.get(first)
	if packet == null or packet[0] != canvas_stream.frame_id - 1 or packet[1] != key:
		return false
	for node in packet[2]:
		if not is_instance_valid(node) or node.generation != packet[0] or not node.visible:
			return false
	packet[0] = canvas_stream.frame_id
	for node in packet[2]:
		node.generation = canvas_stream.frame_id
	_next_shapes.append_array(packet[2])
	canvas_stream.cursor += packet[2].size()
	span_hits += 1
	return true

func _remember_span(first: int, start: int, key: Array):
	if first == canvas_stream.cursor or _next_shapes.size() - start != canvas_stream.cursor - first:
		return
	if spans.size() >= 128 and not spans.has(first):
		spans.erase(spans.keys()[0])
	spans[first] = [canvas_stream.frame_id, key.duplicate(true), _next_shapes.slice(start)]

func _can_replay() -> bool:
	return (compiled and canvas_stream.active and use_native_object_nodes and native_draw_target == null
			and not game.editing and not game.wall_detail
			and get_global_transform_with_canvas() == Transform2D.IDENTITY and opacity == 1.0
			and self_modulate == Color.WHITE and _plate_transform == Transform2D.IDENTITY and _plate_clip.is_empty())

func _draw_depth_tree(entry: Dictionary):
	if not _can_replay():
		super._draw_depth_tree(entry)
		return
	if previous_unit != ui_scale * zoom:
		super._draw_depth_tree(entry)
		return
	var key := ["tree", entry, origin, tile, zoom, ui_scale, _art_transform,
			render_view_rect(), moving_atlas.texture, use_cached_moving_art, use_retained_ellipse_geometry]
	if _span_current(key):
		return
	var first: int = canvas_stream.cursor
	var start := _next_shapes.size()
	super._draw_depth_tree(entry)
	_remember_span(first, start, key)

# Capture the artist's ground coordinates and unrounded heights once per
# saved piece. Only accept a complete, unambiguous source contour. Folds
# and future commands that need their own painter retain the original path.
class DryContours:
	var layers := []
	var valid := true
	var ground := []
	var heights := []
	var source: Dictionary

	func iso(x: float, z: float, height = 0.0) -> Vector2:
		ground.append(Vector2(x,z))
		heights.append(height)
		return Vector2(x,z)

	func poly(points: Array, tint):
		if ground.is_empty():
			valid = false
			return
		var smooth := points.size() == 2*ground.size()
		if points != (FloorMessArt._soften(ground,.12) if smooth else ground):
			valid = false
		layers.append([ground,heights,tint,smooth])
		ground = []
		heights = []

	func line(_a, _b, _tint, _width):
		valid = false

	func _init(piece: Dictionary):
		source = piece.duplicate(true)
		FloorMessArt._draw_dry_piece(self,source,1.0)
		valid = valid and ground.is_empty() and not layers.is_empty()

	func append(art, packet) -> bool:
		if not valid:
			return false
		for layer in layers:
			var ground_points: Array = layer[0]
			var screen := []
			for i in ground_points.size():
				var v: Vector2 = ground_points[i]
				screen.append(art.iso(v.x,v.y,layer[1][i]))
			if layer[3]:
				screen = FloorMessArt._soften(screen,.12)
			if not packet.append_contour(PackedVector2Array(screen),art.col(layer[2]),.7):
				return false
		return true

var dry_contours := {}
var source_builds := 0
var source_replays := 0

func _append_dry(shape: Dictionary, record: Dictionary) -> bool:
	if record.get("trash_owner","none") != "floor":
		return false
	var id = record.get("id",record.get("token"))
	if id == null:
		return false
	var saved: Array = dry_contours.get(id,[])
	var pieces: Array = shape.pieces
	if saved.size() != pieces.size():
		saved = []
		saved.resize(pieces.size())
	for i in pieces.size():
		if saved[i] == null or saved[i].source != pieces[i]:
			saved[i] = DryContours.new(pieces[i])
			source_builds += 1
	if dry_contours.size() >= 128 and not dry_contours.has(id):
		dry_contours.erase(dry_contours.keys()[0])
	dry_contours[id] = saved
	for recipe in saved:
		if not recipe.append(self,litter_packet):
			# A projection-dependent fold must rerun the artist's original
			# ground triangulation. Nothing has been submitted yet.
			litter_packet = ProjectedContour.new(litter_strips)
			return false
	source_replays += 1
	return true


func _draw_floor_mess(record: Dictionary):
	if not _floor_mess_active(record):
		return
	if frame_library != null and not record.get("floor_spill",false) and record.get("trash_owner","none") == "floor":
		var feedback = game.interaction.get("manual_cleanup") if game.interaction != null else null
		if (feedback == null or feedback.hovered.is_empty()) and opacity == 1.0:
			var unit: float = ui_scale*zoom*(1.55 if game.wall_detail else 1.0)
			var geometry = game.floor_tasks.geometry.ensure(record)
			for piece in geometry.pieces:
				var key := "rig/"+Frames.litter_id(piece)
				var cell = frame_library.cells.get(key)
				var scale := unit
				if cell == null and piece.kind in Frames.LITTER_KINDS:
					# Raised folds are projected offline at each heading. Only
					# uniform size and the exact live ground pivot vary here.
					cell = frame_library.cells.get("rig/"+Frames.litter_view(piece.kind,piece.angle))
					scale *= float(piece.size)
				if cell != null:
					var pos := iso(piece.center.x,piece.center.y)
					art_draw_texture_rect_region(cell.texture,Rect2(pos+scale*cell.bounds.position,scale*cell.bounds.size),cell.region)
				else:
					_fallback_frame(key)
					_count_legacy(key)
					FloorMessArt._draw_dry_piece(self,piece,unit)
			return
	if (not packets_enabled and previous_unit != ui_scale * zoom) or not _can_replay():
		super._draw_floor_mess(record)
		return
	var cleanup = game.interaction.get("manual_cleanup") if game.interaction != null else null
	if cleanup != null and not cleanup.hovered.is_empty():
		super._draw_floor_mess(record)
		return
	# Always run the original migration/metadata check, even on a paint hit.
	var shape = game.floor_tasks.geometry.ensure(record)
	var key := ["mess", origin, tile, zoom, ui_scale, _art_transform, use_retained_ellipse_geometry,
			shape, record.get("floor_spill"), record.get("spill_cleaned"), record.get("spill_remaining"), record.get("trash_owner")]
	if _span_current(key):
		return
	var first: int = canvas_stream.cursor
	var start := _next_shapes.size()
	# Transparent spills need the native fill and line quantization at every
	# cleanup level. Keep mixed spill and litter records together in order.
	if packets_enabled and _stroke_raster_scale <= 1.0 and not record.get("floor_spill", false):
		litter_transform = canvas_stream.transform
		if bundled and _dry_packet(key,litter_transform,record):
			_remember_span(first, start, key)
			return
		litter_packet = ProjectedContour.new(litter_strips) if bundled else LitterTriangles.new(litter_strips)
	if not bundled or litter_packet == null or not _append_dry(shape,record):
		super._draw_floor_mess(record)
	_flush_litter()
	var dry: bool = bundled and litter_packet != null
	litter_packet = null
	_remember_span(first, start, key)
	if dry and spans.has(first) and spans[first][0] == canvas_stream.frame_id:
		_store_dry(spans[first][1], record, start)

# A solid, opaque, convex ellipse already covers its inward feather.
# Keep the original outer strip (including its exact UV displacements),
# and triangulate the region inside its opaque boundary only once.
class CompactEllipses extends "res://scripts/rendering/cafe_ellipse_geometry.gd":
	var reductions := 0
	func get_scalable_mesh(points: PackedVector2Array, size: Vector2, tint: Color) -> ArrayMesh:
		var key := [size, tint]
		if scalable_meshes.has(key):
			return scalable_meshes[key]
		var original := super.get_scalable_mesh(points, size, tint)
		if original == null or tint.a != 1.0 or minf(size.x,size.y) < 1.8:
			return original
		var arrays := original.surface_get_arrays(0)
		var stride := (points.size()+1)*2
		if arrays[Mesh.ARRAY_VERTEX].size() != points.size() + stride*3:
			return original
		var v: PackedVector2Array = arrays[Mesh.ARRAY_VERTEX]
		var start := points.size()+stride
		if v[start].length_squared() < v[start+stride].length_squared():
			start += stride
		arrays[Mesh.ARRAY_INDEX] = _shell_indices(stride)
		for channel in [Mesh.ARRAY_VERTEX, Mesh.ARRAY_TEX_UV, Mesh.ARRAY_COLOR]:
			arrays[channel] = arrays[channel].slice(start,start+stride)
		var mesh := ArrayMesh.new()
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays, [], {}, Mesh.ARRAY_FLAG_USE_2D_VERTICES)
		scalable_meshes[key] = mesh
		reductions += 1
		return mesh

	# Precompile only opaque, convex body panels whose full inset stays
	# within the opaque boundary at all supported AA widths.
	var panels := {}
	var reduced_panels := 0
	func panel(points: PackedVector2Array, tint: Color) -> ArrayMesh:
		if tint.a != 1.0 or points.size() < 5:
			return null
		var key := [points,tint]
		if panels.has(key):
			return panels[key]
		if panels.size() >= LIMIT:
			panels.erase(panels.keys()[0])
		panels[key] = null
		var closed := points.duplicate()
		closed.append(points[0])
		var core := TrianglePacket.new()
		var full := TrianglePacket.new()
		core.append_closed_outline(closed,tint,.7,0.0)
		full.append_closed_outline(closed,tint,.7,1.25)
		var stride := closed.size()*2
		var out := stride
		var inside := stride*2
		if Geometry2D.is_point_in_polygon(core.vertices[out], points):
			out = stride*2
			inside = stride
		var edge := PackedVector2Array()
		for i in range(0,stride-2,2):
			edge.append(core.vertices[out+i])
		if Geometry2D.convex_hull(edge).size() != edge.size()+1 or not Geometry2D.triangulate_polygon(edge).size() == (edge.size()-2)*3:
			return null
		for i in range(0,stride-2,2):
			if (not Geometry2D.is_point_in_polygon(core.vertices[inside+i],edge)
					or not Geometry2D.is_point_in_polygon(full.vertices[inside+i+1],edge)):
				return null
		var arrays := []
		arrays.resize(Mesh.ARRAY_MAX)
		var offsets := PackedVector2Array()
		for i in range(out,out+stride):
			offsets.append(full.vertices[i]-core.vertices[i])
		arrays[Mesh.ARRAY_VERTEX] = core.vertices.slice(out,out+stride)
		arrays[Mesh.ARRAY_COLOR] = core.colors.slice(out,out+stride)
		arrays[Mesh.ARRAY_TEX_UV] = offsets
		arrays[Mesh.ARRAY_INDEX] = _shell_indices(stride)
		var mesh := ArrayMesh.new()
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays, [], {}, Mesh.ARRAY_FLAG_USE_2D_VERTICES)
		reduced_panels += 1
		panels[key] = mesh
		return mesh


	func _shell_indices(stride: int) -> PackedInt32Array:
		var ids := PackedInt32Array()
		for i in range(2, stride-4, 2):
			ids.append_array(PackedInt32Array([0, i, i+2]))
		for i in range(0, stride-2, 2):
			ids.append_array(PackedInt32Array([i,i+1,i+2, i+2,i+1,i+3]))
		return ids

var packets_enabled := false
# Closed strokes use the same strip topology for every owner. Share
# only indices, never projected positions, colors or task ownership.
class LitterTriangles extends "res://scripts/rendering/ordered_pocket_triangles.gd":
	var strips: Dictionary
	func _init(cache: Dictionary):
		strips = cache
	func append_strip(points: PackedVector2Array, tints: PackedColorArray):
		var key := Vector2i(vertices.size(),points.size())
		if not strips.has(key):
			if strips.size() >= 512:
				strips.erase(strips.keys()[0])
			var ids := PackedInt32Array()
			for i in range(key.x,key.x+key.y-2,2):
				ids.append_array(PackedInt32Array([i,i+1,i+2,i+2,i+1,i+3]))
			strips[key] = ids
		vertices.append_array(points)
		colors.append_array(tints)
		indices.append_array(strips[key])

class ProjectedContour extends LitterTriangles:
	var ellipse_fill := PackedInt32Array()
	# Layout and tints are independent of projection. Keep the original
	# triangulation decision (thin folds may change at raster precision).
	func append_contour(points: PackedVector2Array, color: Color, width: float) -> bool:
		var triangles := ellipse_fill if not ellipse_fill.is_empty() else Geometry2D.triangulate_polygon(points)
		if triangles.is_empty():
			return false
		var count := points.size()
		var first := (points[1]-points[0]).normalized()
		var last := (points[0]-points[count-1]).normalized()
		if first.is_zero_approx() or last.is_zero_approx():
			return super.append_contour(points,color,width)
		var base: int = vertices.size()
		var stride := (count+1)*2
		var topology := [base, count, triangles, color]
		var cached = strips.get(topology)
		if cached == null:
			var ids := PackedInt32Array()
			for index in triangles:
				ids.append(base+index)
			# The opaque sides of both feather strips are the core vertices.
			# Share their indices, preserving the three strips' triangle order.
			var start := base + count
			for i in range(start, start + stride - 2, 2):
				ids.append_array(PackedInt32Array([i,i+1,i+2,i+2,i+1,i+3]))
			for side in 2:
				for i in range(start + side, start + stride - 2, 2):
					var fade := i + stride
					ids.append_array(PackedInt32Array([i,fade,i+2,i+2,fade,fade+2]))
			var tints := PackedColorArray()
			tints.resize(count+stride*2)
			tints.fill(color)
			for i in range(count+stride,tints.size()):
				tints[i] = Color(color,0)
			cached = [ids,tints]
			if strips.size() >= 512:
				strips.erase(strips.keys()[0])
			strips[topology] = cached
		indices.append_array(cached[0])
		colors.append_array(cached[1])
		var projected_points := PackedVector2Array()
		projected_points.resize(count+stride*2)
		var previous := last
		var w := f32(width)
		var feather := f32(minf(w,1.0)*1.25)
		for i in count+1:
			var p := points[i%count]
			var current := previous
			if i < count:
				projected_points[i] = p
				current = (points[(i+1)%count]-p).normalized()
				if current.is_zero_approx():
					current = previous
			else:
				previous = first
			var direction := edge(current,previous)
			var offset := direction*(w*.5)
			var j := count+i*2
			var l := p+offset
			var r := p-offset
			projected_points[j] = l
			projected_points[j+1] = r
			if ellipse_fill.is_empty():
				var border := direction*feather
				projected_points[j+stride] = l+border
				projected_points[j+stride+1] = r-border
			else:
				# Match the scalable mesh's rounded UV displacement before
				# applying its 0.7 stroke to an unscaled canvas.
				var delta := direction*1.25
				projected_points[j+stride] = l+((l+delta)-l)*w
				projected_points[j+stride+1] = r+((r-delta)-r)*w
			previous = current
		vertices.append_array(projected_points)
		return true

var litter_strips := {}
var litter_batches := 0
var litter_packet
var litter_transform := Transform2D.IDENTITY
const TrianglePacket = preload("res://scripts/rendering/ordered_pocket_triangles.gd")
const LinePacket = preload("res://scripts/rendering/retained_aa_strokes.gd")

func _flush_litter():
	if litter_packet == null or litter_packet.indices.is_empty():
		return
	var packet = litter_packet
	litter_packet = LitterTriangles.new(litter_strips)
	_submit_native_world_shape(&"ordered_triangles", [packet.indices,packet.vertices,packet.colors], litter_transform)
	litter_batches += 1

func poly(points: Array, c):
	if packets_enabled and native_draw_target != null and native_draw_target.uses_scalable_body() and opacity == 1.0:
		var panel = ellipse_geometry.panel(PackedVector2Array(points),col(c))
		if panel != null:
			native_draw_target.submit_shape(&"retained_aa_mesh",[panel,.7],native_command_transform)
			return
	if litter_packet != null:
		if litter_transform == canvas_stream.transform and litter_packet.append_contour(PackedVector2Array(points),col(c),.7):
			return
		_flush_litter()
	super.poly(points,c)

func line(start: Vector2, finish: Vector2, c, width=1.0):
	if kitchen_sink:
		var axis := finish-start
		if axis.length_squared()>0:
			_next_effect("stream",Transform2D(axis.angle()-PI*.5,Vector2(width,axis.length()/16),0,start),col(c))
		return
	if litter_packet != null:
		if litter_transform == canvas_stream.transform and width > 0:
			var part := LinePacket.new()
			part.add_line(start,finish,col(c),width)
			litter_packet.append_triangles(part.vertices,part.colors,part.indices)
			return
		_flush_litter()
	super.line(start,finish,c,width)

# Screen-space translucent ellipses (notably tree shadows) change size on
# zoom. Retain their topology, not a separate GPU mesh per projected radius.
var shadow_fill := PackedInt32Array()
var shadow_cache := {}
var shadow_frame := -1
var shadow_builds := 0
var shadow_hits := 0

func _shadow(p: Vector2, size: Vector2, tint: Color) -> bool:
	if shadow_frame != canvas_stream.frame_id:
		if shadow_cache.size() > 64:
			shadow_cache.clear()
		shadow_frame = canvas_stream.frame_id
	var key := [size,tint]
	var packet = shadow_cache.get(key)
	if packet == null:
		if shadow_fill.is_empty():
			shadow_fill = Geometry2D.triangulate_polygon(_unit_circle)
		tint = Color8(int(tint.r*255),int(tint.g*255),int(tint.b*255),int(tint.a*255))
		var batch := ProjectedContour.new(litter_strips)
		batch.ellipse_fill = shadow_fill
		if not batch.append_contour(_ellipse_vertices(Vector2.ZERO,size),tint,.7):
			return false
		packet = [batch.indices,batch.vertices,batch.colors]
		shadow_cache[key] = packet
		shadow_builds += 1
	else:
		shadow_hits += 1
	var saved = art_local_begin(p)
	_submit_native_world_shape(&"ordered_triangles",packet,canvas_stream.transform)
	art_local_end(saved)
	return true

func ellipse(p: Vector2, size: Vector2, c):
	if kitchen_sink:
		var local: Transform2D = _plate_transform*Transform2D(0,size,0,p)
		_clip_dish(_next_effect("disc",local,col(c)),local)
		return
	if (frame_library != null and _plate_transform == Transform2D.IDENTITY and _plate_clip.is_empty()
			and (native_draw_target != null or (canvas_stream.active and use_native_object_nodes))
			and size.x > 0.0 and size.y > 0.0):
		var disc = frame_library.cells.get("rig/disc")
		if disc != null:
			var bounds := Rect2(p+disc.bounds.position*size,disc.bounds.size*size)
			art_draw_texture_rect_region(disc.texture,bounds,disc.region,col(c))
			return
	if litter_packet != null:
		_flush_litter()
	if (bundled and not native_edges and c is Color and c.a < 1.0 and canvas_stream.active and use_native_object_nodes
			and native_draw_target == null and use_retained_ellipse_geometry and size.x > 1.0 and size.y > 1.0
			and _plate_transform == Transform2D.IDENTITY and _plate_clip.is_empty()
			and _stroke_to_raster.x == Vector2.RIGHT and _stroke_to_raster.y == Vector2.DOWN
			and _shadow(p,size,col(c))):
		return
	super.ellipse(p,size,c)


# Dot fans and AA strips follow Godot 4.6.3 renderer_canvas_cull.cpp
# (MIT, docs/third-party/GODOT-AA-LICENSE.txt). Preserve each native
# center's rounding and the fan/strip order, including when dots overlap.
var dot_centers := PackedVector2Array()
var dot_count := 0
var dot_batches := 0
var dot_template := {}
var dot_axes := PackedVector2Array()

func _dot_mesh(radius: float, tint: Color):
	var r := TrianglePacket.f32(radius)
	if dot_template.get("radius") == r and dot_template.tint == tint and dot_template.count == dot_count:
		return
	if dot_axes.is_empty():
		var step := TrianglePacket.f32(TAU/64)
		for i in 65:
			dot_axes.append(Vector2.from_angle(TrianglePacket.f32(i*step)))
	var outer := TrianglePacket.f32(r + (TrianglePacket.f32(r*1.25) if r < .5 else 1.25))
	var vertices := PackedVector2Array()
	var colors := PackedColorArray()
	var indices := PackedInt32Array()
	for i in 65:
		vertices.append(dot_axes[i]*r)
		vertices.append(dot_axes[i]*outer)
		colors.append(tint)
		colors.append(Color(tint,0))
	vertices.append(Vector2.ZERO)
	colors.append(tint)
	for i in range(0,128,2):
		indices.append_array(PackedInt32Array([130,i,i+2]))
	for i in range(0,128,2):
		indices.append_array(PackedInt32Array([i,i+1,i+2,i+2,i+1,i+3]))
	var merged := TrianglePacket.new()
	for i in dot_count:
		merged.append_triangles(vertices,colors,indices)
	dot_template = {"radius":r,"tint":tint,"count":dot_count,"vertices":vertices,
		"indices":merged.indices,"colors":merged.colors}

# Cache authored local commands only when the exact transforms demonstrate
# translation independence. The symbol stays in raster coordinates.
var bubble_shells := {}
var shell_hits := 0

func _dot_bubble(p: Vector2, words: String, mark: Dictionary):
	var key := [p,words,retain_fills,retain_outlines]
	var shell = bubble_shells.get(key)
	var centered := _art_transform.translated_local(p)
	if shell == null:
		var first: int = canvas_stream.cursor
		super.bubble(p,words)
		if canvas_stream.cursor != first+4:
			return
		var compiled_shell := []
		for i in 3:
			var node = native_world_shapes.get(first+i)
			if node == null or node.transform != (centered if i == 0 else _art_transform):
				return
			compiled_shell.append([node.draw_method,node.draw_arguments])
		if bubble_shells.size() >= MAX_RETAINED_BUBBLES:
			bubble_shells.erase(bubble_shells.keys()[0])
		bubble_shells[key] = compiled_shell
		return
	shell_hits += 1
	for i in 3:
		_submit_native_world_shape(shell[i][0],shell[i][1],centered if i == 0 else _art_transform)
	art_draw_set_transform_matrix(_stroke_from_raster)
	var tint: Color = col("829270")
	for point in mark.dots:
		art_draw_circle(_stroke_to_raster*(p+point),float(mark.radius)*_stroke_raster_scale,tint,true,-1.0,true)
	art_draw_set_transform_matrix(_art_transform)

# Keep the original prefiltered motif separate from the atlas disc.
# Combining the tail's fill and AA strips avoids a new set of CanvasItems
# for each strip. Above unit scale the outline uses a different raster basis.
var _cue_tails: Dictionary = {}

func _draw_cue_background(p: Vector2) -> void:
	if (frame_library == null or not canvas_stream.active or not use_native_object_nodes
			or native_draw_target != null or opacity != 1.0 or _stroke_raster_scale > 1.0
			or _plate_transform != Transform2D.IDENTITY or not _plate_clip.is_empty()):
		super._draw_cue_background(p)
		return
	var tail: TrianglePacket = _cue_tails.get(p)
	if tail == null:
		tail = TrianglePacket.new()
		var points := PackedVector2Array([p+Vector2(-11,4),p+Vector2(-7,8),p+Vector2(-16,12)])
		if not tail.append_contour(points,col("fff6d9"),.7):
			super._draw_cue_background(p)
			return
		if _cue_tails.size() >= 32:_cue_tails.clear()
		_cue_tails[p] = tail
	ellipse(p,Vector2(13,10),"fff6d9")
	draw_ordered_triangles(tail)


func _draw_world_bubble(p: Vector2, words: String) -> void:
	if frame_library != null and words in ["…","angry","!"] and canvas_stream.active and native_draw_target == null and opacity == 1.0:
		var id := "rig/bubble" if words=="…" else ("rig/impatient" if words=="angry" else "rig/blocked")
		var cell = frame_library.cells.get(id)
		if cell != null:
			art_draw_texture_rect_region(cell.texture,Rect2(p+cell.bounds.position,cell.bounds.size),cell.region)
			return
		_fallback_frame(id)
		_count_legacy(id)
	if not packets_enabled or not _can_replay():
		super._draw_world_bubble(p,words)
		return
	var mark := bubble_symbol_geometry(words)
	if mark.size() != 2 or not mark.has("radius") or not mark.has("dots") or mark.dots.size() < 2:
		super._draw_world_bubble(p,words)
		return
	dot_count = mark.dots.size()
	dot_centers.clear()
	if bundled and use_retained_ellipse_geometry and _stroke_raster_scale > 0.0 and _stroke_raster_scale <= 1.0:
		_dot_bubble(p,words,mark)
	else:
		super._draw_world_bubble(p,words)
	# Preserve the following actor's original painter slot, even on cache hits.
	canvas_stream.cursor += dot_count-1
	dot_count = 0

func art_draw_circle(pos: Vector2,radius: float,tint: Color,filled: bool=true,width: float=-1.0,antialiased: bool=false):
	if dot_count == 0:
		super.art_draw_circle(pos,radius,tint,filled,width,antialiased)
		return
	dot_centers.append(pos)
	if dot_centers.size() < dot_count:
		return
	_dot_mesh(radius,tint)
	var vertices := PackedVector2Array()
	for center in dot_centers:
		vertices.append_array(Transform2D(0,center)*dot_template.vertices)
	_submit_native_world_shape(&"ordered_triangles",[dot_template.indices,vertices,dot_template.colors,
		dot_centers.duplicate(),radius,tint],canvas_stream.transform)
	dot_batches += 1

# Retain indexes across motion updates and draw. The entries themselves
# remain live references. Replacing an equal dictionary must invalidate it.
var item_index := {}
var chair_cells := {}
var item_rows := []
var item_fields := []
var guest_index := {}
var guest_rows := []
var guest_fields := []
var index_hits := 0
var index_builds := 0
var has_rugs := false

func _index_presentation_items(cells: Variant = null) -> Dictionary:
	if (not bundled and frame_library == null) or game.editing:
		return super._index_presentation_items(cells)
	if live_world and layout_revision==game.model.revision and layout_model==game.model:
		if cells!=null:cells.merge(chair_cells)
		return item_index
	var items: Array = game.model.items
	var current := items.size() == item_rows.size() and not item_rows.is_empty()
	if current:
		for i in items.size():
			var item: Dictionary = items[i]
			var old: Array = item_fields[i]
			if not is_same(item_rows[i],item) or old[0] != item.id or old[1] != item.kind or old[2] != item.x or old[3] != item.z:
				current = false
				break
	if current:
		index_hits += 1
	else:
		index_builds += 1
		chair_cells = {}
		item_index = super._index_presentation_items(chair_cells)
		item_rows = items.duplicate()
		item_fields.clear()
		has_rugs = false
		for item in items:
			item_fields.append([item.id,item.kind,item.x,item.z])
			has_rugs = has_rugs or item.kind == "rug"
	if cells != null:
		cells.merge(chair_cells)
	return item_index

func _begin_drawing_lookups() -> void:
	if (not bundled and frame_library == null) or game.editing:
		super._begin_drawing_lookups()
		return
	var guests: Array = game.model.customers
	var current := not guest_index.is_empty() and guests.size() == guest_rows.size()
	if current:
		for i in guests.size():
			var guest: Dictionary = guests[i]
			var old: Array = guest_fields[i]
			if not is_same(guest_rows[i],guest) or old[0] != guest.id or old[1] != guest.table_id or old[2] != guest.chair_id:
				current = false
				break
	if not current:
		super._begin_drawing_lookups()
		guest_rows = guests.duplicate()
		guest_index = _drawing_guest_rows
		guest_fields.clear()
		for guest in guests:
			guest_fields.append([guest.id,guest.table_id,guest.chair_id])
		index_builds += 1
		return
	index_hits += 1
	_drawing_stove_workers = null
	_drawing_guest_rows = guest_index
	_presentation_item_rows = _index_presentation_items()
	_drawing_chair_cells = chair_cells

func _draw_ground_rugs(items: Array):
	if (not bundled and frame_library == null) or game.editing or has_rugs or (game.interaction != null and game.interaction.preview_active):
		super._draw_ground_rugs(items)

# Only the latest unchanged dry geometry is reusable. Slot movement does
# not invalidate a batch. Its model-owned ground shape stays authoritative.
var dry_packets := {}
var dry_hits := 0
var dry_builds := 0

func _dry_packet(key: Array, placement: Transform2D, record: Dictionary) -> bool:
	var id = record.get("id",record.get("token"))
	if id == null:
		return false
	var cached = dry_packets.get(id)
	if cached == null or cached[0] != key:
		return false
	_submit_native_world_shape(&"ordered_triangles", cached[1], placement)
	dry_hits += 1
	return true

func _store_dry(key: Array, record: Dictionary, start: int):
	var id = record.get("id",record.get("token"))
	if id == null or _next_shapes.size() != start+1:
		return
	var node = _next_shapes[start]
	if node.draw_method != &"ordered_triangles" or node.draw_arguments.size() != 3:
		return
	if dry_packets.size() >= 128 and not dry_packets.has(id):
		dry_packets.erase(dry_packets.keys()[0])
	dry_packets[id] = [key,node.draw_arguments]
	dry_builds += 1

# Baked layers share the ordinary resident map, visibility sweep, native shape
# picker and painter cursor. A cell change alone invalidates the texture command.
const Frames = preload("res://scripts/rendering/asset_frames.gd")
const RetroDining = preload("res://scripts/rendering/retro_dining.gd")
const DiningHit = preload("res://scripts/gameplay/dining_hit.gd")
const RegionSprite = preload("res://scripts/rendering/atlas_sprite.gd")
var frame_parts := []
var frame_fallbacks := {}
var traffic_cursor := 0
var traffic_passes := 0
var frame_actor_passes := 0
var frame_item_passes := 0
var frame_actor_us := 0
var frame_filter: ShaderMaterial
var frame_rings := 0
var frame_geometry := 0
var frame_legacy := {}

func _submit_native_world_shape(method: StringName, arguments: Array, placement: Transform2D) -> void:
	if frame_library != null and not native_world_shapes.has(canvas_stream.cursor):
		frame_geometry += 1
	super._submit_native_world_shape(method,arguments,placement)

func _count_legacy(key: String):
	frame_legacy[key] = int(frame_legacy.get(key,0)) + 1

# Only reuse a fully painted body. The frame-local order and contact clock
# still advance, and the cue is evaluated independently of the body.
# Owned by a single waiting pose. A new pose (including a blink) drops
# this record. The table can change direction when a different guest leaves.
class DinerContact:
	var target: Vector2
	var direction: Vector2
	var anchor: Vector2
	var origin: Vector2
	var tile: Vector2
	var scale: float
	var reach: Vector2


func _reuse_diner(row:Dictionary)->bool:
	var guest:Dictionary=row.entry
	if not guest.get("seated",false) or guest.phase not in ["ordering","cooking","drinking"]:return false
	if not _native_guest_progress_key or not use_native_object_nodes or game.editing or opacity!=1.0 or not canvas_stream.active:return false
	if guest.get("dismounting",false) or row.get("reach_overlay",false) or row.get("hide_reach",false):return false
	if guest.has("art_species") or guest.has("art_hat") or guest.has("art_shirt") or guest.has("art_service_kind"):return false
	if guest.get("art_tool","none")!="none" or guest.get("art_payload","none")!="none":return false
	var id:=int(guest.id)
	var key:=Vector3i(id,0,0)
	var saved:Dictionary=waiting_poses.get(key,{})
	if saved.is_empty() or saved.rest==null or not is_same(saved.rest,motion.rest_snapshot(row.motion_key)):return false
	# A removed outfit or a previously split reach must also invalidate.
	if saved.pose.has("appearance") or saved.pose.has("outfit") or saved.pose.has("headwear") or saved.pose.get("hide_reach",false):return false
	if seat_blends.get(id,1.0)!=1.0 or saved.blink!=(fposmod(game.animation_time+id*1.73,4.6)<.13):return false
	var record:Dictionary=game.service_guests.get(id,{})
	if saved.action!=CheckoutArt.guest_action(guest,record) or _drink_in_hand(guest,record):return false
	var node=residents.get(key)
	if not _ready_diner(node,saved):return false
	var facing:Dictionary=character_facings.get(row.motion_key,{})
	if facing.is_empty() or facing.mirror!=saved.pose.mirror or facing.back!=saved.pose.view_back:return false
	var table:Dictionary=_presentation_item(int(guest.table_id))
	if table.is_empty() or table.kind!="table":return false
	var target:=Vector2(table.x+.5,table.z+.5)
	if target-Vector2(guest.x,guest.z)!=saved.look:return false
	var scale_factor:float=ui_scale*zoom*(1.55 if game.wall_detail else 1.0)
	var face:=float(facing.mirror)
	var direction:Vector2=_table_guest_direction(int(table.id))
	var contact:DinerContact=saved.get("contact")
	if (contact==null or contact.anchor!=row.anchor or contact.target!=target
			or contact.direction!=direction or contact.origin!=origin
			or contact.tile!=tile or contact.scale!=scale_factor):
		contact=DinerContact.new()
		contact.target=target
		contact.direction=direction
		contact.anchor=row.anchor
		contact.origin=origin
		contact.tile=tile
		contact.scale=scale_factor
		var ground:Vector2=(iso(target.x,target.y)-row.anchor)/scale_factor
		var point:Vector2=ground+_table_surface_point(int(table.id))
		contact.reach=Vector2(point.x*face,point.y)-Vector2(4,-2)
		saved.contact=contact
	var progress:=clampf(float(guest.get("elapsed",0.0))/maxf(.01,float(guest.get("duration",1.0))),0.0,1.0)
	# Placing an existing body does not need to change the vector painter's
	# raster transform. Symbols establish their own upright transform.
	var placement:=Transform2D(0.0,Vector2(face,1)*scale_factor,0.0,row.anchor+_presentation_offset)
	_submit_diner(key,node,contact.reach,progress,placement)
	_guest_symbol(row,false,saved.pose,saved)
	art_transform(Vector2.ZERO)
	return true

func _ready_diner(node,saved:Dictionary)->bool:
	return (node!=null and node.generation!=canvas_stream.frame_id
		and node.paint_revision==saved.revision and node.painted_revision==saved.revision
		and node.contacts.size()==1 and node.has_meta(&"rest_contacts")
		and node.appearance.size()==2 and node.appearance[1]==frame_library)

func _place_retained_actor(key:Vector3i,node:NativeDrawNode,placement:Transform2D):
	_assign_resident(key,node,canvas_stream.cursor)
	if (node.transform!=placement or not node.visible or node.artist!=self
			or node.paint_opacity!=opacity or node.modulate!=self_modulate
			or node.light_mask!=light_mask or node.visibility_layer!=visibility_layer):
		node.configure(self,node.paint,node.appearance,placement)

func _submit_diner(key:Vector3i,node:NativeDrawNode,reach:Vector2,progress:float,placement:Transform2D):
	_place_retained_actor(key,node,placement)
	var anchors: Transform2D = node.get_meta(&"rest_contacts")
	node.contacts[0].target_error = anchors.x.distance_to(reach)
	node.contacts[0].prop_target_error = anchors.y.distance_to(reach)
	node.contacts[0].progress = progress
	node.contact_progress = progress
	node.generation = canvas_stream.frame_id
	_next_objects.append(node)
	canvas_stream.cursor += 1

# A single snapshot per resident. Never retain a mutable simulation row or
# share the caller's pose with the deferred painter. Only the scale-independent
# atlas path qualifies; the compatibility renderer owns its own material key.
class RestingStaff:
	var revision: int
	var action: String
	var role: String
	var blink: bool
	var reach: Vector2
	var pose: Dictionary

var resting_staff: Dictionary = {}

func _reuse_staff(key:Vector3i, action:String, role:String, pose:Dictionary, reach:Vector2, progress:float) -> bool:
	var saved:RestingStaff=resting_staff.get(key)
	if saved==null or saved.action!=action or saved.role!=role or saved.reach!=reach:return false
	if saved.blink!=(fposmod(game.animation_time+key.x*1.73,4.6)<.13) or saved.pose!=pose:return false
	var node:NativeDrawNode=residents.get(key)
	if (node==null or node.generation==canvas_stream.frame_id or node.paint_revision!=saved.revision
			or node.painted_revision!=saved.revision or node.appearance.size()!=2
			or node.appearance[1]!=frame_library):return false
	_place_retained_actor(key,node,_art_transform)
	if action=="standby":
		node.contact_progress=progress
		for contact in node.contacts:contact.progress=progress
	node.generation=canvas_stream.frame_id
	_next_objects.append(node)
	canvas_stream.cursor+=1
	return true


func character(p:Vector2,id:int,staff=false,moving=false,seated=false,action="idle",progress=0.0,reach=Vector2(18,-28),look=Vector2(1,0),payload="none",tool="none",pose={},role="chef"):
	var start := Time.get_ticks_usec() if frame_library != null else 0
	var resting:bool=(staff and not moving and not seated and p==Vector2.ZERO
			and (action=="standby" or (action=="idle" and progress==0.0))
			and payload=="none" and tool=="none" and pose.has("reach_overlay")
			and not pose.reach_overlay and not pose.get("hide_reach",false)
			and not pose.has("appearance") and not pose.has("headwear") and role!="waiter"
			and pose.get("seat_mix",0.0)==0.0 and frame_library!=null and persistent
			and use_native_object_nodes and canvas_stream.active and not game.editing and opacity==1.0)
	var staff_key:=Vector3i(id,1,0)
	if resting and _reuse_staff(staff_key,action,role,pose,reach,progress):
		frame_actor_us+=Time.get_ticks_usec()-start
		return
	# Only the fully seated compatibility pose is independent of reach.
	# Preserve blink, clothing, heading and every incoming motion field.
	var quiet: bool = frame_library != null and _native_guest_progress_key and _native_indoor_guest_call and not staff and not moving and seated and action in ["ordering","waiting_meal","waiting_drink"] and payload=="none" and tool=="none" and pose.get("seat_mix",0.0)==1.0 and not pose.get("dismounting",false) and not pose.get("reach_overlay",false) and not game.editing and opacity==1.0 and canvas_stream.active and use_native_object_nodes
	var key := Vector3i(id,0,0)
	if quiet:
		var saved = waiting_poses.get(key)
		var node = residents.get(key)
		var blink := fposmod(game.animation_time+id*1.73,4.6)<.13
		if saved != null and _ready_diner(node,saved) and saved.action==action and saved.blink==blink and saved.pose==pose and saved.point==p and saved.look==look:
			saved.rest=motion.rest_snapshot("guest_%s"%id)
			_submit_diner(key,node,reach,progress,_art_transform)
			frame_actor_us += Time.get_ticks_usec()-start
			return
	super.character(p,id,staff,moving,seated,action,progress,reach,look,payload,tool,pose,role)
	if resting:
		var node:NativeDrawNode=residents.get(staff_key)
		if (node!=null and node.generation==canvas_stream.frame_id and node.appearance.size()==2
				and node.appearance[1]==frame_library and native_object_nodes.get(canvas_stream.cursor-1)==node):
			var saved:=RestingStaff.new()
			saved.revision=node.paint_revision
			saved.action=action
			saved.role=role
			saved.reach=reach
			saved.pose=pose.duplicate(true)
			saved.blink=node.appearance[0][12].blink
			resting_staff[staff_key]=saved
	if quiet:
		var owner = residents.get(key)
		if owner != null and owner.generation==canvas_stream.frame_id and owner.appearance.size()==2 and owner.appearance[1]==frame_library:
			waiting_poses[key] = {"rest":motion.rest_snapshot("guest_%s"%id),"revision":owner.paint_revision,"action":action,"point":p,"look":look,"pose":pose.duplicate(true),"blink":owner.appearance[0][12].blink}
	if frame_library != null:frame_actor_us += Time.get_ticks_usec()-start


func _fallback_frame(key: String):
	frame_fallbacks[key] = int(frame_fallbacks.get(key,0)) + 1
var frame_inventory := {}
var dining_inventory := {}
var waiting_poses := {}
var station_generation := -1
var station_drinks: Variant
var station_motion := {}
var station_heat := {}
var table_directions := {}

func _finish_drawing_lookups() -> void:
	_clear_station_inputs()
	super._finish_drawing_lookups()

func _ensure_station_inputs():
	if station_generation == canvas_stream.frame_id:return
	station_generation = canvas_stream.frame_id
	_clear_station_inputs()

func _clear_station_inputs():
	station_drinks = null
	station_motion.clear()
	station_heat.clear()
	table_directions.clear()

var _table_surfaces:Dictionary={}

func _table_surface_point(table_id:int,drink=false)->Vector2:
	if not live_world:return super._table_surface_point(table_id,drink)
	var direction=_table_guest_direction(table_id)
	if not _table_surfaces.has(direction):
		# Unit cardinal/diagonal arrangements recur across unrelated tables.
		if _table_surfaces.size()>=16:return super._table_surface_point(table_id,drink)
		_table_surfaces[direction]=DiningPlacement.layout(direction)
	var layout=_table_surfaces[direction]
	return layout.cup if drink else layout.plate

func _table_guest_direction(table_id:int) -> Vector2:
	if frame_library == null or _drawing_guest_rows == null:return super._table_guest_direction(table_id)
	if not table_directions.has(table_id):table_directions[table_id] = super._table_guest_direction(table_id)
	return table_directions[table_id]

func _stove_heat_state(item_id:int) -> Dictionary:
	if frame_library == null or _drawing_guest_rows == null:return super._stove_heat_state(item_id)
	_ensure_station_inputs()
	if not station_heat.has(item_id):station_heat[item_id] = super._stove_heat_state(item_id)
	return station_heat[item_id]

func _stove_vessel_motion(item_id:int) -> Dictionary:
	if frame_library == null or _drawing_guest_rows == null:return super._stove_vessel_motion(item_id)
	_ensure_station_inputs()
	if not station_motion.has(item_id):station_motion[item_id] = super._stove_vessel_motion(item_id)
	return station_motion[item_id]

# Preserve authoritative record order, including duplicate pickups. A
# reservation is visible only for the waiter with the matching job token.
func _drinks_for(station:int) -> Array:
	_ensure_station_inputs()
	if station_drinks == null:
		station_drinks = {}
		var workers := {}
		for staff in game.staff_states:
			if staff.get("art_action","") != "preparing_drink":continue
			var key := Vector3i(staff.art_target_id,staff.art_guest_id,staff.job_token)
			if not workers.has(key):workers[key] = clampf((float(staff.art_phase)-.15)/.70,0.0,1.0)
		for record in game.service_guests.values()+game.floor_tasks.messes.values():
			var owner: String = record.get("drink_owner","")
			if owner not in ["station","beverage"]:continue
			var id: int = record.get("drink_target_id" if owner=="station" else "drink_station_id",-1)
			var fill: float = 1.0 if owner=="station" else workers.get(Vector3i(id,record.guest.id,record.token),-1.0)
			if fill < 0:continue
			if not station_drinks.has(id):station_drinks[id] = []
			station_drinks[id].append(fill)
	var result: Array = station_drinks.get(station,[])
	if _drawing_guest_rows == null:station_drinks = null
	return result


func _ready():
	super._ready()
	if frame_parts.is_empty() and frame_library == null:return
	if frame_library == null:frame_library = Frames.new()
	for part in frame_parts:
		if not part is String or not frame_library.from_static(furniture_art.static_atlas,part):
			frame_library = null
			return
	ground_art = PaletteFloor.new()
	_prepare_kitchen()
	if frame_library.cells.has("rig/shadow"):
		directional_character = AtlasPose.new()
		if frame_library.cells.has("rig/tablet-front"):directional_character.waiter_tablet = Tablet.new()

var frame_revision := -1
var frame_model
var frame_binds := 0
var frame_builds := 0
var frame_sorts := 0
var frame_picker
var _last_order: Array[int] = []
var _last_depths := PackedFloat64Array()
var _last_keys := PackedStringArray()
var _depth_changed := PackedByteArray()
var _foreground_slots := {}

# W packed each colour and heading once. The traffic simulation keeps a
# stable ordered lane array. Parking and rotated vehicles have separate poses.
func retain_native_car(at: Vector2, heading: Vector2, tint, oriented: bool) -> bool:
	if frame_library != null and canvas_stream.active and use_native_object_nodes:
		var id := "car/" + str(int(heading.y)) + str(tint)
		if not oriented:
			traffic_cursor += 1
			var cell = frame_library.cells.get(id)
			if cell != null and not game.wall_detail and opacity == 1.0:
				var placement := Transform2D(0,Vector2.ONE*(tile.x/39.0),0,iso(at.x,at.y)+_presentation_offset)
				_present_layer(["road",traffic_cursor],cell,placement)
				traffic_passes += 1
				return true
		_fallback_frame("oriented/" + id if oriented else id)
	return super.retain_native_car(at,heading,tint,oriented)

# Picking may precede the first presentation tick after a commit. Only that
# tick has already collected the dirty IDs for this revision.
# Signed interactive stations keep the same inherited body, split
# foreground, hand contact and hit cells in both presentation backends.
func _owns_signed_station(entry:Dictionary)->bool:
	if entry.get("kind")=="sink" and basic_sink!=null:return true
	return entry.get("kind")=="beverage" and plain_water!=null and plain_water.owns(self,int(entry.get("rot",0)),int(entry.get("id",-1)))

func _sync_frame_inventory(incremental:bool=false):
	var model = game.model
	if frame_model == model and frame_revision == model.revision:return
	frame_model = model
	frame_revision = model.revision
	if incremental and layout_model==model and layout_revision!=model.revision:
		for id in changed_items:
			frame_inventory.erase(id)
			dining_inventory.erase(id)
	else:
		frame_inventory.clear()
		dining_inventory.clear()
		waiting_poses.clear()
		resting_staff.clear()
	for entry in (changed_items.values() if incremental and layout_model==model and layout_revision!=model.revision else model.items):
		if entry==null or _owns_signed_station(entry):continue
		var kind: String = entry.kind
		var asset = frame_library.assets.get(kind)
		if asset == null or model._catalog_slot(kind) < 0 or asset.footprint != model.furniture_size(kind):continue
		# Dining sets, ground and counters have additional physical passes.
		if kind in ["rug","chair","bench","table","counter","register"]:continue
		var turn := posmod(int(entry.get("rot",0)),4)
		var layers := []
		super.append_furniture_layers(layers,entry,Vector2.ZERO)
		var clips: Dictionary = asset.directions[turn]
		var idle: Array = clips.idle.sample(0.0)
		var bindings := []
		for layer in idle:
			if layer.plane == "body":bindings.append([["item",entry.id,layer.slot],layer.cell])
		var row := {"entity":layers[0],"clips":clips,"idle":idle,"bindings":bindings}
		layers[0].tie_key = "item" + str(entry.id)
		frame_inventory[int(entry.id)] = row
		row.dynamic = kind in ["stove","sink","beverage"]

func append_furniture_layers(entities:Array,entry:Dictionary,meal_offset:Vector2):
	if frame_library != null and not game.editing and not entry.get("preview",false) and entry.kind in ["table","chair"]:
		var turn: int = _chair_rotation(entry) if entry.kind == "chair" else entry.get("rot",0)
		var rows: Array = dining_inventory.get(entry.id,[])
		var depth: float = float(entry.x+entry.z)+1+meal_offset.x+meal_offset.y
		if rows.is_empty() or not is_same(rows[0].entry,entry) or rows[0].depth != depth or rows[0].meal_offset != meal_offset or rows[0].turn != turn or rows[0].kind != entry.kind:
			rows = []
			super.append_furniture_layers(rows,entry,meal_offset)
			for row in rows:
				row.kind = entry.kind
				row.turn = turn
				row.tie_key = row.type+str(entry.id)
				row.binding = ["dining",entry.id,row.type]
			dining_inventory[entry.id] = rows
		entities.append_array(rows)
		return
	if frame_library != null and not entry.get("preview",false) and frame_inventory.has(entry.id):
		entities.append(frame_inventory[entry.id].entity)
	else:
		super.append_furniture_layers(entities,entry,meal_offset)

func painter_order(entities:Array)->Array[int]:
	if frame_library == null:return super.painter_order(entities)
	# The compatibility painter also uses these buffers. It invalidates any
	# previously retained live ordering, even for an equal population.
	_order_changed=true
	# Start in the previous native order and walk only crossed neighbours,
	# as in persistent_painter. Rebuild on membership or tie ambiguity.
	var reset := _last_order.size() != entities.size()
	var moved := false
	_foreground_slots.clear()
	_depth_changed.resize(entities.size())
	_last_depths.resize(entities.size())
	_last_keys.resize(entities.size())
	for i in entities.size():
		var e: Dictionary = entities[i]
		if e.type == "beverage_foreground":_foreground_slots[e.entry.id] = true
		_depth_changed[i] = int(_last_depths[i] != e.depth)
		var key: String = e.tie_key if e.has("tie_key") else str(e.type)+str(e.entry.get("id",0))
		if _last_keys[i] != key:
			reset = true
			_last_keys[i] = key
		if _last_depths[i] != e.depth:
			moved = true
			_last_depths[i] = e.depth
	return _repair_order(entities.size(),moved,reset)

var _slots_reordered:=false

func _repair_order(count:int,moved:bool,reset:bool)->Array[int]:
	_slots_reordered=reset
	if moved and not reset:
		var shifts := 0
		for i in range(1,_last_order.size()):
			var slot := _last_order[i]
			var j := i
			while j>0:
				var prev := _last_order[j-1]
				# An unchanged tied pair already has the original painter's order.
				if not _depth_changed[slot] and not _depth_changed[prev]:break
				if is_equal_approx(_last_depths[slot],_last_depths[prev]) and (_last_depths[slot]!=_last_depths[prev] or _last_keys[slot]==_last_keys[prev]):
					reset = true
					break
				if not _frame_before(slot,prev):break
				_last_order[j] = prev
				shifts += 1
				j -= 1
			if reset or shifts > count:
				reset = true
				break
			_last_order[j] = slot
		_slots_reordered=reset or shifts>0
	if reset:
		frame_sorts += 1
		_last_order.resize(count)
		for i in count:_last_order[i] = i
		_last_order.sort_custom(_frame_before)
	return _last_order

func _frame_before(a: int,b: int) -> bool:
	var ad := _last_depths[a]
	var bd := _last_depths[b]
	return ad < bd if not is_equal_approx(ad,bd) else _last_keys[a] < _last_keys[b]

func _present_layer(key: Array, cell: Frames.Cell, placement: Transform2D):
	var order: int = canvas_stream.cursor
	var node = residents.get(key)
	if node == null:
		frame_builds += 1
	if node == null or node.draw_order != order or native_object_nodes.get(order) != node:
		_assign_resident(key,node,order)
		node = native_object_nodes[order]
	if node.appearance.is_empty():
		var sprite := RegionSprite.new()
		# Interactive sprites retain the exact bilinear pick kernel.
		if key[0] == "road":
			if frame_filter == null:frame_filter = Frames.magnification_filter(false)
			sprite.material = frame_filter
		node.add_child(sprite)
		node.set_meta(&"frame_sprite",true)
		node.appearance = [["frame"],null,sprite]
	if node.appearance[1] != cell:
		frame_binds += 1
		node.appearance[1] = cell
		cell.bind_to(node.appearance[2])
	if node.transform != placement:node.transform = placement
	if node.modulate != self_modulate:node.modulate = self_modulate
	if node.light_mask != light_mask:node.light_mask = light_mask
	if node.visibility_layer != visibility_layer:node.visibility_layer = visibility_layer
	if not node.visible:node.show()
	node.generation = canvas_stream.frame_id
	_next_objects.append(node)
	canvas_stream.cursor += 1

func _station_layers(entry: Dictionary, row: Dictionary) -> Array:
	if game.editing:return row.idle
	var clip := "idle"
	var progress := 0.0
	match entry.kind:
		"stove":
			if _has_stove_output(entry.id):
				clip = "ready"
			else:
				var heat := _stove_heat_state(entry.id)
				if not heat.is_empty():
					if heat.strength == 0:return []
					clip = "cooking"
					progress = heat.elapsed / maxf(.001,heat.elapsed + heat.remaining)
					if not row.clips.has(clip):return []
					return row.clips[clip].sample(progress if row.clips[clip].clock == "progress" else heat.elapsed)
		"sink":
			var state = _sink_draw_row(entry.id)
			if state == null or not state.get("drops",[]).is_empty():return []
			if not state.is_empty() and not state.ids.is_empty():
				clip = "dishes_%d" % state.ids.size()
				if not state.washers.is_empty():
					clip = "washing_%d" % state.ids.size()
					progress = state.washers[0].get("art_phase",0.0)
		"beverage":
			for record in game.service_guests.values():
				var fill := _station_drink_fill(record,entry.id)
				if fill >= 0:
					clip = "cup"
					progress = fill
					break
	if clip == "idle":return row.idle
	if not row.clips.has(clip):return []
	var sequence: Frames.Clip = row.clips[clip]
	return sequence.sample(game.animation_time if sequence.clock == "seconds" else progress)

func _frame_item(entity:Dictionary)->bool:
	if _try_frame_item(entity):
		frame_item_passes += 1
		return true
	_fallback_frame("item/" + str(entity.entry.kind) + "/" + str(entity.type))
	return false

# Authored stove frames own the complete station, including heat and handoff.
# The generic station must not submit a second fixed base beneath them.
func _authored_stove(entry: Dictionary) -> bool:
	return entry.kind == "stove" and furniture_art.get_script() == preload("res://scripts/rendering/asset_stove.gd")

func _try_frame_item(entity:Dictionary)->bool:
	if not canvas_stream.active or not use_native_object_nodes or opacity != 1.0:return false
	var entry: Dictionary = entity.entry
	if _owns_signed_station(entry):return false
	if _authored_stove(entry):
		return furniture_art.draw_item(self, "stove", Vector2.ZERO, int(entry.rot), int(entry.id))
	if entry.kind == "register" and not entry.get("preview",false):
		var state = CheckoutArt.register_visual_state(self,entry.id)
		var phase = "recent" if state.recent else ("paying" if state.light == "e2c973" else "idle")
		var cell = frame_library.cells.get("rig/register-%s-%s" % [int(entry.rot),phase])
		if cell != null:
			_present_layer(["register",entry.id],cell,_art_transform)
			return true
	if entry.kind in ["table","chair"] and not entry.get("preview",false):
		var cell
		if entity.has("binding"):
			var variant := _drawing_furniture_variant(entry)
			var direction := _table_guest_direction(entry.id) if entry.kind=="table" else Vector2.ZERO
			if entity.get("variant") != variant or entity.get("direction") != direction:
				entity.variant = variant
				entity.direction = direction
				entity.cell = dining_cell(entity)
			cell = entity.cell
		else:cell = dining_cell(entity)
		if cell == null:return false
		if entity.has("binding"):_present_layer(entity.binding,cell,_art_transform)
		else:_present_layer(["dining",entry.id,entity.type],cell,_art_transform)
		if entry.kind == "table" and not game.editing and not live_world:_meal(entry.id)
		return true
	var row = frame_inventory.get(entry.id)
	if entry.get("preview",false):return false
	if row == null:
		if kitchen_ready and entry.kind in ["stove","sink","beverage"]:
			_present_station(entry,entity.type)
			return true
		return false
	if not row.dynamic or game.editing:
		for binding in row.bindings:_present_layer(binding[0],binding[1],_art_transform)
		return true
	var layers: Array = _station_layers(entry,row)
	if layers.is_empty():return false
	var front: bool = entity.type == "beverage_foreground"
	var split := _foreground_slots.has(entry.id)
	if split and not layers.any(func(layer):return layer.plane == "foreground"):return false
	for layer in layers:
		if split and (layer.plane == "foreground") != front:continue
		_present_layer(["item",entry.id,layer.slot],layer.cell,_art_transform)
	return true

func dining_cell(entity: Dictionary):
	var entry: Dictionary = entity.entry
	var rear: bool = entity.type == "chair_back"
	var turn: int = entry.get("rot",0)
	if entry.kind == "chair":turn = entity.rot if rear else _chair_rotation(entry)
	var variant := _drawing_furniture_variant(entry)
	if variant == "retro_single":
		return RetroDining.layer(entry.kind, rear, turn)
	if frame_library == null:return null
	var style := _dining_style(entry.id,variant)
	var vase := _table_vase_point(entry.id) if entry.kind == "table" else Vector2.ZERO
	var cell = frame_library.dining.get([entity.type,entry.kind,turn,variant,style,vase])
	if cell != null or entry.kind != "chair" or style != "basic":return cell
	return frame_library.cells.get(furniture_art.static_atlas.key("chair_back" if rear else "chair_seat",turn))

func frame_pick(screen: Vector2) -> int:
	_sync_frame_inventory()
	if frame_picker == null:frame_picker = DiningHit.new()
	return frame_picker.pick(game,screen)

func frame_covers(id: int, local: Vector2) -> bool:
	for layer in frame_inventory[id].idle:
		if layer.plane == "body" and layer.cell.covers(local):return true
	return false

func _frame_actor(entity:Dictionary,pose:Dictionary,action:String,moving:bool,seated:bool,payload:String,progress:float,reach:Vector2)->bool:
	var start := Time.get_ticks_usec()
	# Authored species are identified by the frame library. They need no
	# parallel registration with the compatibility character painter.
	var ok: bool = entity.entry.has("art_species") and _try_frame_actor(entity,pose,action,moving,seated,payload,progress,reach)
	frame_actor_us += Time.get_ticks_usec() - start
	if ok:frame_actor_passes += 1
	elif entity.entry.has("art_species") or not directional_character is AtlasPose:
		_fallback_frame("actor/" + str(entity.entry.get("art_species",entity.type)) + "/" + action)
	return ok

func _try_frame_actor(entity:Dictionary,pose:Dictionary,action:String,moving:bool,seated:bool,payload:String,progress:float,reach:Vector2)->bool:
	if not canvas_stream.active or not use_native_object_nodes or opacity != 1.0:return false
	var actor: Dictionary = entity.entry
	if entity.type=="staff" and action in ["preparing_drink","collecting_drink"] and _owns_signed_station(_presentation_item(int(actor.get("art_target_id",-1)))):return false
	if pose.get("dismounting",false) or (pose.seat_mix > 0 and pose.seat_mix < 1):return false
	var layers: Array = frame_library.actor_layers(actor,entity.type=="staff",pose.view_back,pose.mirror<0,
		action,moving,seated,payload,progress,pose.get("phase",0.0),game.animation_time)
	if layers.is_empty():return false
	var overlay := bool(entity.get("reach_overlay",false))
	var split := overlay or bool(entity.get("hide_reach",false))
	var has_reach := false
	var has_contact := false
	for layer in layers:
		if layer.plane == "reach":has_reach = true
		if layer.attach == "reach" and (not split or layer.plane == "reach"):has_contact = true
		if layer.attach == "carry" and not pose.has("carry_hand"):return false
	if split and (not has_reach or not has_contact):return false
	if action in ["cooking","washing","eating","paying","taking_payment","placing_plate","preparing_drink","collecting_plate","collecting_drink","serving","wiping","dropping_dishes"] and not has_contact:return false
	var actor_id = actor.node.get_instance_id() if entity.type == "staff" else actor.id
	var face := Vector2(pose.mirror,1)
	var placement := _art_transform.scaled_local(face)
	for layer in layers:
		if split and (layer.plane == "reach") != overlay:continue
		var at := placement
		if layer.attach != "":
			var target: Vector2 = reach if layer.attach == "reach" else pose.carry_hand
			at = placement.translated_local(target * face - layer.cell.anchors[layer.attach])
		_present_layer([entity.type,actor_id,layer.slot],layer.cell,at)
	return true

# Keep the live solver and its exact contacts, tool targets and split ordering.
# W artwork is addressed by appearance, never by recorded actor or tick.
var frame_pose_calls := 0
var frame_pose_layers := 0

func _rig_cell(id: String):
	var cell = frame_library.cells.get("rig/"+id)
	if cell == null or native_draw_target == null or opacity != 1.0:
		_fallback_frame("rig/"+id)
		_count_legacy("rig/"+id)
		return null
	frame_pose_layers += 1
	return cell

# Keep atlas commands on the actor's own retained CanvasItem. Parent
# commands paint before children, so once a line, group or other child
# intervenes, all remaining layers must follow it in the usual slots.
var _atlas_owner: Node2D
var _atlas_prefix := []
var _atlas_used := 0
# Shared immutable atlas names, independent of the live texture resource.
var _head_keys := {}
var _body_keys := {}

func _actor_texture(cell: Frames.Cell, rect: Rect2, uv: Rect2, tint: Color, xf: Transform2D):
	if _atlas_owner != null and native_draw_target == _atlas_owner and native_draw_target.shape_cursor == 0:
		_atlas_owner.draw_set_transform_matrix(xf)
		_atlas_owner.draw_texture_rect_region(cell.texture,rect,uv,tint,false,true)
		# Picking needs only the most recent commands of this actor.
		# Reuse its slots while leaving the CanvasItem painter order intact.
		if _atlas_used==_atlas_prefix.size():
			_atlas_prefix.append([xf,[cell.texture,rect,uv,tint,false,true]])
		else:
			var command:Array=_atlas_prefix[_atlas_used]
			command[0]=xf
			if command[1].is_read_only():
				command[1]=[cell.texture,rect,uv,tint,false,true]
			else:
				var args:Array=command[1]
				args[0]=cell.texture
				args[1]=rect
				args[2]=uv
				args[3]=tint
		_atlas_used+=1
	else:
		native_draw_target.submit_shape(&"draw_texture_rect_region",[cell.texture,rect,uv,tint,false,true],xf)

func _rig_stamp(id: String, point: Vector2, angle := 0.0) -> bool:
	var cell = _rig_cell(id)
	if cell == null:return false
	var xf: Transform2D = native_command_transform * Transform2D(angle,point)
	_actor_texture(cell,cell.bounds,cell.region,Color.WHITE,xf)
	return true

func _draw_head(p:Vector2,species:int,away:bool,blink:bool,chef_hat:bool,blocked:bool,view:int=-1):
	if directional_character is AtlasPose:
		if view in [0,3]:
			var variant_key:int=species*16+int(away)*8+int(blink)*4+int(chef_hat)*2+int(blocked and not away)
			if not _head_keys.has(variant_key):
				var head := ["head",species,away,blink,chef_hat,DirectionalCharacter.FUR[species]]
				if blocked and not away:head.append(true)
				_head_keys[variant_key]=str(head)
			if _rig_stamp(_head_keys[variant_key],p):return
		else:_count_legacy("head/view/"+str(view)+"/blocked/"+str(blocked))
	super._draw_head(p,species,away,blink,chef_hat,blocked,view)

# Immutable per-outfit layer bindings. A walking actor updates transforms
# and picking through its existing CanvasItem, without rebuilding the layer
# list. Keep the general painter for split contacts, tools and transitions.
class StrideParts:
	# One most recent lower-body pose per bounded outfit binding. No
	# references to actors, snapshots or a previous canvas placement.
	var lower_inputs: Array
	var lower_transforms: Array[Transform2D]
	var cells: Array
	var pick_regions: Array
	var tints: Array
	var far_arm: Vector2
	var near_arm: Vector2

var _stride_parts := {}
var _stride_library

func _stride_binding(species:int, away:bool, staff:bool, opts:Dictionary) -> StrideParts:
	if _stride_library != frame_library:
		_stride_parts.clear()
		_stride_library = frame_library
	var key := [species,away,staff,opts.shirt,opts.blink,opts.chef_hat]
	if _stride_parts.has(key):return _stride_parts[key]
	var parts := StrideParts.new()
	var suffix := "-back" if away else ""
	var ids := ["shadow","af-whole","lf-whole","sf"+suffix,"ln-whole",
		str(["body",species,away,opts.shirt]), "sn"+suffix]
	if staff or away:ids.append(str(["wear",species,away,staff]))
	ids.append("an-whole")
	ids.append(str(["head",species,away,opts.blink,opts.chef_hat,DirectionalCharacter.FUR[species]]))
	parts.cells = []
	for id in ids:
		var cell = frame_library.cells.get("rig/"+id)
		if cell == null:return null
		parts.cells.append(cell)
	parts.far_arm = Vector2(-6,-26.5) if away else Vector2(6,-26.5)
	parts.near_arm = Vector2(7,-24) if away else Vector2(-7,-24)
	parts.tints = [Color.WHITE,Color("b77d42" if species==1 else "ded2b0"),Color("938b6c"),
		Color.WHITE,Color("a19774"),Color.WHITE,Color.WHITE]
	if staff or away:parts.tints.append(Color.WHITE)
	parts.tints.append(Color(DirectionalCharacter.FUR[species]))
	parts.tints.append(Color.WHITE)
	# The region, texture and tint belong to the outfit, not to a gait
	# sample. A resident keeps just its transform and this read-only region.
	for i in parts.cells.size():
		var cell:Frames.Cell=parts.cells[i]
		var region:=[cell.texture,cell.bounds,cell.region,parts.tints[i],false,true]
		region.make_read_only()
		parts.pick_regions.append(region)
	if _stride_parts.size()>=256:_stride_parts.clear()
	_stride_parts[key]=parts
	return parts

# A contiguous run shares one recipient. Keep the painter and hit tester
# on the same outfit regions and transforms, including split work poses.
func _submit_pose_layers(parts:StrideParts,poses:Array,offset:int,local_stride:=false)->void:
	var direct:bool=local_stride or (_atlas_owner!=null and _atlas_owner==native_draw_target and native_draw_target.shape_cursor==0)
	for i in poses.size():
		var region:Array=parts.pick_regions[i+offset]
		var xf:Transform2D=poses[i] if local_stride else native_command_transform*poses[i]
		if not direct:
			native_draw_target.submit_shape(&"draw_texture_rect_region",region,xf)
			continue
		_atlas_owner.draw_set_transform_matrix(xf)
		_atlas_owner.draw_texture_rect_region(region[0],region[1],region[2],region[3],false,true)
		if _atlas_used==_atlas_prefix.size():
			_atlas_prefix.append([xf,region])
		else:
			var command:Array=_atlas_prefix[_atlas_used]
			command[0]=xf
			command[1]=region
		_atlas_used+=1
	frame_pose_layers+=poses.size()

# The same layer ordering is used for work, dining and locomotion. An
# arm crossing in front of the body still goes through the child slots.
func _draw_bound_body(origin:Vector2,legs:Dictionary,species:int,away:bool,staff:bool,options:Dictionary)->bool:
	var parts := _stride_binding(species,away,staff,options)
	if parts==null:return false
	var fh:Vector2=legs.far_hip
	var nh:Vector2=legs.near_hip
	var ff:Vector2=legs.far_foot
	var nf:Vector2=legs.near_foot
	var fa:Vector2=legs.far_axis
	var na:Vector2=legs.near_axis
	var inputs := [origin,fh,nh,ff,nf,fa,na]
	if inputs!=parts.lower_inputs:
		if fa.length_squared()<=.01 or na.length_squared()<=.01 or absf(ff.distance_to(fh)-9.5)>=.0001 or absf(nf.distance_to(nh)-9.5)>=.0001:return false
		var torso := Transform2D(0.0,origin)
		parts.lower_transforms = [
			Transform2D((ff-fh).angle(),origin+fh),Transform2D(fa.angle(),origin+ff),
			Transform2D((nf-nh).angle(),origin+nh),torso,Transform2D(na.angle(),origin+nf)]
		if staff or away:parts.lower_transforms.append(torso)
		parts.lower_inputs=inputs
	_submit_pose_layers(parts,parts.lower_transforms,2)
	return true

func _draw_stride(at:Vector2,species:int,away:bool,phase:float,staff:bool,options:Dictionary,local_stride:=false) -> Dictionary:
	var parts := _stride_binding(species,away,staff,options)
	if parts==null:return {}
	var legs := DirectionalCharacter.leg_pose(options,true,phase,away)
	var origin:Vector2 = at+legs.body
	var swing := sin(phase*TAU)*2.0*clampf(float(options.blend),0,1)
	var far := parts.far_arm
	var near := parts.near_arm
	var far_tip := far+Vector2(-1-swing,10).normalized()*10.5
	var near_target := near+Vector2(1+swing,10)
	var near_tip := near+(near_target-near).normalized()*10.5
	# Preserve the painter's normalization and operation order down to
	# subpixel rounding; shoe axes come from the planted foot solver.
	var ff:Vector2=legs.far_foot
	var nf:Vector2=legs.near_foot
	var fh:Vector2=legs.far_hip
	var nh:Vector2=legs.near_hip
	var fa:Vector2=legs.far_axis
	var na:Vector2=legs.near_axis
	if fa.length_squared()<=.01 or na.length_squared()<=.01 or absf(ff.distance_to(fh)-9.5)>=.0001 or absf(nf.distance_to(nh)-9.5)>=.0001:return {}
	var torso := Transform2D(0.0,origin)
	var poses := [
		Transform2D(0.0,origin+(Vector2(0,2)-legs.body)-Vector2(0,2)),
		Transform2D(((far+(far_tip-far).normalized()*10.5)-far).angle(),origin+far),
		Transform2D((ff-fh).angle(),origin+fh),
		Transform2D(fa.angle(),origin+ff),
		Transform2D((nf-nh).angle(),origin+nh),torso,
		Transform2D(na.angle(),origin+nf)]
	if staff or away:poses.append(torso)
	poses.append(Transform2D(((near+(near_tip-near).normalized()*10.5)-near).angle(),origin+near))
	poses.append(torso)
	_submit_pose_layers(parts,poses,0,local_stride)
	return {"near_hand":origin+near_tip,"carry":origin+options.get("carry_hand",DirectionalCharacter.carry_anchor(away))}

class AtlasPose extends "res://scripts/rendering/directional_character_art.gd":
	func draw(artist:Node2D,at:Vector2,species:int,facing_back:bool,walking=false,phase=0.0,staff=false,side_profile=false,settings:Dictionary={}):
		if (walking and not side_profile and artist._atlas_owner!=null and artist.opacity==1.0
				and settings.action in ["walking","idle"] and settings.payload=="none"
				and settings.role!="waiter" and artist._stride_allowed(settings)
				and artist._supports(settings,staff)):
			var stride:Dictionary=artist._draw_stride(at,species,facing_back,phase,staff,settings)
			if not stride.is_empty():return stride
		var result = super.draw(artist,at,species,facing_back,walking,phase,staff,side_profile,settings)
		if not staff and not walking and settings.get("action") in ["ordering","waiting_meal","waiting_drink"] and artist.native_draw_target != null:
			artist.native_draw_target.set_meta(&"rest_contacts",Transform2D(result.near_hand,result.carry,Vector2.ZERO))
		return result

	func draw_bound_body(legs:Dictionary,species:int,staff:bool,settings:Dictionary)->bool:
		if profile or a._atlas_owner==null or a.opacity!=1.0 or settings.has("appearance"):return false
		if not settings.has_all(["shirt","blink","chef_hat"]):return false
		return a._draw_bound_body(origin,legs,species,back,staff,settings)

	func retain_body_part(part:String,species:int,cloth:String,staff:bool)->bool:
		# Front customers have no apron or tail pass.
		if part == "apparel" and not staff and not back:return true
		var variant_key := ["body",species,back,cloth] if part=="torso" else ["wear",species,back,staff]
		if not a._body_keys.has(variant_key):
			if a._body_keys.size()>=256:a._body_keys.clear()
			a._body_keys[variant_key]=str(variant_key)
		if not profile and a._rig_stamp(a._body_keys[variant_key],origin):return true
		return super.retain_body_part(part,species,cloth,staff)

	func shoe(ankle:Vector2,near:bool,axis_override=Vector2.ZERO):
		var key := ("sn" if near else "sf") + ("-back" if back else "")
		if axis_override.length_squared()>.01 and a._rig_stamp(key,origin+ankle,axis_override.angle()):return
		super.shoe(ankle,near,axis_override)

	func ellipse(p:Vector2,r:Vector2,c):
		if r == Vector2(10,3.1) and c == Color(.37,.42,.29,.12) and a._rig_stamp("shadow",origin+p-Vector2(0,2)):return
		super.ellipse(p,r,c)

	func leg(hip:Vector2,ankle:Vector2,color,width:float,seat_mix:float,axis:Vector2):
		if _stroke("ln" if width>4 else "lf",hip,ankle,Color(color)):return
		super.leg(hip,ankle,color,width,seat_mix,axis)

	func paw(start:Vector2,tip:Vector2,c,width=4.7):
		var finish := start+(tip-start).normalized()*10.5
		if width in [4.4,4.8] and _stroke("an" if width>4.5 else "af",start,finish,Color(c)):return finish
		return super.paw(start,tip,c,width)

	func _stroke(id:String,start:Vector2,tip:Vector2,tint:Color) -> bool:
		var length := tip.distance_to(start)
		var natural := 10.5 if id.begins_with("a") else 9.5
		var full = a.frame_library.cells.get("rig/"+id+"-whole")
		if full != null and absf(length-natural)<.0001:
			var at: Transform2D = a.native_command_transform * Transform2D((tip-start).angle(),origin+start)
			a._actor_texture(full,full.bounds,full.region,tint,at)
			a.frame_pose_layers += 1
			return true
		var cell = a._rig_cell(id)
		if cell == null or tip == start:return false
		var delta := tip-start
		var xf: Transform2D = a.native_command_transform * Transform2D(delta.angle(),origin+start)
		# Stretch only the straight middle of the W ten-unit stroke.
		var bounds: Rect2 = cell.bounds
		var density: float = cell.region.size.x/bounds.size.x
		var target := [bounds.position.x,0.0,length,length+bounds.end.x-10.0]
		var source := [bounds.position.x,0.0,10.0,bounds.end.x]
		for i in 3:
			var rect := Rect2(target[i],bounds.position.y,target[i+1]-target[i],bounds.size.y)
			var uv: Rect2 = cell.region
			uv.position.x += (source[i]-bounds.position.x)*density
			uv.size.x = (source[i+1]-source[i])*density
			a._actor_texture(cell,rect,uv,tint,xf)
		return true

# One source texel per installed cell, as in the G palette pass. Keep
# grout and grain widths in screen pixels across the whole camera sweep.
class PaletteFloor extends "res://scripts/rendering/illustrated_ground.gd":
	var cell
	var surface: ShaderMaterial

	func _build_floor(model):
		floor_mesh = null
		floor_rebuilds += 1
		floor_cells.clear()
		var palette := Image.create_empty(model.MAX_WIDTH,model.MAX_DEPTH,false,Image.FORMAT_RGBA8)
		var lines := Image.create_empty(model.MAX_WIDTH,model.MAX_DEPTH,false,Image.FORMAT_RGBA8)
		for z in model.MAX_DEPTH:
			for x in model.MAX_WIDTH:
				var pos := Vector2i(x,z)
				if not model.is_floor_owned(pos):continue
				var style: String = model.floor_style_at(pos)
				if style.is_empty():continue
				floor_cells.append(pos)
				palette.set_pixelv(pos,floor_palette(style)[posmod(x+z,2)])
				var line := floor_line(style)
				line.a = 1.0 if style == "warm_oak" and (x*7+z*13)%11 == 0 else 0.0
				lines.set_pixelv(pos,line)
		cell = Frames.Cell.new()
		cell.texture = ImageTexture.create_from_image(palette)
		cell.region = Rect2(Vector2.ZERO,palette.get_size())
		cell.bounds = cell.region
		cell.alpha = palette
		if surface == null:
			surface = ShaderMaterial.new()
			var shader := Shader.new()
			shader.code = """
shader_type canvas_item;
uniform sampler2D joints : filter_nearest, repeat_disable;
varying vec4 tint;
void vertex() { tint=COLOR; }
void fragment() {
	vec2 p=UV/TEXTURE_PIXEL_SIZE;
	vec2 dx=dFdx(p), dy=dFdy(p);
	vec2 units=max(vec2(length(vec2(dx.x,dy.x)),length(vec2(dx.y,dy.y))),vec2(0.000001));
	vec2 q=fract(p);
	vec2 uv=(floor(p)+0.5)*TEXTURE_PIXEL_SIZE;
	vec4 base=texture(TEXTURE,uv);
	vec4 line=texture(joints,uv);
	vec2 dist=min(q,1.0-q)/units;
	// Match the original 0.65 px stroke core and Godot's AA feather.
	float scale=1.0/(39.0*max(length(vec2(dx.x-dx.y,dy.x-dy.y)),0.000001));
	float feather=1.25*min(0.65,scale);
	vec2 coverage=clamp(1.0+(vec2(0.325)-dist)/feather,0.0,1.0);
	base.rgb=mix(base.rgb,line.rgb,1.0-(1.0-coverage.x)*(1.0-coverage.y));
	float grain=clamp(1.0+(0.3-abs(q.y-0.4)/units.y)/(1.25*min(0.6,scale)),0.0,1.0);
	grain*=step(0.3,q.x)*step(q.x,0.56)*line.a;
	base.rgb=mix(base.rgb,vec3(0.69,0.56,0.35),0.13*grain);
	COLOR=base*tint;
}
"""
			surface.shader = shader
		surface.set_shader_parameter("joints",ImageTexture.create_from_image(lines))

	func draw_floor(artist):
		if not artist.canvas_stream.active or not artist.use_native_object_nodes:
			if floor_mesh == null:super._build_floor(model_ref.get_ref())
			artist._fallback_frame("floor/non-native")
			super.draw_floor(artist)
			return
		if not floor_cells.is_empty():
			var basis := Vector2(artist.tile.x,artist.tile.y)
			var xf := Transform2D(basis,Vector2(-basis.x,basis.y),artist.origin+artist._presentation_offset)
			var key := ["installed-floor"]
			artist._present_layer(key,cell,xf)
			var sprite: Sprite2D = artist.residents[key].appearance[2]
			if sprite.material != surface:
				sprite.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
				sprite.material = surface
		artist.art_transform(Vector2.ZERO)

# The original kitchen clocks decide position, visibility and painter order.
# The texture pack supplies the pixels. No recorded service states are replayed.
const Worktop = FurnitureArt.KitchenGeometry
var kitchen_ready := false
var kitchen_cells := {}
var kitchen_order := {}
var kitchen_id := -1
var kitchen_slot := 0
var kitchen_turn := 0
var kitchen_sink := false
var kitchen_steam := false
var kitchen_passes := {}
var basin_shader: Shader

func _prepare_kitchen():
	var atlas = furniture_art.static_atlas
	if not atlas.is_ready() or not frame_library.cells.has("rig/lid"):return
	var required := ["lid","plate","dirty","output","pour","hand","stream","disc"]
	for kind in ["jet","cup","vapor"]:
		for index in {"jet":24,"cup":33,"vapor":2}[kind]:required.append(kind+str(index))
	for turn in 4:
		if Worktop.sink_tap_in_front(turn):required.append("tap"+str(turn))
	for name in required:
		var cell = frame_library.cells.get("rig/"+name)
		if cell == null:return
		kitchen_cells[name] = cell
	var alpha = atlas.hit_alpha_for(atlas.texture)
	for kind in ["stove","beverage","sink"]:
		kitchen_order[kind] = []
		for turn in 4:
			var parts := FurnitureArt.part_sequence(kind,turn)
			kitchen_order[kind].append(parts)
			for part in parts:
				if part in ["heat","payload"]:continue
				var key: String = atlas.key(part,turn)
				if not atlas.regions.has(key):return
				var id := "station/"+key
				if not frame_library.add_cell(id,atlas.texture,alpha,atlas.regions[key],-atlas.bounds(part).position*atlas.BAKE_SCALE,atlas.BAKE_SCALE,{}):return
				kitchen_cells[key] = frame_library.cells[id]
	kitchen_ready = true

func _kitchen_sprite(slot:String, name:String, local := Transform2D.IDENTITY, tint := Color.WHITE) -> Sprite2D:
	var key := ["station",kitchen_id,slot]
	_present_layer(key,kitchen_cells[name],_art_transform*local)
	var sprite: Sprite2D = residents[key].appearance[2]
	if sprite.self_modulate != tint:sprite.self_modulate = tint
	return sprite

func _next_effect(name:String, local:Transform2D, tint := Color.WHITE) -> Sprite2D:
	kitchen_slot += 1
	return _kitchen_sprite(name+str(kitchen_slot),name,local,tint)

func _present_station(entry:Dictionary, pass_name:String):
	kitchen_id = entry.id
	kitchen_turn = posmod(entry.rot,4)
	kitchen_slot = 0
	var front := pass_name == "beverage_foreground"
	var kind: String = entry.kind
	kitchen_passes[kind] = int(kitchen_passes.get(kind,0))+1
	var effects=station_effects.get(kitchen_id) if not front else null
	for part in (effects if effects!=null else kitchen_order[kind][kitchen_turn]):
		if effects!=null:canvas_stream.cursor=effects[part]
		if front and part not in ["beverage_machine","beverage_accessories"]:continue
		match part:
			"heat":
				var heat := _stove_heat_state(kitchen_id)
				if not heat.is_empty():
					var age := 0.0 if _cooking_reduced_motion() else float(heat.elapsed)
					var phase := posmod(roundi(age*8.5*24.0/TAU),24)
					_kitchen_sprite("heat","jet"+str(phase))
			"payload":
				if not game.editing:_kitchen_payload(kind)
			"stove_pan":_kitchen_vessel()
			_:
				var key: String = furniture_art.static_atlas.key(part,kitchen_turn)
				_kitchen_sprite(("front/" if front else "base/")+part,key)
	if kind == "sink" and not game.editing:
		if effects!=null:canvas_stream.cursor=furniture_rows[kitchen_id][0].order+3072
		kitchen_sink = true
		_sink_dishes(kitchen_id)
		kitchen_sink = false
	kitchen_id = -1

func _kitchen_payload(kind:String):
	if kind == "stove":
		if _has_stove_output(kitchen_id):
			_kitchen_sprite("output","output",Transform2D(0,_stove_plate_point(kitchen_turn)))
		return
	var index := 0
	for fill in _drinks_for(kitchen_id):
		var bottom := _drink_surface_point(kitchen_turn)
		_kitchen_sprite("cup/"+str(index),"cup"+str(clampi(roundi(fill*32),0,32)),Transform2D(0,bottom))
		if fill>0 and fill<1 and kitchen_turn in [0,3]:
			_kitchen_sprite("pour/"+str(index),"pour",Transform2D(0,bottom-Vector2(0,CUP_RIM_HEIGHT)))
		index += 1

func _kitchen_vessel():
	var state := _stove_vessel_motion(kitchen_id)
	if not state.get("visible",true):return
	var center := Worktop.surface(Vector2.ZERO,34)
	var age := float(state.get("steam_age",-1))
	if age >= 0:
		kitchen_steam = true
		furniture_art.a = self
		furniture_art._draw_stove_steam(center+state.pot+Vector2(0,-7),age,state.get("steam",0),state.get("steam_burst",0),state.get("steam_release_age",-1))
		kitchen_steam = false
	_kitchen_sprite("pot",furniture_art.static_atlas.key("stove_pan",kitchen_turn),Transform2D(0,state.pot))
	_kitchen_sprite("lid","lid",Transform2D(state.get("lid_tilt",0),center+Vector2(0,-7.6)+state.lid))

func art_draw_mesh(mesh:Mesh,texture:Texture2D=null,xf:Transform2D=Transform2D.IDENTITY,tint:Color=Color.WHITE):
	if kitchen_steam:
		var index: int = furniture_art._stove_steam_meshes.find(mesh)
		if index >= 0:
			_next_effect("vapor"+str(index),xf,tint)
			return
		_fallback_frame("stove/unknown-steam")
		_count_legacy("stove/unknown-steam")
	super.art_draw_mesh(mesh,texture,xf,tint)

func _sink_front_tap(rotation:int):
	if not kitchen_sink:return super._sink_front_tap(rotation)
	if Worktop.sink_tap_in_front(rotation):_kitchen_sprite("tap","tap"+str(rotation))

# A repeated palm uses the same local fill and AA triangles. Compare the
# actual five control points, never a rounded animation time. The outline
# at close zoom has a different raster basis and stays on the native path.
var _work_palms := {}

func _submit_work_palm(points:Array,r:float,tint:Color)->bool:
	if (_stroke_raster_scale>1.0 or native_draw_target.uses_scalable_body()
			or litter_packet!=null or not use_native_object_nodes):return false
	var key := [PackedVector2Array(points),r,tint]
	if not _work_palms.has(key):
		if _work_palms.size()>=512:_work_palms.clear()
		_work_palms[key]=null
		return false
	var args = _work_palms[key]
	if args==null:
		var vertices := PackedVector2Array(_work_contour(points,r))
		var packet := TrianglePacket.new()
		if not packet.append_contour(vertices,Color.WHITE,.7):return false
		var outline := vertices.duplicate()
		outline.append(vertices[0])
		# Keep the AA mask binary and pass the original float tint separately.
		# A new painter slot can reuse the GPU allocation, not just its points.
		var data:=[]
		data.resize(Mesh.ARRAY_MAX)
		data[Mesh.ARRAY_VERTEX]=packet.vertices
		data[Mesh.ARRAY_COLOR]=packet.colors
		data[Mesh.ARRAY_INDEX]=packet.indices
		var mesh:=ArrayMesh.new()
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,data,[],{},Mesh.ARRAY_FLAG_USE_2D_VERTICES)
		mesh.set_meta(&"work_palm",[vertices,outline])
		args=[mesh,null,Transform2D.IDENTITY,tint]
		_work_palms[key]=args
	native_draw_target.submit_shape(&"draw_mesh",args,native_command_transform)
	return true

# Work grips and half-arms use the same local straight stroke and two
# round caps. Place the stroke without resetting the whole artist twice.
func _round_limb_legacy(start:Vector2,finish:Vector2,color,width:float):
	if (_atlas_owner==null or start==finish or kitchen_sink or litter_packet!=null
			or native_draw_target!=_atlas_owner or native_draw_target.uses_scalable_body()):
		super._round_limb_legacy(start,finish,color,width)
		return
	var original_width := width
	var delta := finish-start
	var placement := _art_transform*Transform2D(delta.angle(),start)
	var outer := _atlas_owner.get_global_transform_with_canvas()
	var scale_factor := art_stroke_scale(outer*placement) if not is_zero_approx(outer.determinant()) else 0.0
	var tip := Vector2(delta.length(),0)
	if scale_factor>1.0:
		placement=placement.scaled_local(Vector2.ONE/scale_factor)
		tip*=scale_factor
		width*=scale_factor
	native_draw_target.submit_shape(&"draw_line",[Vector2.ZERO,tip,col(color),width,true],placement)
	var radius := Vector2.ONE*original_width*.5
	ellipse(start,radius,color)
	ellipse(finish,radius,color)

# Six quadratic samples match the procedural path. Only control points
# move with the palm. Do not populate the scene contour cache with them.
func _work_contour(points:Array,r:float)->Array:
	var smooth := []
	smooth.resize(points.size()*6)
	for i in points.size():
		var vertex:Vector2=points[i]
		var prev:Vector2=points[i-1]
		var next:Vector2=points[(i+1)%points.size()]
		var left := vertex+(prev-vertex).normalized()*minf(r,vertex.distance_to(prev)*.3)
		var right := vertex+(next-vertex).normalized()*minf(r,vertex.distance_to(next)*.3)
		var slot := i*6
		smooth[slot]=left
		smooth[slot+1]=.64*left+.32*vertex+.04*right
		smooth[slot+2]=.36*left+.48*vertex+.16*right
		smooth[slot+3]=.16*left+.48*vertex+.36*right
		smooth[slot+4]=.04*left+.32*vertex+.64*right
		smooth[slot+5]=right
	return smooth

func rounded_poly(points:Array,r:float,c):
	if kitchen_sink:
		var face := signf(points[1].x-points[0].x)
		_next_effect("hand",Transform2D(0,Vector2(face,1),0,points[0]+Vector2(0,7)))
		return
	if _atlas_owner!=null and native_draw_target==_atlas_owner and points.size() in [4,5]:
		if points.size()==5 and _submit_work_palm(points,r,col(c)):return
		poly(_work_contour(points,r),c)
		return
	super.rounded_poly(points,r,c)

func _plate(at:Vector2,remaining=1.0,dirty=false):
	if not kitchen_sink:return super._plate(at,remaining,dirty)
	var local: Transform2D = _plate_transform.translated_local(at)
	var sprite := _next_effect("dirty" if dirty else "plate",local)
	_clip_dish(sprite,local)

func _clip_dish(sprite:Sprite2D,local:Transform2D):
	if _plate_clip.is_empty():
		if sprite.material != null:sprite.material = null
		if sprite.has_meta(&"opening"):sprite.remove_meta(&"opening")
		return
	# Map through the two projected basin radii. The moving plate retains
	# its authored local tilt and clip even as the camera moves or scales.
	if basin_shader == null:
		basin_shader = Shader.new()
		basin_shader.code = """
shader_type canvas_item;
uniform mat3 basin;
varying vec2 p;
void vertex(){p=(basin*vec3(VERTEX,1.0)).xy;}
void fragment(){
	float r=length(p);
	float width=max(fwidth(r),0.00001);
	COLOR.a*=1.0-smoothstep(1.0-width*0.5,1.0+width*0.5,r);
}
"""
	if sprite.material == null:
		sprite.material = ShaderMaterial.new()
		sprite.material.shader = basin_shader
	var center: Vector2 = (_plate_clip[0]+_plate_clip[32])*.5
	var basis := Transform2D(_plate_clip[0]-center,_plate_clip[16]-center,center)
	var opening := basis.affine_inverse()*local
	if not sprite.has_meta(&"opening") or sprite.get_meta(&"opening") != opening:
		sprite.set_meta(&"opening",opening)
		sprite.material.set_shader_parameter("basin",opening*sprite.transform)

# Each installed layer owns a permanent painter position. The open interval
# following it belongs to live actors, their reach passes and payloads.
const WORLD_BASE := 1048576
const BAND := 1048576
var live_world := false
var layout_model
var layout_revision := -1
var fixed_nodes := {}
var fixed_camera := Transform2D.IDENTITY
var world_rows := []
var furniture_rows := {}
var station_rows := []
var station_effects := {}
var layout_items := {}
var layout_shell := []
var changed_items := {}
var static_owners := {}
var street_rows := []
var bus_orders := []
var live_rows_buffer := []
var actor_rows := {}
var live_ticks := 0
var layout_builds := 0
var dirty_updates := 0
var fixed_binds := 0
var world_queries
var guest_dining := {}
var dirty_items := {}
var active_chairs := {}
var world_materials := []

func _live_supported()->bool:
	return frame_library != null and persistent and is_instance_valid(game) and icon_kind=="" and use_command_retention and use_retained_geometry and use_native_object_nodes and use_retained_presentation and use_batched_ground and use_background_cache and not game.editing and not game.wall_detail and not objects_hidden() and (game.cafe_intro==null or not game.cafe_intro.active) and (game.interaction==null or not game.interaction.preview_active) and material==null and not use_parent_material and clip_children==CanvasItem.CLIP_CHILDREN_DISABLED and get_global_transform_with_canvas()==Transform2D.IDENTITY and self_modulate==Color.WHITE and modulate==Color.WHITE

func _drop_world():
	if not live_world:return
	for node in fixed_nodes:node.hide()
	fixed_nodes.clear()
	actor_rows.clear()
	live_rows_buffer.clear()
	_order_changed=true
	world_rows.clear()
	station_rows.clear()
	_table_commands.clear()
	station_effects.clear()
	layout_items.clear()
	layout_shell.clear()
	changed_items.clear()
	static_owners.clear()
	furniture_rows.clear()
	street_rows.clear()
	bus_orders.clear()
	guest_dining.clear()
	active_chairs.clear()
	dirty_items.clear()
	layout_revision = -1
	layout_model = null
	world_queries = null
	live_world = false

func _install_station(row:Dictionary):
	var entry:Dictionary=row.entry
	station_rows.append(row)
	if _owns_signed_station(entry):return
	if _authored_stove(entry):return
	if not kitchen_ready or entry.kind not in kitchen_order or frame_inventory.has(entry.id):return
	kitchen_id=entry.id
	kitchen_turn=posmod(entry.rot,4)
	var effects={}
	station_effects[entry.id]=effects
	art_transform(iso(entry.x+.5,entry.z+.5),0,Vector2.ONE*ui_scale*zoom)
	var order:int=row.order
	for part in kitchen_order[entry.kind][kitchen_turn]:
		if part in ["heat","payload","stove_pan"]:
			effects[part]=order
		else:
			canvas_stream.cursor=order
			_kitchen_sprite("base/"+part,furniture_art.static_atlas.key(part,kitchen_turn))
		order+=128
	kitchen_id=-1
	art_transform(Vector2.ZERO)

func _world_camera()->Transform2D:
	return Transform2D(0,Vector2.ONE*ui_scale*zoom,0,origin+_presentation_offset)

func _pin_nodes(start:int, shapes:int, owners:Array):
	# Detach from the one-frame visibility sweep. Keep the very same nodes
	# and world transforms in the hit-test maps and scene-tree draw order.
	var inverse := _world_camera().affine_inverse()
	for pair in [[_next_objects,start],[_next_shapes,shapes]]:
		var pending:Array=pair[0]
		for n in range(pair[1],pending.size()):
			var node=pending[n]
			fixed_nodes[node]=inverse*node.transform
			if node not in owners:owners.append(node)
		pending.resize(pair[1])

func _bus_gap():
	bus_orders.append(canvas_stream.cursor)
	canvas_stream.cursor+=4096

func _before_world(a:Dictionary,b:Dictionary)->bool:
	return a.depth<b.depth if not is_equal_approx(a.depth,b.depth) else a.sort_key<b.sort_key

func _install_world():
	layout_builds+=1
	layout_model=game.model
	layout_revision=game.model.revision
	_select_layout()
	render_wall_attachments=game.model.wall_attachments
	_refresh_installed_wall_manifest(game.model.built_walls,render_wall_attachments)
	world_queries=_wall_manifest_queries
	ground_art.prepare(game.model)
	var view=_warmup_view
	# The scene tree will cull installed nodes after pan and zoom.
	_warmup_view=Rect2(-100000,-100000,200000,200000)
	Neighborhood.draw_props(self,_bus_gap,_bus_gap)
	canvas_stream.cursor=20000
	ground_art.draw_floor(self)
	for opening in world_queries.apertures:OpeningArt.entrance_mat(self,opening)
	_draw_ground_rugs(game.model.items)
	canvas_stream.cursor=60000
	for opening in world_queries.apertures:OpeningArt.threshold(self,opening)
	_scenery_tree(Vector2(13.5,-.5),1.10)
	_pin_nodes(0,0,[])
	for tree in Neighborhood.TREES:
		var ground:Vector2=tree.ground
		if not _scenery_tree_visible_at(ground):continue
		var row={"depth":ground.x+ground.y,"type":"scenery_tree","entry":{"id":str(ground)},"tree_id":tree.id,"position":ground,"scale":tree.scale,"variant":tree.variant}
		if tree.occlusion=="street":street_rows.append(row)
		else:world_rows.append(row)
	world_rows.append({"depth":26.90,"type":"scenery_tree","entry":{"id":-1},"position":Vector2(14.95,11.95),"scale":.78,"variant":"oak"})
	world_rows.append_array(_wall_manifest_entries)
	for entry in game.model.items:
		if entry.kind=="rug":continue
		var parts=[]
		append_furniture_layers(parts,entry,_meal_chair_offset(entry))
		furniture_rows[entry.id]=parts
		world_rows.append_array(parts)
	for row in world_rows:row.sort_key=str(row.type)+str(row.entry.get("id",0))
	world_rows.sort_custom(_before_world)
	for n in world_rows.size():
		var row:Dictionary=world_rows[n]
		row.order=WORLD_BASE+(n+1)*BAND
		_install_row(row)
	layout_shell=_shell_state().duplicate(true)
	for entry in game.model.items:layout_items[entry.id]=entry.duplicate(true)
	_warmup_view=view
	fixed_camera=_world_camera()

func _install_row(row:Dictionary):
	var owners=[]
	if row.type in ["item","chair_back"]:
		if not static_owners.has(row.entry.id):static_owners[row.entry.id]=[]
		owners=static_owners[row.entry.id]
	var binds=frame_binds
	if row.type=="item" and row.entry.kind in ["register","sink","stove","beverage","counter"]:
		_install_station(row)
	else:_paint_rows([row],true,world_queries,[0])
	fixed_binds+=frame_binds-binds
	_pin_nodes(0,0,owners)

func _shell_state()->Array:
	var m=game.model
	return [m.built_walls,m.wall_attachments,m.floor_finishes,m.owned_parcels,m.width,m.depth,m.dining_sets,m.parking_owned]

func _find_changes():
	# A model revision may only be a payroll or service notification.
	# Diff the placement snapshot once on notification, never on movement.
	if layout_shell!=_shell_state():
		_drop_world()
		return
	var remaining=layout_items.duplicate()
	for entry in game.model.items:
		var id=entry.id
		remaining.erase(id)
		if layout_items.get(id)==entry and is_same(item_index.get(id),entry):continue
		if entry.kind=="rug" or layout_items.get(id,{}).get("kind")=="rug":
			_drop_world()
			return
		changed_items[id]=entry
	for id in remaining:
		if remaining[id].kind=="rug":
			_drop_world()
			return
		changed_items[id]=null

func _insert_row(row:Dictionary, prior_order:int=-1)->bool:
	row.sort_key=str(row.type)+str(row.entry.get("id",0))
	var pos=world_rows.bsearch_custom(row,_before_world)
	var lower:int=world_rows[pos-1].order if pos else WORLD_BASE
	var upper:int=world_rows[pos].order if pos<world_rows.size() else lower+BAND*2
	row.order=prior_order if prior_order>lower and prior_order<upper else (lower+upper)>>1
	if mini(row.order-lower,upper-row.order)<131072:return false
	world_rows.insert(pos,row)
	_install_row(row)
	dirty_updates+=1
	return true

func _apply_changes():
	layout_revision=game.model.revision
	for id in changed_items:
		for node in static_owners.get(id,[]):
			node.hide()
			fixed_nodes.erase(node)
		static_owners.erase(id)
		station_effects.erase(id)
		for row in furniture_rows.get(id,[]):
			world_rows.erase(row)
			station_rows.erase(row)
		furniture_rows.erase(id)
		layout_items.erase(id)
		dirty_updates+=1
	for id in changed_items:
		var entry=changed_items[id]
		if entry==null:continue
		layout_items[id]=entry.duplicate(true)
		var parts=[]
		append_furniture_layers(parts,entry,_meal_chair_offset(entry))
		furniture_rows[id]=parts
		for row in parts:
			if not _insert_row(row):
				_drop_world()
				return
	changed_items.clear()

func _move_world():
	var camera:=_world_camera()
	var changed:=fixed_camera!=camera
	var picking:bool=character_pick_geometry.query_active()
	if changed or picking:
		for node in fixed_nodes:
			if changed:node.transform=camera*fixed_nodes[node]
			if picking:node.generation=canvas_stream.frame_id
		fixed_camera=camera

# Only consecutive submissions can keep their painter slots. A different
# bite, drink, table placement or raster basis goes through the full painter.
# Keep plate and glass separate, including when a seat is cleared mid-meal.
class TableCommands:
	var frame:int
	var inputs:Array
	var shapes:Array

var _table_commands:Dictionary = {}

func _table_item(table_id:int,at:Vector2,kind:StringName,remaining:float,dirty:bool):
	if not live_world or frame_library==null or not canvas_stream.active or not use_native_object_nodes or native_draw_target!=null or kitchen_sink or _plate_transform!=Transform2D.IDENTITY or not _plate_clip.is_empty():
		super._table_item(table_id,at,kind,remaining,dirty)
		return
	var key:=Vector2i(table_id,int(kind!=&"plate"))
	var first:int=canvas_stream.cursor
	var frame:int=canvas_stream.frame_id
	var inputs:=[first,kind,at,remaining,dirty,_art_transform,_stroke_to_raster,
		opacity,self_modulate,frame_library,plain_water,use_retained_ellipse_geometry,
		retain_fills,retain_outlines,native_edges]
	var saved:TableCommands=_table_commands.get(key)
	if saved!=null and saved.frame==frame-1 and saved.inputs==inputs:
		for shape in saved.shapes:
			shape.generation=frame
			_next_shapes.append(shape)
		canvas_stream.cursor+=saved.shapes.size()
		saved.frame=frame
		return
	var start:int=_next_shapes.size()
	super._table_item(table_id,at,kind,remaining,dirty)
	var count:int=canvas_stream.cursor-first
	if count==0 or count!=_next_shapes.size()-start:
		_table_commands.erase(key)
		return
	if saved==null:
		saved=TableCommands.new()
		_table_commands[key]=saved
	saved.frame=frame
	saved.inputs=inputs
	saved.shapes=_next_shapes.slice(start)

var _visible_meals={}

func _refresh_dining():
	# Observe occupants, never scan empty seats. A changing docking offset
	# dirties only the seat. A changed table pairing can also move the vase.
	var meal_tables={}
	for guest in game.model.customers:
		# Validated JSON identities decode as floats. Retained lookup keys are integers.
		var guest_id := int(guest.id)
		var seated:bool=guest.get("seated",false) or seat_blends.get(guest_id,0.0)>.01
		var old=guest_dining.get(guest_id)
		if old==null or old[0]!=guest.chair_id or old[1]!=guest.table_id or old[2]!=seated or old[3]!=(guest.phase=="eating"):
			var state=[int(guest.chair_id),int(guest.table_id),seated,guest.phase=="eating"]
			if old!=null:
				dirty_items[old[0]]=true
				dirty_items[old[1]]=true
			dirty_items[state[0]]=true
			dirty_items[state[1]]=true
			guest_dining[guest_id]=state
		var record:Dictionary=game.service_guests.get(guest_id,{})
		if not record.has("plate_owner") or record.plate_owner=="table" or record.get("drink_owner")=="table":
			meal_tables[int(guest.table_id)]=true
	if guest_dining.size()!=game.model.customers.size():
		var remaining={}
		for guest in game.model.customers:remaining[int(guest.id)]=true
		for id in guest_dining.keys():
			if remaining.has(id):continue
			dirty_items[guest_dining[id][0]]=true
			dirty_items[guest_dining[id][1]]=true
			guest_dining.erase(id)
	_visible_meals=meal_tables
	for id in meal_chair_offsets:
		if active_chairs.get(id)!=meal_chair_offsets[id]:dirty_items[id]=true
	for id in active_chairs:
		if not meal_chair_offsets.has(id):dirty_items[id]=true
	active_chairs=meal_chair_offsets.duplicate()
	for id in dirty_items:
		if not furniture_rows.has(id):continue
		var entry:Dictionary=furniture_rows[id][0].entry
		if entry.kind not in ["table","chair"]:continue
		var parts=[]
		append_furniture_layers(parts,entry,_meal_chair_offset(entry))
		var old:Array=furniture_rows[id]
		for n in parts.size():
			var row:Dictionary=parts[n]
			if is_same(row,old[n]) and (entry.kind!="table" or row.get("direction")==_table_guest_direction(id)):continue
			var prior:Dictionary=old[n]
			world_rows.erase(prior)
			if not _insert_row(row,prior.order):
				_drop_world()
				_install_world()
				return
		furniture_rows[id]=parts
	dirty_items.clear()

func _present_people():
	var people=live_rows_buffer
	_people_count=0
	_moved_slots.clear()
	_people_pool=actor_rows
	_append_people(people,true)
	_people_pool=null
	if live_ticks%60==0:
		for key in actor_rows.keys():
			if actor_rows[key].seen<canvas_stream.frame_id-60:actor_rows.erase(key)
	if _people_count!=people.size():
		people.resize(_people_count)
		_order_changed=true
	if _order_changed or _people_revision!=dirty_updates:
		_update_people_order(people)
	elif not _moved_slots.is_empty():
		_move_people(people)
	_paint_rows(people,true,world_queries,_last_order)

var _people_revision:=-1

# With identical membership, only changed depths can cross another
# resident or the static world. Reuse the same tie and ambiguity rules.
func _move_people(people:Array):
	_depth_changed.fill(0)
	var reband:=false
	for slot in _moved_slots:
		var row:Dictionary=people[slot]
		_depth_changed[slot]=1
		_last_depths[slot]=row.depth
		var at:int=row.position
		row.position=world_rows.bsearch_custom(row,_before_world)
		if at!=row.position:reband=true
		row.sorted_depth=row.depth
	_repair_order(people.size(),true,false)
	if reband or _slots_reordered:_assign_people_orders(people)

func _update_people_order(people:Array):
	painter_order(people)
	_people_revision=dirty_updates
	_order_changed=false
	for index in _last_order:
		var row:Dictionary=people[index]
		row.sort_key=_last_keys[index]
		if row.get("sorted_depth")!=row.depth or row.get("sorted_revision")!=dirty_updates or row.get("sorted_key")!=row.sort_key:
			row.position=world_rows.bsearch_custom(row,_before_world)
			row.sorted_depth=row.depth
			row.sorted_revision=dirty_updates
			row.sorted_key=row.sort_key
	_assign_people_orders(people)

func _assign_people_orders(people:Array):
	var band=-1
	var order=0
	for index in _last_order:
		var row:Dictionary=people[index]
		var position:int=row.position
		if position!=band:
			band=position
			order=(world_rows[position-1].order if position else WORLD_BASE)+4096
		row.order=order
		order+=256

# The HUD can settle after resize. Sample its actual geometry rather than
# assuming that viewport size alone determines a camera change. Explicit
# camera operations still go through update_projection immediately.
var _live_projection:Array=[]

func _sync_live_projection():
	var layout:=[get_viewport_rect().size,camera_play_rect(),camera_insets(),
			camera_safe_rect(),camera_safe_rect(false),camera_world_bounds(),
			game.model.visible_land_width(),game.model.visible_land_depth(),
			game.wall_detail,game.editing,portrait_focus]
	var state:=[layout,zoom,pan_offset,tile,ui_scale,origin]
	if state==_live_projection:return
	update_projection()
	_live_projection=[layout,zoom,pan_offset,tile,ui_scale,origin]

func _present_live()->void:
	if not is_inside_tree() or not is_visible_in_tree():return
	if not _live_supported():
		_drop_world()
		queue_redraw()
		return
	var began=Time.get_ticks_usec()
	var materials=[furniture_art.static_atlas.texture,head_atlas.texture,moving_atlas.texture,visibility_layer,light_mask]
	if layout_model!=game.model or materials!=world_materials:
		_drop_world()
		world_materials=materials
	elif layout_revision!=game.model.revision:_find_changes()
	_sync_live_projection()
	var size=get_viewport_rect().size
	_warmup_view=Rect2(Vector2(0,-size.y*1.35)-pan_offset,Vector2(size.x,size.y*2.35))
	origin-=pan_offset
	_presentation_offset=pan_offset
	canvas_stream.begin(self,true)
	retained_geometry.begin_frame()
	rounded_seen_previous=rounded_seen_current
	rounded_seen_current={}
	render_contacts.clear()
	traffic_cursor=0
	art_transform(Vector2.ZERO)
	if not background_cache.update(self,origin,_presentation_offset):
		origin+=pan_offset
		_presentation_offset=Vector2.ZERO
		canvas_stream.finish()
		_drop_world()
		queue_redraw()
		return
	_sync_frame_inventory(live_world)
	_begin_drawing_lookups()
	if live_world and layout_revision!=game.model.revision:_apply_changes()
	if not live_world:
		live_world=true
		_install_world()
	else:_move_world()
	_refresh_dining()
	canvas_stream.cursor=bus_orders[0]
	_draw_bus_stop_people(true)
	canvas_stream.cursor=bus_orders[1]
	_draw_bus_stop_people(false)
	canvas_stream.cursor=10000
	road_traffic.draw(self)
	canvas_stream.cursor=30000
	_draw_staff_ground_rings(true)
	for record in game.service_guests.values():_draw_floor_mess(record)
	for record in game.floor_tasks.messes.values():_draw_floor_mess(record)
	if game.interaction!=null and game.interaction.get("manual_cleanup")!=null:game.interaction.manual_cleanup.draw(self)
	ground_occlusion_start=60000
	canvas_stream.cursor=70000
	_draw_street_people(true,street_rows)
	if plain_water!=null:plain_water.begin_frame(self)
	_present_people()
	_paint_rows(station_rows,true,world_queries,range(station_rows.size()))
	for id in _visible_meals:
		if not furniture_rows.has(id):continue
		var row=furniture_rows[id][0]
		canvas_stream.cursor=row.order+1
		art_transform(iso(row.entry.x+.5,row.entry.z+.5),0,Vector2.ONE*ui_scale*zoom)
		_meal(id)
	ground_occlusion_end=WORLD_BASE+(world_rows.size()+2)*BAND
	origin+=pan_offset
	_warmup_view.position+=pan_offset
	_presentation_offset=Vector2.ZERO
	art_transform(Vector2.ZERO)
	_finish_native_objects()
	canvas_stream.finish()
	character_pick_geometry.drawing(self)
	_finish_drawing_lookups()
	live_ticks+=1
	if live_ticks%60==0:_release_absent()
	playtest_draw_ms=(Time.get_ticks_usec()-began)/1000.0
