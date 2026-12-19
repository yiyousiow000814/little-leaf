extends Node2D

var _native_guest_progress_key: bool = not OS.has_feature("web")
var _native_indoor_guest_call: bool = false
var _native_indoor_sweep_call: bool = false
var use_retained_register=true
var use_retained_head_nodes=true
var use_retained_ellipse_geometry=true
var ellipse_geometry=preload("res://scripts/rendering/cafe_ellipse_geometry.gd").new()
var use_retained_car_geometry=true
var car_geometry=preload("res://scripts/rendering/cafe_car_geometry.gd").new()
const RenderVisibility=preload("res://scripts/rendering/cafe_render_visibility.gd")
# Comparison switch; normal gameplay always culls conservatively.
var use_screen_culling=true
var use_idle_retention=true
var use_retained_geometry=true
var use_command_retention=true
var use_native_object_nodes=true
var native_draw_target:Node2D
var native_command_transform=Transform2D.IDENTITY
var native_object_nodes={}
var native_world_shapes={}
# Half-open painter span above floor litter, excluding ground and editor UI.
# Queries read these existing commands only while a cleanup release is pending.
var ground_occlusion_start = -1
var ground_occlusion_end = -1
const WorldShape=preload("res://scripts/rendering/cafe_shape_2d.gd")
const NativeDrawNode=preload("res://scripts/rendering/cafe_native_draw_node.gd")
# Native painter orders are sparse dictionary keys. Leave room for transient
# floor art and guest symbols without allocating placeholders. Overflow keeps
# every command and shifts later orders, just as in the dense renderer.
const WORLD_FIRST_ORDER := 2048
const GUEST_SYMBOL_ORDERS := 16
var _visible_shapes: Array[WorldShape] = []
var _visible_objects: Array[NativeDrawNode] = []
var _next_shapes: Array[WorldShape] = []
var _next_objects: Array[NativeDrawNode] = []
var use_local_character_geometry=true
var rounded_contours={}
var rounded_seen_current={}
var rounded_seen_previous={}
var canvas_stream=preload("res://scripts/rendering/retained_canvas_stream.gd").new()
var retain_fills=true
var retain_outlines=true
var use_local_outline_geometry=true
var use_retained_presentation=true
var _presentation_offset=Vector2.ZERO
var _warmup_view=Rect2()
var retained_geometry=preload("res://scripts/rendering/retained_canvas_geometry.gd").new()
var use_background_cache=true
var shell_draw_cache=preload("res://scripts/rendering/cafe_shell_draw_cache.gd").new()
var background_cache=preload("res://scripts/rendering/cafe_background_cache.gd").new()
var render_idle=preload("res://scripts/rendering/cafe_render_idle.gd").new()
var character_pick_geometry=preload("res://scripts/rendering/cafe_character_pick_geometry.gd").new()

const CheckoutArt=preload("res://scripts/rendering/cafe_checkout_art.gd")
const SinkWashArt=preload("res://scripts/rendering/cafe_sink_wash_art.gd")
const FloorCleaningApproach=preload("res://scripts/gameplay/floor_cleaning_approach.gd")
const FloorMessArt=preload("res://scripts/rendering/floor_mess_art.gd")
const StaffGroundRing=preload("res://scripts/rendering/staff_ground_ring.gd")
# Comparison fixture switch; normal gameplay enables the separate ground layer.
var use_staff_ground_rings=true
# Original procedural illustrated assets. Every item is independently drawn from
# its live model identity/position; this is not a baked scene or imported sprite.
const MovingAtlas=preload("res://scripts/rendering/moving_art_atlas.gd")
static var moving_atlas=MovingAtlas.new()
var use_cached_moving_art=true
const ExteriorGrassArt=preload("res://scripts/rendering/exterior_grass_art.gd")
const PolygonTriangulation=preload("res://scripts/rendering/cafe_polygon_triangulation.gd")
const ExteriorTreeArt=preload("res://scripts/rendering/exterior_tree_art.gd")
static var exterior_tree_art=ExteriorTreeArt.new()
static var overview_oak_triangles:Array=[]
const MotionArt=preload("res://scripts/rendering/illustrated_motion.gd")
var motion=MotionArt.new()
var seat_blends={}
var stance_offsets={}
var floor_approach_cache={}
var shared_stance_cache={} # Bounded to current shared contacts; no history.
var shared_stance_stats:Dictionary={}
var shared_stance_constraints=[]
const SharedWorkStance=preload("res://scripts/rendering/shared_work_stance.gd")
var carry_hand_offsets={}
var guest_motion_cleanup_elapsed := 0.0
const HeadAtlas=preload("res://scripts/rendering/character_head_atlas.gd")
static var head_atlas=HeadAtlas.new()
var use_cached_heads=true
var render_contacts=[]
# Full ordered contact traces are opt-in; picking still checks each native owner's contacts.
var capture_render_contacts:=false:
	set(enabled):
		if capture_render_contacts == enabled:
			return
		capture_render_contacts = enabled
		if enabled:
			queue_redraw()
		else:
			render_contacts.clear()
const DiningPlacement=preload("res://scripts/gameplay/dining_placement.gd")
var meal_chair_offsets={}
var table_dining_directions={}
const DirectionalCharacter=preload("res://scripts/rendering/directional_character_art.gd")
var directional_character=DirectionalCharacter.new()
var character_appearance=DirectionalCharacter.Appearance.new()
var character_facings={}
const CameraBounds=preload("res://scripts/rendering/cafe_camera_bounds.gd")
var pan_offset=Vector2.ZERO
var _camera_view_size=Vector2.ZERO
var _camera_inspection_rect=Rect2()
var _camera_max_zoom=0.0
var _camera_safe_rect=Rect2()
var _camera_fit_zoom=0.0
const FurnitureArt=preload("res://scripts/rendering/illustrated_furniture.gd")
const LampArt=preload("res://scripts/rendering/lamp_art.gd")
const DiningStyles=preload("res://scripts/gameplay/cafe_dining_sets.gd")
const DiningArt=preload("res://scripts/rendering/dining_style_art.gd")
var dining_art=DiningArt.new()
const OpeningArt=preload("res://scripts/rendering/illustrated_openings.gd")
const WallQueries=preload("res://scripts/rendering/illustrated_wall_queries.gd")
var _use_desktop_wall_manifest: bool = not OS.has_feature("web")
var _wall_manifest_walls: Array = []
var _wall_manifest_attachments: Array = []
var _wall_manifest_queries: WallQueries
var _wall_manifest_entries: Array = []
const OpeningGeometry=preload("res://scripts/gameplay/cafe_wall_openings.gd")
var render_wall_attachments:Array=[]
const WallArt=preload("res://scripts/rendering/illustrated_walls.gd")
const WallGeometry=preload("res://scripts/gameplay/cafe_walls.gd")
const CameraLandmarks=preload("res://scripts/rendering/cafe_camera_landmarks.gd")
const ExteriorExtent=preload("res://scripts/world/exterior_world_extent.gd")
const StreetPedestrians=preload("res://scripts/world/street_pedestrians.gd")
var street_pedestrians=StreetPedestrians.new()
const Neighborhood=preload("res://scripts/world/exterior_environment.gd")
const RoadTraffic=preload("res://scripts/world/ambient_road_traffic.gd")
var road_traffic=RoadTraffic.new()
const BusStopPedestrians=preload("res://scripts/world/bus_stop_pedestrians.gd")
var bus_stop_pedestrians=BusStopPedestrians.new()
const GroundArt=preload("res://scripts/rendering/illustrated_ground.gd")
var ground_art=GroundArt.new()
# Test-only comparison switch; normal rendering always uses cached ground.
var use_batched_ground=true
var furniture_art=FurnitureArt.new()
const BasicSink=preload("res://scripts/rendering/basic_sink.gd")
var basic_sink
var plain_water
var blink_service
var icon_rotation=0
var game: Node
var icon_kind = ""
var zoom = 1.0
var portrait_focus=Vector2.INF
var tile = Vector2(39,19.5)
var origin = Vector2(630,260)
var ink = Color("6d7859")
var opacity = 1.0
# Only submerged sink plates set this local-space aperture during their draw.
var _plate_clip = PackedVector2Array()
var _plate_transform=Transform2D.IDENTITY
var _art_transform := Transform2D.IDENTITY
var _stroke_to_raster := Transform2D.IDENTITY
var _stroke_from_raster := Transform2D.IDENTITY
var _stroke_raster_scale := 1.0
var _cached_outer := Transform2D.IDENTITY
var _cached_outer_inverse := Transform2D.IDENTITY
var _cached_outer_valid := true
var _cached_stroke_x := Vector2.INF
var _cached_stroke_y := Vector2.INF
var _cached_stroke_scale := 1.0
var ui_scale = 1.0
const PAVEMENT_EDGE = -3.0
const PAVEMENT_ROW_WIDTH = 1.0
const WALL_HEIGHT = 128.0
const PAVEMENT_INNER = 0.0
# Shared immutable circle samples keep the original 32-sided silhouette, but
# transform vertices in native code instead of allocating 32 scripted trig calls
# for every leaf, plate, face, eye, and furniture detail on every live frame.
static var _unit_circle: PackedVector2Array = _make_unit_circle()
var _grass_left = PackedVector2Array()
var _grass_right = PackedVector2Array()
var use_grass_mesh := true
var grass_mesh: ArrayMesh
var grass_mesh_rebuilds := 0
var _grass_opacity := -1.0


# Explicit GDScript calls below route through retained native command slots.
# The engine never calls these nonvirtual drawing methods on our behalf.
func art_draw_set_transform_matrix(value:Transform2D):
	if native_draw_target!=null:
		native_command_transform=value
		return
	if canvas_stream.active:canvas_stream.transform=value
	else:super.draw_set_transform_matrix(value)
func art_draw_mesh(mesh:Mesh,texture:Texture2D=null,xf:Transform2D=Transform2D.IDENTITY,tint:Color=Color.WHITE):
	if native_draw_target!=null:
		native_draw_target.submit_shape(&"draw_mesh", [mesh, texture, Transform2D.IDENTITY, tint], native_command_transform*xf)
		return
	if canvas_stream.active and use_native_object_nodes:
		_submit_native_world_shape(&"draw_mesh", [mesh, texture, Transform2D.IDENTITY, tint], canvas_stream.transform*xf)
		return
	if not canvas_stream.active:super.draw_mesh(mesh,texture,xf,tint);return
	var aabb: AABB = mesh.custom_aabb if mesh.has_meta("retained_dynamic") else mesh.get_aabb()
	var bounds := xf * Rect2(Vector2(aabb.position.x, aabb.position.y), Vector2(aabb.size.x, aabb.size.y))
	var rid = canvas_stream.command(["mesh", mesh, texture, xf, tint], bounds)
	if rid.is_valid():RenderingServer.canvas_item_add_mesh(rid,mesh.get_rid(),xf,tint,texture.get_rid() if texture else RID())
func art_draw_polygon(points:PackedVector2Array,colors:PackedColorArray,uvs:PackedVector2Array=PackedVector2Array(),texture:Texture2D=null):
	if native_draw_target!=null:
		native_draw_target.submit_shape(&"draw_polygon", [points, colors, uvs, texture], native_command_transform)
		return
	if canvas_stream.active and use_native_object_nodes:
		_submit_native_world_shape(&"draw_polygon", [points, colors, uvs, texture], canvas_stream.transform)
		return
	if tile.x/39.0<.35 and uvs.is_empty() and texture==null:
		var indices=PolygonTriangulation.indices(points)
		if not indices.is_empty():
			var target=get_canvas_item() if not canvas_stream.active else canvas_stream.command(["overview-triangles",indices,points,colors])
			if target.is_valid():RenderingServer.canvas_item_add_triangle_array(target,indices,points,colors)
		return
	if not canvas_stream.active:super.draw_polygon(points,colors,uvs,texture);return
	var rid=canvas_stream.command(["polygon",points,colors,uvs,texture])
	if rid.is_valid():RenderingServer.canvas_item_add_polygon(rid,points,colors,uvs,texture.get_rid() if texture else RID())
func art_draw_colored_polygon(points:PackedVector2Array,tint:Color,uvs:PackedVector2Array=PackedVector2Array(),texture:Texture2D=null):
	if native_draw_target!=null:
		native_draw_target.submit_shape(&"draw_colored_polygon", [points, tint, uvs, texture], native_command_transform)
		return
	if canvas_stream.active and use_native_object_nodes:
		_submit_native_world_shape(&"draw_colored_polygon", [points, tint, uvs, texture], canvas_stream.transform)
		return
	art_draw_polygon(points,PackedColorArray([tint]),uvs,texture)
func art_draw_polyline(points:PackedVector2Array,tint:Color,width:float=-1.0,antialiased:bool=false):
	if native_draw_target!=null:
		native_draw_target.submit_shape(&"draw_polyline", [points, tint, width, antialiased], native_command_transform)
		return
	if canvas_stream.active and use_native_object_nodes:
		_submit_native_world_shape(&"draw_polyline", [points, tint, width, antialiased], canvas_stream.transform)
		return
	if not canvas_stream.active:super.draw_polyline(points,tint,width,antialiased);return
	var rid=canvas_stream.command(["polyline",points,tint,width,antialiased])
	if rid.is_valid():RenderingServer.canvas_item_add_polyline(rid,points,PackedColorArray([tint]),width,antialiased)
func art_draw_multiline(points:PackedVector2Array,tint:Color,width:float=-1.0,antialiased:bool=false):
	if native_draw_target!=null:
		native_draw_target.submit_shape(&"draw_multiline", [points, tint, width, antialiased], native_command_transform)
		return
	if canvas_stream.active and use_native_object_nodes:
		_submit_native_world_shape(&"draw_multiline", [points, tint, width, antialiased], canvas_stream.transform)
		return
	if not canvas_stream.active:super.draw_multiline(points,tint,width,antialiased);return
	var rid=canvas_stream.command(["multiline",points,tint,width,antialiased])
	if rid.is_valid():RenderingServer.canvas_item_add_multiline(rid,points,PackedColorArray([tint]),width,antialiased)
func art_draw_line(start:Vector2,finish:Vector2,tint:Color,width:float=-1.0,antialiased:bool=false):
	if native_draw_target!=null:
		native_draw_target.submit_shape(&"draw_line", [start, finish, tint, width, antialiased], native_command_transform)
		return
	if canvas_stream.active and use_native_object_nodes:
		_submit_native_world_shape(&"draw_line", [start, finish, tint, width, antialiased], canvas_stream.transform)
		return
	if not canvas_stream.active:super.draw_line(start,finish,tint,width,antialiased);return
	var rid=canvas_stream.command(["line",start,finish,tint,width,antialiased])
	if rid.is_valid():RenderingServer.canvas_item_add_line(rid,start,finish,tint,width,antialiased)
func art_draw_rect(rect:Rect2,tint:Color,filled:bool=true,width:float=-1.0,antialiased:bool=false):
	if native_draw_target!=null:
		native_draw_target.submit_shape(&"draw_rect", [rect, tint, filled, width, antialiased], native_command_transform)
		return
	if canvas_stream.active and use_native_object_nodes:
		_submit_native_world_shape(&"draw_rect", [rect, tint, filled, width, antialiased], canvas_stream.transform)
		return
	if not canvas_stream.active:super.draw_rect(rect,tint,filled,width,antialiased);return
	if not filled:
		for pair in [[rect.position,rect.position+Vector2(rect.size.x,0)],[rect.position+Vector2(rect.size.x,0),rect.end],[rect.end,rect.position+Vector2(0,rect.size.y)],[rect.position+Vector2(0,rect.size.y),rect.position]]:art_draw_line(pair[0],pair[1],tint,width,antialiased)
		return
	var rid=canvas_stream.command(["rect",rect,tint,antialiased])
	if rid.is_valid():RenderingServer.canvas_item_add_rect(rid,rect,tint,antialiased)
func art_draw_texture_rect_region(texture:Texture2D,rect:Rect2,source:Rect2,tint:Color=Color.WHITE,transpose:bool=false,clip_uv:bool=true):
	if native_draw_target!=null:
		native_draw_target.submit_shape(&"draw_texture_rect_region", [texture, rect, source, tint, transpose, clip_uv], native_command_transform)
		return
	if canvas_stream.active and use_native_object_nodes:
		_submit_native_world_shape(&"draw_texture_rect_region", [texture, rect, source, tint, transpose, clip_uv], canvas_stream.transform)
		return
	if not canvas_stream.active:super.draw_texture_rect_region(texture,rect,source,tint,transpose,clip_uv);return
	var rid=canvas_stream.command(["texture",texture,rect,source,tint,transpose,clip_uv])
	if rid.is_valid():RenderingServer.canvas_item_add_texture_rect_region(rid,rect,texture.get_rid(),source,tint,transpose,clip_uv)
func art_draw_circle(pos:Vector2,radius:float,tint:Color,filled:bool=true,width:float=-1.0,antialiased:bool=false):
	if native_draw_target!=null:
		native_draw_target.submit_shape(&"draw_circle", [pos, radius, tint, filled, width, antialiased], native_command_transform)
		return
	if canvas_stream.active and use_native_object_nodes:
		_submit_native_world_shape(&"draw_circle", [pos, radius, tint, filled, width, antialiased], canvas_stream.transform)
		return
	if not canvas_stream.active:super.draw_circle(pos,radius,tint,filled,width,antialiased);return
	if not filled:
		var points=PackedVector2Array()
		for i in range(65):points.append(pos+Vector2.from_angle(i*TAU/64)*radius)
		art_draw_polyline(points,tint,width,antialiased);return
	var rid=canvas_stream.command(["circle",pos,radius,tint,antialiased])
	if rid.is_valid():RenderingServer.canvas_item_add_circle(rid,pos,radius,tint,antialiased)
func art_draw_string(font:Font,pos:Vector2,text:String,alignment:HorizontalAlignment=HORIZONTAL_ALIGNMENT_LEFT,width:float=-1,font_size:int=16,tint:Color=Color.WHITE,justification_flags:int=3,direction:TextServer.Direction=TextServer.DIRECTION_AUTO,orientation:TextServer.Orientation=TextServer.ORIENTATION_HORIZONTAL,oversampling:float=0.0):
	if native_draw_target!=null:
		native_draw_target.submit_shape(&"draw_string", [font, pos, text, alignment, width, font_size, tint, justification_flags, direction, orientation, oversampling], native_command_transform)
		return
	if canvas_stream.active and use_native_object_nodes:
		_submit_native_world_shape(&"draw_string", [font, pos, text, alignment, width, font_size, tint, justification_flags, direction, orientation, oversampling], canvas_stream.transform)
		return
	if not canvas_stream.active:super.draw_string(font,pos,text,alignment,width,font_size,tint,justification_flags,direction,orientation,oversampling);return
	var rid=canvas_stream.command(["string",font,pos,text,alignment,width,font_size,tint,justification_flags,direction,orientation,oversampling])
	if rid.is_valid():font.draw_string(rid,pos,text,alignment,width,font_size,tint,justification_flags,direction,orientation,oversampling)
func draw_ordered_triangles(ordered):
	if canvas_stream.active and use_native_object_nodes:
		_submit_native_world_shape(&"ordered_triangles", [ordered.indices, ordered.vertices, ordered.colors], canvas_stream.transform)
		return
	var rid=canvas_stream.command(["triangles",ordered.indices,ordered.vertices,ordered.colors]) if canvas_stream.active else get_canvas_item()
	if rid.is_valid():RenderingServer.canvas_item_add_triangle_array(rid,ordered.indices,ordered.vertices,ordered.colors)

static func _make_unit_circle() -> PackedVector2Array:
	var vertices = PackedVector2Array()
	for i in range(32): vertices.append(Vector2(cos(i*TAU/32),sin(i*TAU/32)))
	return vertices

func _ellipse_vertices(p: Vector2,size: Vector2) -> PackedVector2Array:
	return Transform2D(Vector2(size.x,0),Vector2(0,size.y),p)*_unit_circle

func _ground_cell_visible(x: float,z: float,view: Rect2) -> bool:
	var center=iso(x+.5,z+.5)
	return Rect2(center-tile,tile*2).intersects(view)

func _ready():
	if icon_kind == "" and is_instance_valid(game):
		basic_sink = BasicSink.create()
		plain_water = preload("res://scripts/rendering/asset_plain_water.gd").install()
		if plain_water != null and "--blink-live" in OS.get_cmdline_user_args():
			blink_service = preload("res://scripts/rendering/blink_live.gd").new()
	ground_art.use_stroke_mesh="--retained-ground-strokes" in OS.get_cmdline_user_args() and not "--legacy-ground-strokes" in OS.get_cmdline_user_args()
	use_grass_mesh=not "--legacy-grass-strokes" in OS.get_cmdline_user_args()
	use_cached_moving_art=not "--legacy-moving-art" in OS.get_cmdline_user_args()
	if use_cached_moving_art:moving_atlas.request(self)
	texture_filter=CanvasItem.TEXTURE_FILTER_LINEAR
	if icon_kind!="":
		furniture_art.cache_enabled=not "--legacy-furniture" in OS.get_cmdline_user_args()
		furniture_art.prepare_cache(self)
		return
	if icon_kind=="" and is_instance_valid(game):
		RenderingServer.frame_pre_draw.connect(_record_character_pick_submission)
		RenderingServer.frame_post_draw.connect(_record_character_pick_frame)
		furniture_art.cache_enabled=not "--legacy-furniture" in OS.get_cmdline_user_args()
		texture_filter=CanvasItem.TEXTURE_FILTER_LINEAR
		furniture_art.prepare_cache(self)
		use_cached_heads=not "--legacy-heads" in OS.get_cmdline_user_args()
		if use_cached_heads:head_atlas.request(self)

func _exit_tree():
	if RenderingServer.frame_pre_draw.is_connected(_record_character_pick_submission):RenderingServer.frame_pre_draw.disconnect(_record_character_pick_submission)
	if RenderingServer.frame_post_draw.is_connected(_record_character_pick_frame):RenderingServer.frame_post_draw.disconnect(_record_character_pick_frame)
	canvas_stream.release()
	background_cache.release()

var cooking_motion_strength=1.0
var cooking_reduce_motion=false
func _cooking_reduced_motion()->bool:
	if is_instance_valid(game) and game.has_meta("hud_reduce_motion"):return bool(game.get_meta("hud_reduce_motion"))
	return cooking_reduce_motion

func _update_cooking_motion(delta:float):
	if not is_instance_valid(game):return
	# Read accessibility once per frame, never once per stove/actor/layer.
	if game.compact_ui!=null and game.compact_ui.hud!=null:cooking_reduce_motion=game.compact_ui.hud._reduced_motion_requested()
	var previous=cooking_motion_strength
	var active=not game.paused and not game.editing and not game.save_recovery_blocked
	cooking_motion_strength=0.0 if _cooking_reduced_motion() else move_toward(cooking_motion_strength,1.0 if active else 0.0,maxf(delta,0.0)*4.0)
	if not is_equal_approx(previous,cooking_motion_strength):queue_redraw()

func _process(delta):
	_update_cooking_motion(delta)
	if is_instance_valid(game) and game.has_method("effective_frame_delta"):delta=game.effective_frame_delta(delta)
	# Shop artwork is static. CanvasItem already schedules its initial draw;
	# the retained commands stay valid when the tray is hidden/shown again.
	if icon_kind!="":
		# Shop thumbnails use the same original-art atlas. Retaining hundreds
		# of old polygon commands saved script time but not native draw cost.
		if furniture_art.cache_enabled and furniture_art.static_atlas.is_ready() and (not use_cached_moving_art or moving_atlas.is_ready()):queue_redraw()
		elif DisplayServer.get_name()!="headless" and ((furniture_art.cache_enabled and furniture_art.static_atlas.state in ["cold","warming"]) or (use_cached_moving_art and moving_atlas.state in ["cold","warming"])):
			furniture_art.prepare_cache(self);return
		set_process(false)
		return
	if is_instance_valid(game) and game.interaction!=null and game.interaction.get("manual_cleanup")!=null:
		if game.interaction.manual_cleanup.tick(delta):queue_redraw()
	_update_street_pedestrians(delta)
	var motion_delta=delta
	if is_instance_valid(game) and game.cafe_intro!=null and game.cafe_intro.active:
		motion_delta=game.cafe_intro.motion_delta(delta)
		if game.save_recovery_blocked or (game.compact_ui!=null and game.compact_ui.viewport_too_small):motion_delta=0.0
	update_motion(motion_delta)
	if frame_library!=null and _live_supported():
		# Camera controllers and input can still run later in this tick.
		# Submit once after processing, before CanvasItem draws are flushed.
		_present_live.call_deferred()
		return
	if not use_idle_retention or render_idle.needs_redraw(self):queue_redraw()

func _live_supported()->bool:
	return false

func _present_live()->void:
	pass

func _update_street_pedestrians(delta:float):
	if not is_instance_valid(game):return
	var active=not game.editing and not game.paused and not game.save_recovery_blocked
	if game.cafe_intro!=null and game.cafe_intro.active:delta=game.cafe_intro.motion_delta(delta)
	if game.compact_ui!=null and game.compact_ui.viewport_too_small:active=false
	var step=delta if active else 0.0
	var queue_positions=[]
	for visitor in game.model.outside_queue:
		if float(visitor.x)>-2.4:queue_positions.append(Vector2(float(visitor.x),float(visitor.z)))
	street_pedestrians.advance(step,queue_positions)
	road_traffic.advance(step,origin,tile,render_view_rect())
	bus_stop_pedestrians.advance(step,origin,tile,render_view_rect())
	street_pedestrians.observe_customers(game.model.customers,step,game.model.WALK_SPEED,_parking_visits())
	street_pedestrians.update_motion(step,origin,tile,render_view_rect())

func _parking_owned()->bool:
	# Historical fixture controllers without parking retain the unbought lawn.
	var owned=game.model.get("parking_owned")
	return owned is bool and owned

func _parking_visits()->Array:
	if not _parking_owned():return []
	var visits=game.model.get("parking_visits")
	return visits if visits is Array else []

func _draw_street_people(show_service:bool, scenery_trees:Array=[]):
	# Street traffic and exterior customers share the original scale and wall
	# occlusion. Sort their ground depth together before drawing the shell.
	var entries=street_pedestrians.entries(origin,tile,render_view_rect()) if show_service else []
	entries.append_array(Neighborhood.parking_cars(_parking_visits()))
	for guest in game.model.visual_customers():
		if not show_service:break
		if (float(guest.x)>=0 and float(guest.z)>=0) or str(guest.phase) in ["dirty","cleaning"]:continue
		var position=Vector2(float(guest.x),float(guest.z))
		if not StreetPedestrians.screen_bounds(position,origin,tile).intersects(render_view_rect()):continue
		entries.append({"position":position,"guest":guest})
	entries.sort_custom(func(a,b):return a.position.x+a.position.y<b.position.x+b.position.y)
	# At a depth tie, trees precede street actors without changing actor/car ties.
	if scenery_trees.size()>1:
		scenery_trees.sort_custom(func(a,b):return a.depth<b.depth if a.depth!=b.depth else str(a.tree_id)<str(b.tree_id))
	var next_tree=0
	for entry in entries:
		while next_tree<scenery_trees.size() and float(scenery_trees[next_tree].depth)<=entry.position.x+entry.position.y:
			_draw_depth_tree(scenery_trees[next_tree])
			next_tree+=1
		if bool(entry.get("parking_car",false)):
			Neighborhood.draw_oriented_car(self,entry.position,entry.heading,entry.color)
			continue
		var is_guest=entry.has("guest")
		var actor=entry.guest if is_guest else entry
		var key="guest_%s"%actor.id if is_guest else str(actor.key)
		var pose=motion.render_sample(key) if is_guest else street_pedestrians.motion.render_sample(key)
		var id:=int(actor.id if is_guest else actor.appearance)
		_draw_walker(actor,id,entry.position,pose,character_facings.get(key),is_guest or key.begins_with("street_departure_"))
	while next_tree<scenery_trees.size():
		_draw_depth_tree(scenery_trees[next_tree])
		next_tree+=1

func _draw_depth_tree(entry:Dictionary):
	var ground:Vector2=entry.position
	if entry.variant=="oak":_scenery_tree(ground,float(entry.scale))
	else:Neighborhood.greenery.draw_tree(self,iso(ground.x,ground.y),float(entry.scale)*ui_scale*zoom*(1.55 if game.wall_detail else 1.0),entry.variant)

func _draw_bus_stop_people(under_roof:bool,show_people:bool=true):
	if not show_people:return
	for actor in bus_stop_pedestrians.entries(origin,tile,render_view_rect(),under_roof):
		var pose=bus_stop_pedestrians.motion.render_sample(actor.key)
		_draw_walker(actor,actor.appearance,actor.position,pose,null,false)

# Keep the customer's body resident across the doorway and the street
# handoff. Ambient walkers can have the same appearance number as a diner.
var _street_customer := false
# motion.sample returns a private copy. Only transfer it to the deferred
# painter when no resting-pose snapshot needs the unmodified input.
var _submission_pose:Variant = null

func _draw_walker(actor:Dictionary,id:int,position:Vector2,pose:Dictionary,facing,customer:bool):
	var heading:Vector2=pose.heading if pose.blend>.02 else actor.get("heading",Vector2.ZERO)
	_place_actor(actor,pose,iso(position.x,position.y),heading,facing)
	_street_customer=customer
	_submission_pose=pose
	character(Vector2.ZERO,id,false,pose.blend>.02,false,"walking",0,Vector2(18,-28),heading,"none","none",pose)
	_submission_pose=null
	_street_customer=false
	art_transform(Vector2.ZERO)

func _place_actor(actor:Dictionary,pose:Dictionary,anchor:Vector2,direction:Vector2,facing)->float:
	var face:float=float(facing.mirror) if facing!=null else (-1.0 if direction.x-direction.y<-.01 else 1.0)
	pose["mirror"]=face
	pose["view_back"]=bool(facing.back) if facing!=null else direction.x+direction.y<0
	character_appearance.apply_actor(actor,pose)
	art_transform(anchor,0,Vector2(face,1)*ui_scale*zoom*(1.55 if game.wall_detail else 1.0))
	return face

func _prune_departed_guest_motion():
	# Only rendering history is retired. Keep dirty-table/service/floor-effect
	# owners until their authoritative records are gone; staff keys never enter
	# this guest-only index. No actor, route, foot contact or ledger is mutated.
	var retained={}
	for guest in game.model.visual_customers():retained[int(guest.id)]=true
	for id in game.service_guests:retained[int(id)]=true
	for record in game.floor_tasks.messes.values():
		var id=int(record.get("source_guest_id",-1))
		if id>=0:retained[id]=true
	if blink_service!=null and blink_service.has_method("retire_departed"):blink_service.retire_departed(retained)
	for id in seat_blends.keys():
		if retained.has(int(id)):continue
		var key="guest_%s"%id
		motion.remove(key)
		_seated_contacts.erase(key)
		seat_blends.erase(id)
		stance_offsets.erase(key)
		character_facings.erase(key)
		carry_hand_offsets.erase(key)

# The staff facing pass already samples the complete foot pose. Transfer it
# once to the retained body row. Overlays must receive their own mutable pose.
var _staff_samples:Dictionary={}

# A settled sitter has no remaining interpolation. The motion snapshot is
# invalidated by the first displacement. Blink, symbols, eating and service
# clocks are sampled by the painter independently of this ground contact.
var _seated_contacts:Dictionary={}

func update_motion(delta: float):
	_staff_samples.clear()
	if not is_instance_valid(game):return
	for index in sink_drop_lowering.keys():
		if int(index)>=game.staff_states.size() or str(game.staff_states[int(index)].get("art_action",""))!="dropping_dishes":sink_drop_lowering.erase(index)
	# A bounded sweep avoids rebuilding the live-ID set every rendered frame.
	guest_motion_cleanup_elapsed+=maxf(0.0,delta)
	if guest_motion_cleanup_elapsed>=1.0:
		guest_motion_cleanup_elapsed=0.0
		_prune_departed_guest_motion()
	# Renderer-only motion uses the same row snapshot for all seat/station
	# lookups in this tick; no index survives a model or frame transition.
	var prior_items:Variant=_presentation_item_rows
	_presentation_item_rows=_index_presentation_items()
	if game.editing or game.paused:
		_update_meal_docking(0.0) # Seed load-time presentation without advancing a paused transition.
		_presentation_item_rows=prior_items
		return
	_update_meal_docking(delta)
	for guest in game.model.visual_customers():
		var key="guest_%s"%guest.id
		var position=Vector2(float(guest.x),float(guest.z))
		var docking=Vector2.ZERO
		var contact:Variant=_seated_contacts.get(key)
		var stable:bool=frame_library!=null and guest.get("seated",false) and not guest.get("dismounting",false) and not game.editing
		var dining_table:Dictionary=_presentation_item(int(guest.table_id)) if stable else {}
		var chair_offset:Variant=meal_chair_offsets.get(int(guest.chair_id)) if stable else null
		stable=stable and not dining_table.is_empty() and chair_offset!=null
		if contact!=null:
			if (stable and contact.position==position and contact.table==Vector2(dining_table.x,dining_table.z)
					and contact.chair_offset==chair_offset and contact.stance==stance_offsets.get(key)
					and seat_blends.get(int(guest.id))==1.0 and is_same(contact.facing,character_facings.get(key))
					and is_same(contact.rest,motion.rest_snapshot(key))):
				continue
			_seated_contacts.erase(key)
		if bool(guest.get("seated",false)):
			docking=_guest_seated_offset(guest,position)
		elif guest.phase=="paying":
			var register=_presentation_item(int(guest.get("checkout_register_id",-1)))
			if not register.is_empty():
				var toward=Vector2(register.x+.5,register.z+.5)-position
				docking=toward.normalized()*CheckoutArt.payment_inset(toward,int(register.rot),false)
		stance_offsets[key]=(stance_offsets.get(key,docking if bool(guest.get("seated",false)) else Vector2.ZERO) as Vector2).move_toward(docking,delta*1.5)
		motion.update(key,position+stance_offsets[key],delta)
		var target=_seat_blend_target(guest)
		seat_blends[int(guest.id)]=target if bool(guest.get("dismounting",false)) else move_toward(float(seat_blends.get(int(guest.id),0.0)),target,delta*(4.0 if target>0 else 8.0))
		var heading:Vector2=guest.get("heading",Vector2.RIGHT)
		if float(seat_blends[int(guest.id)])>.01 or bool(guest.get("dismounting",false)):
			var table=_presentation_item(int(guest.table_id))
			if not table.is_empty():heading=Vector2(table.x+.5,table.z+.5)-position
		_update_character_facing(key,heading)
		if stable and stance_offsets[key]==docking and seat_blends[int(guest.id)]==1.0 and character_facings.has(key):
			var rest=motion.rest_snapshot(key)
			if rest!=null and delta>0 and is_finite(delta):
				contact={}
				contact.position=position
				contact.table=Vector2(dining_table.x,dining_table.z)
				contact.chair_offset=chair_offset
				contact.stance=docking
				contact.facing=character_facings[key]
				contact.rest=rest
				_seated_contacts[key]=contact
	var natural={}
	for i in game.staff_states.size():
		var key="staff_%s"%i
		natural[key]=_staff_docking(game.staff_states[i],key)
	var shared=_shared_staff_stances(natural,delta)
	for i in range(game.staff_states.size()):
		var staff=game.staff_states[i]
		var key="staff_%s"%i
		var docking:Vector2=shared.get(key,natural[key])
		var offset:Vector2=stance_offsets.get(key,Vector2.ZERO)
		var next_offset=offset.move_toward(docking,delta*(1.94 if _water_t3_dock(staff,key).is_finite() and not shared.has(key) else 1.5))
		# Ease out of the offset press stance along the aisle. A fast lateral
		# correction here would drag the support foot sideways on step one.
		if blink_service!=null and staff.art_action=="carrying_drink" and not shared.has(key) and docking==Vector2.ZERO:
			next_offset=offset.move_toward(docking,delta*.42)
		var target:Vector2=staff.pos+next_offset
		# Shared work has already solved this step for body and contact clearance.
		if not shared.has(key) and not game.editing and (offset!=Vector2.ZERO or next_offset!=Vector2.ZERO):
			var budget:float=CafeModel.STAFF_WALK_SPEED
			var bounded=motion.limit_travel(key,target,delta*budget)
			if bounded!=target:next_offset=bounded-staff.pos
		stance_offsets[key]=next_offset
		motion.update(key,staff.pos+next_offset,delta)
		var sample=motion.render_sample(key)
		var direction=_staff_visual_heading(staff,sample)
		if blink_service!=null:blink_service.update(key,staff,staff.pos+next_offset,direction,delta)
		if frame_library!=null:_staff_samples[key]=[staff,sample,direction]
		_update_character_facing(key,direction)
		var facing=character_facings[key]
		var mirror=float(facing.mirror)
		var carry=DirectionalCharacter.carry_anchor(bool(facing.back))
		var carrying_pan=str(staff.get("art_tool",""))=="dustpan" or str(staff.get("art_payload",""))=="trash"
		if carrying_pan:carry=DirectionalCharacter.CleaningPose.relaxed_pan_hand(bool(facing.back))
		var target_hand=Vector2(carry.x*mirror,carry.y)
		var carrying=str(staff.get("art_action","")) in ["carrying_to_pass","carrying_plate","carrying_drink","carrying_dishes","carrying_trash"] or str(staff.get("art_payload","none"))!="none" or carrying_pan
		# A held cup/plate turns across the torso continuously when a walking
		# sprite changes facing. It must not flip instantaneously to the other hand.
		carry_hand_offsets[key]=(carry_hand_offsets.get(key,target_hand) as Vector2).move_toward(target_hand,delta*90.0) if carrying else target_hand
	_presentation_item_rows=prior_items

func _water_t3_dock(staff:Dictionary,key:String)->Vector2:
	if plain_water==null or staff.get("job_kind")!="brew" or int(staff.get("job_step",-1))!=0:return Vector2.INF
	if staff.art_action not in ["walking","preparing_drink"]:return Vector2.INF
	if staff.art_action=="preparing_drink" and float(staff.art_phase)>.18:return Vector2.INF
	var property=_presentation_item(int(staff.get("art_target_id",-1)))
	if property.get("kind")!="beverage" or int(property.rot)!=3 or not plain_water.owns(self,3,int(property.id)):return Vector2.INF
	var face:=Vector2i(staff.destination)
	if game.model.workface_cell(property)!=face or game.model.edge_blocked(face,face+Vector2i.UP):return Vector2.INF
	var shown:Vector2=motion.limit_travel(key,staff.pos,0.0)
	if Vector2i(floori(shown.x),floori(shown.y))!=face or Vector2i(floori(staff.pos.x),floori(staff.pos.y))!=face:return Vector2.INF
	return Vector2(-.44,-.085)

func _staff_docking(staff:Dictionary,key:String)->Vector2:
	if blink_service!=null and staff.art_action in ["preparing_drink","collecting_drink"]:
		var machine=_presentation_item(staff.art_target_id)
		if machine.get("kind")=="beverage":
			# Foot origin in the authored press pose, in game cells.
			return Vector2(machine.x+.5,machine.z+.5)+Vector2(-11,44.5).rotated(machine.rot*PI/2)/55.154-staff.pos
	var water_dock:=_water_t3_dock(staff,key)
	if water_dock.is_finite():return water_dock
	var docking=Vector2.ZERO
	if str(staff.get("art_action","")) in ["sweeping","mopping"]:
		if not floor_approach_cache.has(key):floor_approach_cache[key]={}
		docking=FloorCleaningApproach.cached_offset(staff.pos,staff.get("art_target",staff.pos),game.model,stance_offsets.get(key,Vector2.ZERO),floor_approach_cache[key])
	elif str(staff.get("art_action","")) in ["taking_order","preparing_food","cooking","plating","preparing_drink","placing_plate","dropping_dishes","collecting_plate","collecting_drink","serving","collecting","wiping","washing","disposing_trash","taking_payment"]:
		var target=staff.get("art_target",staff.pos)
		var station=_presentation_item(int(staff.get("art_target_id",-1)))
		# A table has no tall cabinet: keep the worker on its aisle side so
		# the tabletop does not swallow its shoulders during the small gesture.
		var station_kind=game.model.service_kind(station.get("kind",""))
		var inset=.12 if station_kind=="table" else .40
		if station_kind=="counter":inset=.27
		if station_kind=="beverage":inset=.44
		# Keep the whole owned stove job planted through prep and cooking.
		if station_kind=="stove" and str(staff.get("job_kind",""))=="cook" and int(staff.get("station_id",-1))==int(station.get("id",-2)):inset=FurnitureArt.CookingFood.WORK_INSET
		if station_kind=="stove" and staff.art_action=="collecting_plate":
			return Vector2(0,-.41).rotated(posmod(int(station.rot),4)*PI/2)
		if str(staff.get("art_action",""))=="washing":inset=SinkWashArt.work_inset(int(station.get("rot",0)))
		if str(staff.get("art_action",""))=="dropping_dishes":inset=SinkWashArt.DROP_INSET
		if str(staff.get("art_action",""))=="taking_payment":inset=CheckoutArt.payment_inset(target-staff.pos,int(station.get("rot",0)),true)
		# Wiping needs actual tabletop contact with the same short arms. Only
		# this job steps close to the edge; serving keeps its small aisle lean.
		if station_kind=="table" and str(staff.get("art_action",""))=="wiping":inset=DirectionalCharacter.CleaningPose.table_inset(target-staff.pos)
		if target.distance_to(staff.pos)>.1:docking=(target-staff.pos).normalized()*inset
	# A front drop uses the outer corner of the existing work tile. Begin the
	# sidestep on arrival; the janitor retains its authored washing contact.
	if str(staff.get("art_action","")) in ["carrying_dishes","dropping_dishes"]:
		var sink=_presentation_item(int(staff.get("art_target_id",-1)))
		if sink.get("kind","")=="sink":
			var front=game.model.workface_cell(sink)
			if staff.destination==front and staff.pos.distance_to(game.model.cell_center(front))<.75:
				docking=SinkWashArt.front_drop_stance(int(sink.rot))
	return docking

func _shared_staff_stances(natural:Dictionary,delta:float)->Dictionary:
	var groups={};var result={};var current_cache={};var live={}
	shared_stance_constraints.clear()
	shared_stance_stats={"candidate_checks":0,"candidate_steps":0,"motion_previews":0,"groups":0,"participants":0}
	if not game.has_method("_service_target"):shared_stance_cache.clear();return result
	for index in game.staff_states.size():
		var staff=game.staff_states[index]
		if game.model.layout_held("staff",index) or str(staff.get("blocked_reason",""))!="":continue
		if str(staff.get("art_action","")) not in ["taking_order","serving","collecting","wiping","sweeping","mopping","disposing_trash"]:continue
		var cell:Vector2i=staff.destination;var center=game.model.cell_center(cell)
		if staff.pos.distance_to(center)>=.03 or str(staff.get("job_kind",""))=="":continue
		var target=game._service_target(staff)
		if target.is_empty():continue
		var claim=SharedWorkStance.Claims.contact(staff,target,cell,index)
		if claim.is_empty() or bool(claim.exclusive):continue
		var key="staff_%s"%index
		var entry={"key":key,"worker":index,"actor_id":staff.node.get_instance_id(),"center":center,"contact":staff.art_target,"target_id":int(target.id),"kind":str(target.kind),"action":str(staff.art_action),"natural":natural[key],"claim":claim}
		if entry.action=="wiping" and target.kind=="table":entry.geometry_target=target
		if not groups.has(cell):groups[cell]=[]
		groups[cell].append(entry);live[key]=cell
	# Completion removes task ownership immediately, not the body that is still
	# on screen. Retain only previous participants, not arbitrary nearby actors.
	for cell in shared_stance_cache:
		var prior=shared_stance_cache[cell]
		for old in prior.get("entries",[]):
			if live.has(old.key) or int(old.worker)>=game.staff_states.size():continue
			var staff=game.staff_states[int(old.worker)]
			if staff.node.get_instance_id()!=int(old.get("actor_id",-1)) or game.model.layout_held("staff",int(old.worker)):continue
			var held:Vector2=stance_offsets.get(old.key,Vector2.ZERO)
			# A cell/radius boundary is not a safe release condition. Each live
			# actor belongs to at most one current display group; retain only its
			# nonzero offset until normal drawing is clear, then discard it.
			if held.is_equal_approx(natural[old.key]) and _shared_release_clear(staff,old,prior.entries,natural):continue
			var entry={"key":old.key,"worker":old.worker,"actor_id":old.actor_id,"center":staff.pos,"contact":staff.pos+natural[old.key],"target_id":-1,"kind":"display","action":str(staff.art_action),"natural":natural[old.key],"claim":{},"lookahead":_shared_departure_lookahead(staff,old.center)}
			# A final painted work frame keeps its real contact but owns nothing.
			# This works for synthetic local disposal and every retained action,
			# instead of an allowlist that forgets one completion order.
			if str(staff.art_action)==str(old.action) and staff.art_target==old.contact and staff.pos.distance_to(old.center)<.03:
				entry.contact=old.contact;entry.target_id=old.target_id;entry.kind=old.kind
				var target=_presentation_item(int(old.target_id))
				if not target.is_empty() and entry.action=="wiping" and target.kind=="table":entry.geometry_target=target
			if not groups.has(cell):groups[cell]=[]
			groups[cell].append(entry);live[old.key]=cell
	var wall_query := {}
	for cell in groups:
		var entries:Array=groups[cell]
		if entries.size()<2:continue
		shared_stance_stats.groups+=1;shared_stance_stats.participants+=entries.size()
		# Item references are frame-local geometry input, never copied into
		# retained display state or its signature.
		var descriptors=[]
		for entry in entries:
			if entry.has("geometry_target"):
				var target=entry.geometry_target
				entry.erase("geometry_target")
				_shared_contact_geometry(entry,target,false)
			descriptors.append(entry.duplicate())
		var signature=[game.model.get_instance_id(),game.model.revision,descriptors]
		var cached=shared_stance_cache.get(cell,{})
		var changed=cached.get("signature",[])!=signature
		if changed:
			_prepare_stance_clearance(entries)
			cached={"signature":signature.duplicate(true),"entries":descriptors.duplicate(true),"placement":SharedWorkStance.solve(entries,game.model,stance_offsets,cached.get("placement",{}).get("domains",{}),cached.get("placement",{}).get("offsets",{}),wall_query)}
			shared_stance_stats.candidate_checks+=int(cached.placement.metrics.candidate_checks)
		var settled=bool(cached.placement.clear) and entries.all(func(entry):return (stance_offsets.get(entry.key,Vector2.ZERO) as Vector2).is_equal_approx(cached.placement.offsets[entry.key]))
		# A stationary body can still have a shoe finishing its existing step.
		# Check that exact next pose before reusing the settled placement.
		if settled:
			for entry in entries:
				if not entry.has("table_geometry"):continue
				if cached.get("resting_contacts",{}).has(entry.key) and motion.settled(entry.key):continue
				shared_stance_stats.motion_previews+=1
				if SharedWorkStance.TableContact.support_gap(entry,stance_offsets[entry.key],motion.preview(entry.key,entry.center+stance_offsets[entry.key],delta))<SharedWorkStance.TableContact.INK_MARGIN:settled=false;break
				if motion.settled(entry.key):
					if not cached.has("resting_contacts"):cached.resting_contacts={}
					cached.resting_contacts[entry.key]=true
		if not settled and not changed:_prepare_stance_clearance(entries)
		var next={"offsets":cached.placement.offsets,"clear":true} if settled else SharedWorkStance.step(entries,game.model,cached.placement,stance_offsets,delta,motion,wall_query)
		shared_stance_stats.candidate_steps+=int(next.get("candidate_steps",0));shared_stance_stats.motion_previews+=int(next.get("motion_previews",0))
		if not settled and bool(next.clear):
			var docked=true
			for entry in entries:
				if cached.placement.choices[entry.key].has(next.offsets[entry.key]):continue
				shared_stance_stats.candidate_checks+=1
				if not SharedWorkStance._valid(entry,next.offsets[entry.key],game.model,wall_query):docked=false;break
			if docked:
				# Accept a proven continuous contact, not only an arbitrary grid
				# endpoint. Otherwise a valid escape step keeps chasing a bad rest.
				cached.placement.offsets=next.offsets.duplicate();cached.placement.clear=true
		# Failure never collapses a previously separated group back through its
		# colleague. Keep the best legal bounded step and expose the constraint.
		if not bool(cached.placement.clear) or not bool(next.clear):shared_stance_constraints.append(cell)
		for entry in entries:result[entry.key]=next.offsets[entry.key]
		var released=entries.all(func(entry):return entry.claim.is_empty() and (next.offsets[entry.key] as Vector2).distance_squared_to(natural[entry.key])<.000001)
		if not released:current_cache[cell]=cached
	shared_stance_cache=current_cache
	return result

func _shared_release_clear(staff:Dictionary,old:Dictionary,peers:Array,natural:Dictionary)->bool:
	var shown:Vector2=staff.pos+natural[old.key]
	var future:Vector2=_shared_departure_lookahead(staff,old.center)+natural[old.key]
	for peer in peers:
		if peer.key==old.key or int(peer.worker)>=game.staff_states.size():continue
		var other=game.staff_states[int(peer.worker)]
		if other.node.get_instance_id()!=int(peer.actor_id):continue
		var current:Vector2=other.pos+stance_offsets.get(peer.key,Vector2.ZERO)
		var released:Vector2=_shared_departure_lookahead(other,peer.center)+natural[peer.key]
		# A last peer may return to natural docking when the group dissolves.
		# Check that release sweep too, rather than an arbitrary tile radius.
		if SharedWorkStance._swept_separation(shown,future,current,released)<1.0:return false
	return true

func _shared_departure_lookahead(staff:Dictionary,previous:Vector2)->Vector2:
	var direction:Vector2=staff.pos-previous
	if direction.length_squared()<.000001:return staff.pos
	# Walk at most the next two existing route segments, not a new route.
	var point:Vector2=staff.pos;var remaining=SharedWorkStance.BODY_GAP
	for index in range(int(staff.index),mini(staff.path.size(),int(staff.index)+2)):
		var target=game.model.cell_center(staff.path[index]);var length=point.distance_to(target)
		if length>=remaining:return point.move_toward(target,remaining)
		point=target;remaining-=length
	return point

func _shared_contact_geometry(entry:Dictionary,target:Dictionary,include_items:bool=true):
	if str(entry.action)!="wiping" or str(target.kind)!="table":return
	# Only this actual target's authored contact envelope replaces its tile
	# proxy. All unrelated furniture, owned-floor and wall checks stay intact.
	entry.table_geometry=SharedWorkStance.TableContact.geometry(_dining_style(int(target.id)),int(target.get("rot",0)))

	if include_items:entry.clearance_items=game.model.items.filter(func(item):return int(item.id)!=int(target.id))

func _prepare_stance_clearance(entries:Array):
	for entry in entries:
		if entry.has("table_geometry"):
			entry.clearance_items=game.model.items.filter(func(item):return int(item.id)!=int(entry.target_id))
		entry.clearance_items=SharedWorkStance.local_clearance(entry,game.model,stance_offsets.get(entry.key,Vector2.ZERO))

func _update_character_facing(key:String,heading:Vector2):
	if heading.length_squared()<.00001:return
	var d=heading.normalized();var next={"back":d.x+d.y<0.0,"mirror":-1.0 if d.x-d.y<0.0 else 1.0}
	if not character_facings.has(key):character_facings[key]=next;return
	# Four coherent directions; hysteresis prevents jitter around a diagonal.
	var previous=character_facings[key]
	if absf(d.x+d.y)<.30:next.back=previous.back
	if absf(d.x-d.y)<.30:next.mirror=previous.mirror
	character_facings[key]=next
func _seat_blend_target(guest:Dictionary) -> float:
	if bool(guest.get("dismounting",false)):
		# The short first segment lowers the feet over the chair edge. Keep
		# chair-facing through the sidestep, then turn once clear and upright.
		# Route, reservations, world speed and model clocks are unchanged.
		return 1.0-smoothstep(0.0,.35,float(guest.get("dismount_progress",0.0)))
	if bool(guest.get("seated",false)):return 1.0
	# Turn and lower into the chair during the final short side-entry segment,
	# not after walking upright through the back rail at its exact center.
	var route:Array=guest.get("route",[])
	if str(guest.get("phase",""))=="arriving" and not route.is_empty() and int(guest.get("route_index",0))>=route.size()-1:
		var remaining=Vector2(float(guest.x),float(guest.z)).distance_to(route[-1])
		return clampf(1.0-remaining/.40,0,1)
	return 0.0

func _update_meal_docking(delta:float):
	var visual_delta=maxf(delta,0)
	var active={}
	for guest in game.model.customers:
		var chair=_presentation_item(int(guest.chair_id));var table=_presentation_item(int(guest.table_id))
		if chair.is_empty() or table.is_empty():continue
		var id=int(chair.id);active[id]=true
		var toward=Vector2(table.x-chair.x,table.z-chair.z).normalized()
		table_dining_directions[int(table.id)]=-toward
		var eating=str(guest.phase)=="eating" and bool(guest.get("seated",false)) and not bool(guest.get("dismounting",false))
		var target=DiningPlacement.target_dock(toward,eating)
		meal_chair_offsets[id]=(meal_chair_offsets.get(id,target) as Vector2).move_toward(target,visual_delta*DiningPlacement.DOCK_SPEED)
	for id in meal_chair_offsets.keys():
		if active.has(id):continue
		meal_chair_offsets[id]=(meal_chair_offsets[id] as Vector2).move_toward(Vector2.ZERO,visual_delta*DiningPlacement.DOCK_SPEED)
		if (meal_chair_offsets[id] as Vector2).length_squared()<.000001:meal_chair_offsets.erase(id)
	for id in table_dining_directions.keys():
		if _presentation_item(int(id)).is_empty():table_dining_directions.erase(id)

func _meal_chair_offset(entry:Dictionary)->Vector2:
	if not is_instance_valid(game) or game.editing or bool(entry.get("preview",false)) or str(entry.get("kind","")) not in ["chair","bench"]:return Vector2.ZERO
	var id=int(entry.id)
	if meal_chair_offsets.has(id):return meal_chair_offsets[id]
	# A paused/load-at-mealtime first frame starts at its state-derived pose.
	for guest in _drawing_guests("chair",id):
		if int(guest.chair_id)!=id or str(guest.phase)!="eating" or not bool(guest.get("seated",false)) or bool(guest.get("dismounting",false)):continue
		var table=_presentation_item(int(guest.table_id))
		if not table.is_empty():return DiningPlacement.target_dock(Vector2(table.x-entry.x,table.z-entry.z),true)
	return Vector2.ZERO

func _guest_seated_offset(guest:Dictionary,position:Vector2)->Vector2:
	var table=_presentation_item(int(guest.table_id));var chair=_presentation_item(int(guest.chair_id))
	if table.is_empty():return Vector2.ZERO
	var anchor=position;var weight=1.0
	if bool(guest.get("dismounting",false)):
		if not chair.is_empty():anchor=Vector2(chair.x+.5,chair.z+.5)
		weight=1.0-smoothstep(.35,1.0,float(guest.get("dismount_progress",0)))
	return (Vector2(table.x+.5,table.z+.5)-anchor).normalized()*.12*weight+_meal_chair_offset(chair)

func _render_position(key:String,position:Vector2) -> Vector2:
	if _people_pool!=null and game.service_blend>=1.0 and stance_offsets.has(key):
		return position+stance_offsets[key]
	if is_instance_valid(game) and game.has_method("service_position") and game.service_blend<1.0:
		position=game.service_position(key,position)
	if stance_offsets.has(key):return position+stance_offsets[key]
	if is_instance_valid(game) and key.begins_with("guest_"):
		for guest in _drawing_guests("key",key):
			if key=="guest_%s"%guest.id and bool(guest.get("seated",false)):return position+_guest_seated_offset(guest,position)
	return position

func camera_insets()->Vector4:
	if is_instance_valid(game) and game.get("compact_ui")!=null and game.compact_ui.hud!=null:
		return game.compact_ui.hud._safe_insets()
	return Vector4.ZERO

func camera_play_rect()->Rect2:
	var view=get_viewport_rect().size;var hud_top=104.0
	if is_instance_valid(game) and game.get("compact_ui")!=null and game.compact_ui.hud!=null:
		hud_top=game.compact_ui.hud.layout_host.get_global_rect().end.y+8.0
	return CameraBounds.play_rect(view,hud_top)

func camera_safe_rect(reserve_shop:bool=true)->Rect2:
	var view=get_viewport_rect().size;var insets=camera_insets()
	var browse_top=-1.0;var hud_top=camera_play_rect().position.y
	if is_instance_valid(game) and game.get("compact_ui")!=null:
		if game.compact_ui.hud!=null:
			hud_top=game.compact_ui.hud.layout_host.get_global_rect().end.y+CameraBounds.ViewportLayout.edge_gap(view,insets)
		if game.compact_ui.shop_ui!=null:browse_top=game.compact_ui.shop_ui.browse_rect().position.y
	return CameraBounds.safe_rect(view,hud_top,insets,browse_top,reserve_shop)

func camera_fit_rect()->Rect2:
	return camera_safe_rect(not is_instance_valid(game) or game.editing)

func camera_world_bounds()->Rect2:
	var width=12.0;var depth=17.0
	if is_instance_valid(game) and game.get("model")!=null:
		width=float(game.model.visible_land_width());depth=float(game.model.visible_land_depth())
		if not game.editing:
			width=float(game.model._width_for(game.model.owned_parcels))
			depth=float(game.model._depth_for(game.model.owned_parcels))
	return Rect2(Vector2(-depth*39,-128),Vector2((width+depth)*39,128+(width+depth)*19.5))

func camera_fit_zoom()->float:
	var safe=camera_fit_rect();var bounds=camera_world_bounds()
	var detail=1.55 if is_instance_valid(game) and game.wall_detail else 1.0
	return minf(safe.size.x/bounds.size.x,safe.size.y/bounds.size.y)/maxf(.000001,ui_scale*detail)

func camera_neighborhood_zoom()->float:
	# The whole bounded square can fit below the HUD, including portrait.
	# This only lowers manual zoom; Home/Fit still frames the owned cafe.
	var safe=camera_safe_rect(false)
	var bounds=CameraLandmarks.inspection_bounds(Vector2(39,19.5))
	var detail=1.55 if is_instance_valid(game) and game.wall_detail else 1.0
	return minf(maxf(1.0,safe.size.x-80.0)/bounds.size.x,maxf(1.0,safe.size.y-64.0)/bounds.size.y)/maxf(.000001,ui_scale*detail)

func camera_zoom_limits()->Vector2:
	var detail=1.55 if is_instance_valid(game) and game.wall_detail else 1.0
	var limits=CameraBounds.zoom_limits(get_viewport_rect().size,Vector2(39,19.5)*ui_scale*detail,camera_play_rect().position.y,camera_insets())
	# Fit is always reachable, including short landscape and inset displays.
	limits.x=minf(limits.x,minf(camera_fit_zoom(),camera_neighborhood_zoom()))
	return limits

func update_projection(clamp_camera:bool=true):
	var size=get_viewport_rect().size
	var safe=camera_safe_rect()
	var inspection=CameraBounds.inspection_rect(size,camera_play_rect().position.y,camera_insets())
	# HUD/shop controls can settle a frame after the viewport resize itself.
	var resized=_camera_view_size!=Vector2.ZERO and (_camera_view_size!=size or not _camera_safe_rect.is_equal_approx(safe) or not _camera_inspection_rect.is_equal_approx(inspection))
	var resize_anchor=Vector2.INF
	var keep_close=resized and is_equal_approx(zoom,_camera_max_zoom)
	var keep_fit=resized and is_equal_approx(zoom,_camera_fit_zoom)
	if resized and tile.x>0 and tile.y>0:
		resize_anchor=screen_to_world(_camera_inspection_rect.get_center())
	# Frame the finite expansion area at desktop sizes. The same framing is
	# retained in Play and Decorate so opening the tray never jumps the map.
	var map_depth=float(game.model.visible_land_depth()) if is_instance_valid(game) and game.get("model")!=null else 17.0
	var map_width=float(game.model.BASE_WIDTH) if is_instance_valid(game) and game.get("model")!=null else 12.0
	if is_instance_valid(game) and game.model.has_method("visible_land_width"):map_width=float(game.model.visible_land_width())
	var bounds=Rect2(Vector2(-map_depth*39,-128),Vector2((map_width+map_depth)*39,128+(map_width+map_depth)*19.5))
	var available=camera_play_rect()
	ui_scale=minf(available.size.x/bounds.size.x,available.size.y/bounds.size.y)
	var frame_center=available.get_center()
	var focus=bounds.get_center()
	# Portrait starts with its readable working-area view. Initial focus is
	# cached, so editing never pulls the map back to the furniture.
	if size.x<650 and size.y>size.x:
		ui_scale=maxf(.50,minf((size.x-36.0)/430.0,(size.y-300.0)/500.0))
		if not portrait_focus.is_finite():
			var focus_bounds=Rect2(Vector2(175,155),Vector2.ZERO);var first=true
			for item in game.model.items:
				if game.model.service_kind(item.kind) not in game.model.SERVICE_KINDS:continue
				var q=Vector2((item.x-item.z)*39,(item.x+item.z+1)*19.5)
				var item_bounds=Rect2(q+Vector2(-30,-75),Vector2(60,83))
				focus_bounds=item_bounds if first else focus_bounds.merge(item_bounds);first=false
			portrait_focus=focus_bounds.get_center()
		frame_center=Vector2(size.x*.5,(130+size.y-220)*.5)
		focus=portrait_focus
	var limits=camera_zoom_limits()
	if not is_finite(zoom):zoom=1.0
	zoom=clampf(limits.y if keep_close else (camera_fit_zoom() if keep_fit else zoom),limits.x,limits.y)
	if not pan_offset.is_finite():pan_offset=Vector2.ZERO
	tile=Vector2(39,19.5)*ui_scale*zoom
	var base_origin=frame_center-focus*ui_scale*zoom
	if is_instance_valid(game) and game.wall_detail:
		tile*=1.55
		base_origin=Vector2(size.x*.80,130*ui_scale)
	origin=base_origin+pan_offset
	if keep_fit and not keep_close:
		var detail=1.55 if is_instance_valid(game) and game.wall_detail else 1.0
		pan_offset+=camera_fit_rect().get_center()-(origin+camera_world_bounds().get_center()*ui_scale*zoom*detail)
	elif resize_anchor.is_finite():
		pan_offset+=inspection.get_center()-iso(resize_anchor.x,resize_anchor.y)
	if clamp_camera:
		pan_offset=CameraBounds.clamp_pan(pan_offset,base_origin,tile,map_width,map_depth,size,available.position.y,safe,CameraLandmarks.inspection_bounds(tile))
	origin=base_origin+pan_offset
	_camera_view_size=size;_camera_inspection_rect=inspection;_camera_max_zoom=limits.y
	_camera_safe_rect=safe;_camera_fit_zoom=camera_fit_zoom()

func focus_fresh_start():
	var size=get_viewport_rect().size
	# Portrait already starts close. Apply the desktop framing only once;
	# normal pan/zoom and entering Decorate keep this same projection.
	if size.x<650:return
	zoom=1.15;update_projection()
	var depth=float(game.model.BASE_DEPTH);var width=float(game.model.BASE_WIDTH)
	var bounds=Rect2(Vector2(-depth*39,-WALL_HEIGHT),Vector2((width+depth)*39,WALL_HEIGHT+(width+depth)*19.5))
	var available=camera_play_rect()
	pan_offset+=available.get_center()-(origin+bounds.get_center()*ui_scale*zoom)
	update_projection()

func fit_overview():
	update_projection()
	zoom=camera_fit_zoom();update_projection(false)
	var detail=1.55 if is_instance_valid(game) and game.wall_detail else 1.0
	pan_offset+=camera_fit_rect().get_center()-(origin+camera_world_bounds().get_center()*ui_scale*zoom*detail)
	update_projection();queue_redraw()

func col(c):
	var color = Color(c) if c is String else c
	color.a *= opacity
	return color
# Godot builds its antialias fringe in the submitted point coordinates. If
# the draw transform magnifies those coordinates, the fringe magnifies too.
# Submit strokes in raster coordinates at close zoom and during the 4x atlas bake;
# authored centerlines, stroke widths, fill geometry and palette stay unchanged.
func art_transform(offset:Vector2,rotation:float=0.0,scale:Vector2=Vector2.ONE):
	_set_art_matrix(Transform2D(rotation,scale,0.0,offset+_presentation_offset))

func art_local_begin(offset:Vector2)->Transform2D:
	var saved=_art_transform
	_set_art_matrix(saved.translated_local(offset))
	return saved
func art_local_end(saved:Transform2D):_set_art_matrix(saved)
func _set_art_matrix(value:Transform2D):
	_art_transform = value
	var outer = native_draw_target.get_global_transform_with_canvas() if native_draw_target != null else get_global_transform_with_canvas()
	if outer != _cached_outer:
		_cached_outer = outer
		_cached_outer_valid = not is_zero_approx(outer.determinant())
		_cached_outer_inverse = outer.affine_inverse() if _cached_outer_valid else Transform2D.IDENTITY
	_stroke_to_raster = outer * value
	# Translation cannot change a stroke's raster width. Reuse the basis
	# calculation and outer inverse across all shapes sharing these matrices.
	if _stroke_to_raster.x != _cached_stroke_x or _stroke_to_raster.y != _cached_stroke_y:
		_cached_stroke_x = _stroke_to_raster.x
		_cached_stroke_y = _stroke_to_raster.y
		_cached_stroke_scale = art_stroke_scale(_stroke_to_raster)
	_stroke_raster_scale = _cached_stroke_scale if _cached_outer_valid else 0.0
	_stroke_from_raster = _cached_outer_inverse
	art_draw_set_transform_matrix(value)

static func art_stroke_scale(transform:Transform2D)->float:
	var horizontal=transform.x.length()
	var vertical=transform.y.length()
	# One scalar width preserves circular strokes only for uniform scale.
	# Keep the original renderer for a future stretched/sheared drawing.
	if not is_equal_approx(horizontal,vertical) or horizontal<=.00001:return 0.0
	if absf(transform.x.dot(transform.y))>horizontal*vertical*.00001:return 0.0
	return horizontal

func art_cache_covers(_bounds:Rect2,bake_scale:float)->bool:
	# Retained objects keep the same representation while the camera translates.
	# An offscreen low-resolution shortcut otherwise survives when the unchanged
	# object enters the viewport at the same inspection scale.
	return _stroke_raster_scale<=bake_scale

func _can_retain_geometry()->bool:
	# Admission requires identical coordinates in consecutive frames, so moving
	# intro geometry stays native while stable local shapes can be reused.
	# Atlas and inspection artists keep their original rendering path.
	return use_retained_geometry and not (use_native_object_nodes and (canvas_stream.active or native_draw_target != null)) and icon_kind=="" and is_instance_valid(game)
func _retained_fill(points:PackedVector2Array,tint:Color):
	var mesh=retained_geometry.fill(points,tint) if retain_fills and _can_retain_geometry() else null
	if mesh!=null:art_draw_mesh(mesh,null,Transform2D.IDENTITY,tint)
	else:art_draw_colored_polygon(points,tint)
func _retained_polyline(points:PackedVector2Array,tint:Color,width:float):
	var mesh=retained_geometry.closed_outline(points,tint,width) if retain_outlines and _can_retain_geometry() else null
	if mesh!=null:art_draw_mesh(mesh,null,Transform2D.IDENTITY,tint)
	else:art_draw_polyline(points,tint,width,true)
func art_polyline(points:PackedVector2Array,tint:Color,width:float):
	if native_draw_target!=null and native_draw_target.uses_scalable_body() and points.size()>3 and points[0].is_equal_approx(points[-1]):
		native_draw_target.submit_shape(&"scalable_polyline",[points,tint,width],native_command_transform)
		return
	var raster_scale=_stroke_raster_scale
	if raster_scale<=1.0:
		_retained_polyline(points,tint,width)
		return
	# Keep rigid outline vertices resident when only the actor/camera translates.
	# Width and AA remain in raster pixels; translation is applied by the GPU.
	var basis=_stroke_to_raster;basis.origin=Vector2.ZERO
	var mesh=retained_geometry.closed_outline(basis*points,tint,width*raster_scale) if use_local_outline_geometry and retain_outlines and _can_retain_geometry() else null
	if native_draw_target != null or (canvas_stream.active and use_native_object_nodes):
		# Keep world translation in the native node transform. Baking it into
		# every outline vertex invalidated otherwise unchanged shape draw lists.
		art_draw_set_transform_matrix(_stroke_from_raster*Transform2D(0,_stroke_to_raster.origin))
		_retained_polyline(basis*points,tint,width*raster_scale)
	else:
		art_draw_set_transform_matrix(_stroke_from_raster)
		if mesh!=null:art_draw_mesh(mesh,null,Transform2D(0,_stroke_to_raster.origin),tint)
		else:_retained_polyline(_stroke_to_raster*points,tint,width*raster_scale)
	art_draw_set_transform_matrix(_art_transform)

func art_arc(center:Vector2,radius:float,start:float,end:float,count:int,tint:Color,width:float):
	var points=PackedVector2Array()
	for index in range(count):
		var angle=lerpf(start,end,float(index)/float(count-1))
		points.append(center+Vector2(cos(angle),sin(angle))*radius)
	art_polyline(points,tint,width)

func art_line(start:Vector2,finish:Vector2,tint:Color,width:float):
	if native_draw_target!=null and native_draw_target.uses_scalable_body():
		native_draw_target.submit_shape(&"scalable_line",[start,finish,tint,width],native_command_transform)
		return
	var raster_scale=_stroke_raster_scale
	if raster_scale<=1.0:
		art_draw_line(start,finish,tint,width,true)
		return
	if native_draw_target != null:
		# Uniform raster scaling keeps AA at one screen pixel; native node
		# rotation and translation preserve the unchanged local line geometry.
		art_draw_set_transform_matrix(_art_transform.scaled_local(Vector2.ONE/raster_scale))
		art_draw_line(start*raster_scale,finish*raster_scale,tint,width*raster_scale,true)
	elif canvas_stream.active:
		var basis=_stroke_to_raster;basis.origin=Vector2.ZERO
		art_draw_set_transform_matrix(_stroke_from_raster*Transform2D(0,_stroke_to_raster.origin))
		art_draw_line(basis*start,basis*finish,tint,width*raster_scale,true)
	else:
		art_draw_set_transform_matrix(_stroke_from_raster)
		art_draw_line(_stroke_to_raster*start,_stroke_to_raster*finish,tint,width*raster_scale,true)
	art_draw_set_transform_matrix(_art_transform)

func poly(points: Array,c):
	var vertices=PackedVector2Array(points)
	var tint=col(c)
	_retained_fill(vertices,tint)
	vertices.append(vertices[0])
	art_polyline(vertices,tint,0.7)
func rounded_poly(points: Array,r: float,c):
	var key=[PackedVector2Array(points),r]
	if rounded_contours.has(key):poly(rounded_contours[key],c);return
	rounded_seen_current[key]=true
	var smooth=[]
	for i in range(points.size()):
		var vertex:Vector2=points[i]
		var prev:Vector2=points[(i+points.size()-1)%points.size()]
		var next:Vector2=points[(i+1)%points.size()]
		var a=vertex+(prev-vertex).normalized()*minf(r,vertex.distance_to(prev)*.3)
		var b=vertex+(next-vertex).normalized()*minf(r,vertex.distance_to(next)*.3)
		for k in range(6):
			var t=float(k)/5.0
			smooth.append((1-t)*(1-t)*a+2*(1-t)*t*vertex+t*t*b)
	if rounded_seen_previous.has(key):
		if rounded_contours.size()>=256:rounded_contours.erase(rounded_contours.keys()[0])
		rounded_contours[key]=smooth
	poly(smooth,c)
func line(a: Vector2,b: Vector2,c,width=1.0): art_line(a,b,col(c),width)
func _plate_clipped_shape(points:PackedVector2Array,fill:Color,border:Color,width:float):
	for polygon in Geometry2D.intersect_polygons(points,_plate_clip):
		_retained_fill(polygon,fill)
	# Clip original ceramic contours, never stroke a newly cut basin boundary.
	var outline=points.duplicate();outline.append(points[0])
	for segment in Geometry2D.intersect_polyline_with_polygon(outline,_plate_clip):
		art_polyline(segment,border,width)

func ellipse(p: Vector2,size: Vector2,c):
	if (canvas_stream.active or native_draw_target!=null) and _plate_transform==Transform2D.IDENTITY and _plate_clip.is_empty():
		var saved=art_local_begin(p)
		var local=_ellipse_vertices(Vector2.ZERO,size);var tint=col(c)
		if use_retained_ellipse_geometry and (native_draw_target!=null or use_native_object_nodes):
			var basis=_stroke_to_raster
			var uniform_basis=is_equal_approx(basis.x.length_squared(),basis.y.length_squared()) and is_zero_approx(basis.x.normalized().dot(basis.y.normalized()))
			# Rigid groups still merge their complete ordered geometry together.
			var rigid_group=native_draw_target!=null and native_draw_target._rigid_key_supported()
			if uniform_basis and not rigid_group:
				var scalable=ellipse_geometry.get_scalable_mesh(local,size,tint)
				if scalable!=null:
					if native_draw_target!=null:native_draw_target.submit_shape(&"retained_aa_mesh",[scalable],native_command_transform)
					else:_submit_native_world_shape(&"retained_aa_mesh",[scalable],canvas_stream.transform)
					art_local_end(saved)
					return
			var mesh=ellipse_geometry.get_mesh(local,size,tint,_stroke_to_raster,_stroke_raster_scale)
			if mesh!=null:
				art_draw_mesh(mesh,null)
				art_local_end(saved)
				return
		_retained_fill(local,tint);local.append(local[0]);art_polyline(local,tint,.7)
		art_local_end(saved);return
	var points=_ellipse_vertices(p,size)
	if _plate_transform!=Transform2D.IDENTITY:points=_plate_transform*points
	if not _plate_clip.is_empty():_plate_clipped_shape(points,col(c),col(c),.7);return
	var tint=col(c)
	_retained_fill(points,tint)
	points.append(points[0])
	art_polyline(points,tint,0.7)
func outlined_ellipse(p: Vector2,size: Vector2,c,edge,width=1.0):
	var points=_ellipse_vertices(p,size)
	if _plate_transform!=Transform2D.IDENTITY:points=_plate_transform*points
	if not _plate_clip.is_empty():_plate_clipped_shape(points,col(c),col(edge),width);return
	_retained_fill(points,col(c))
	points.append(points[0])
	# The explicit border already supplies the antialiased silhouette. A
	# second same-fill-color border underneath it was redundant draw work.
	art_polyline(points,col(edge),width)
func iso(x: float,z: float,h=0.0) -> Vector2:
	var ground:Vector2=origin+Vector2((x-z)*tile.x,(x+z)*tile.y)
	if h==0.0:return ground
	return ground-Vector2(0,h*ui_scale*zoom*(1.55 if is_instance_valid(game) and game.wall_detail else 1.0))
func screen_to_world(p:Vector2)->Vector2:
	var d=p-origin
	return Vector2((d.x/tile.x+d.y/tile.y)*.5,(d.y/tile.y-d.x/tile.x)*.5)
func screen_to_cell(p: Vector2) -> Vector2i:
	return Vector2i(screen_to_world(p).floor())

func render_bounds_visible(bounds:Rect2)->bool:
	# Standalone/atlas artists and transformed inspection sheets retain artwork.
	var view=_warmup_view if _warmup_view.has_area() else get_viewport_rect()
	var projected = bounds if _warmup_view.has_area() else Rect2(bounds.position+_presentation_offset,bounds.size)
	return not use_screen_culling or not is_instance_valid(game) or icon_kind!="" or _art_transform!=Transform2D(0,_presentation_offset) or RenderVisibility.visible(projected,view,6.0)
func render_view_rect()->Rect2:
	if _warmup_view.has_area():return _warmup_view
	var view=get_viewport_rect();view.position-=_presentation_offset;return view
func _render_anchor_visible(anchor:Vector2,extra:Vector2=Vector2.INF)->bool:
	# Wide guard includes shadows, tall heads, bubbles and tools. Include the
	# target so reaching foregrounds survive when the owner's feet are outside.
	var scale=ui_scale*zoom*(1.55 if is_instance_valid(game) and game.wall_detail else 1.0)
	var bounds=RenderVisibility.local_bounds(anchor,scale,Rect2(-128,-192,256,272))
	if extra.is_finite():bounds=bounds.merge(RenderVisibility.local_bounds(extra,scale,Rect2(-128,-192,256,272)))
	return render_bounds_visible(bounds)

# Transient draw/motion lookups: the model remains the owner of row data.
var _drawing_guest_rows:Variant=null
var _drawing_chair_cells:Variant=null
var _presentation_item_rows:Variant=null
var _drawing_sink_rows:Variant=null
var _drawing_stove_workers:Variant=null
var _drawing_stove_outputs:Variant=null
var _native_stove_heat_index:bool=not OS.has_feature("web")
var _drawing_dining_variants:Variant=null

func _begin_drawing_lookups()->void:
	_drawing_stove_workers=null
	var by_key:Dictionary={}
	var by_table:Dictionary={}
	var by_chair:Dictionary={}
	for guest in game.model.customers:
		_index_drawing_guest(by_key,"guest_%s"%guest.id,guest)
		_index_drawing_guest(by_table,int(guest.table_id),guest)
		_index_drawing_guest(by_chair,int(guest.chair_id),guest)
	_drawing_guest_rows={"key":by_key,"table":by_table,"chair":by_chair}
	_drawing_chair_cells={}
	_presentation_item_rows=_index_presentation_items(_drawing_chair_cells)

func _finish_drawing_lookups()->void:
	_drawing_stove_workers=null
	_drawing_stove_outputs=null
	_drawing_guest_rows=null
	_drawing_chair_cells=null
	_presentation_item_rows=null
	_drawing_sink_rows=null
	_drawing_dining_variants=null

# Called only for admitted furniture. Store immutable variant values, not groups.
func _drawing_furniture_variant(entry:Dictionary)->String:
	var explicit=str(entry.get("dining_variant",""))
	if explicit!="":return explicit
	if entry.kind not in ["table","chair","bench"]:return "oak_single"
	var groups=game.model.dining_sets
	var id=int(entry.id)
	# The empty layout and one-set starter do not allocate an index.
	if groups.is_empty():return "oak_single"
	if groups.size()==1:
		var only=groups[0]
		return _group_art_variant(only) if int(only.table_id)==id or int(only.seat_id)==id else "oak_single"
	if _drawing_dining_variants==null:
		_drawing_dining_variants={}
		for group in groups:
			var table_id=int(group.table_id);var seat_id=int(group.seat_id)
			var variant=_group_art_variant(group)
			if not _drawing_dining_variants.has(table_id):_drawing_dining_variants[table_id]=variant
			if not _drawing_dining_variants.has(seat_id):_drawing_dining_variants[seat_id]=variant
	return _drawing_dining_variants.get(id,"oak_single")

static func _group_art_variant(group:Dictionary)->String:
	var variant=str(group.get("variant","oak_single"))
	return "oak_single" if variant=="" else variant

func _index_presentation_items(chair_cells:Variant=null)->Dictionary:
	var by_id:Dictionary={}
	var rank:=0
	for entry in game.model.items:
		var id:=int(entry.id)
		if not by_id.has(id):by_id[id]=entry
		if chair_cells!=null and str(entry.kind) in ["chair","bench"]:
			var cell:=Vector2i(int(entry.x),int(entry.z))
			if not chair_cells.has(cell):chair_cells[cell]=rank
		rank+=1
	return by_id

static func _index_drawing_guest(index:Dictionary,key:Variant,guest:Dictionary)->void:
	if not index.has(key):index[key]=[]
	index[key].append(guest)

func _drawing_guests(index:String,key:Variant)->Array:
	return game.model.customers if _drawing_guest_rows==null else _drawing_guest_rows[index].get(key,[])

func _presentation_item(id:int)->Dictionary:
	return game.model.get_item(id) if _presentation_item_rows==null else _presentation_item_rows.get(id,{})

var playtest_draw_ms=0.0
func objects_hidden()->bool:
	return is_instance_valid(game) and "compact_ui" in game and game.compact_ui!=null and "shop_ui" in game.compact_ui and game.compact_ui.shop_ui!=null and game.compact_ui.shop_ui.objects_hidden()

func _draw_ground_rugs(render_items:Array):
	var rugs=render_items.filter(func(entry):return entry.kind=="rug")
	# Preserve the old rug-prefix tie order without changing entity sorting.
	rugs.sort_custom(func(a,b):return str(a.get("id",0))<str(b.get("id",0)))
	for entry in rugs:
		var offset=_meal_chair_offset(entry)
		var anchor=iso(entry.x+.5+offset.x,entry.z+.5+offset.y)
		if not _render_anchor_visible(anchor):continue
		opacity=.63 if bool(entry.get("preview",false)) else 1.0
		art_transform(anchor,0,Vector2.ONE*ui_scale*zoom*(1.55 if game.wall_detail else 1.0))
		var variant=_drawing_furniture_variant(entry)
		var callback=_paint_furniture_body.bind("item",entry,int(entry.rot),variant)
		var appearance=["furniture","item",entry,int(entry.rot),_dining_style(int(entry.id),variant),Vector2.ZERO]
		if not retain_native_local_object(callback,appearance,_art_transform):callback.call()
		art_transform(Vector2.ZERO)
		opacity=1.0

func _draw_staff_ground_rings(show_service:bool):
	if not show_service or not use_staff_ground_rings:return
	var scale_factor=ui_scale*zoom*(1.55 if game.wall_detail else 1.0)
	for index in range(mini(game.staff_states.size(),StaffGroundRing.MAX_RINGS)):
		var staff=game.staff_states[index]
		var position=_render_position("staff_%s"%index,staff.pos)
		var anchor=iso(position.x,position.y)
		if not _render_anchor_visible(anchor):continue
		_set_art_matrix(StaffGroundRing.placement(anchor+_presentation_offset,game.animation_time,scale_factor))
		var callback=StaffGroundRing.paint.bind(self)
		if not retain_native_local_object(callback,["staff-ground-ring",index],_art_transform):callback.call()
	art_transform(Vector2.ZERO)

# The artist and Decorate resolve the same physical layers, even before the next draw.
func append_furniture_layers(entities:Array,entry:Dictionary,meal_offset:Vector2):
	var item_depth=float(entry.x+entry.z)+1+meal_offset.x+meal_offset.y
	entities.append({"depth":-100 if entry.kind=="rug" else item_depth,"type":"item","entry":entry,"meal_offset":meal_offset})
	if entry.kind in ["chair","bench"]:
		var r=_chair_rotation(entry)
		entities.append({"depth":item_depth+(.38 if r in [0,3] else -.38),"type":"chair_back","entry":entry,"rot":r,"meal_offset":meal_offset})

func painter_order(entities:Array)->Array[int]:
	# Preserve the exact depth comparator and painter tie key, but calculate keys only once.
	var depths:=PackedFloat64Array()
	var keys:=PackedStringArray()
	var order:Array[int]=[]
	depths.resize(entities.size());keys.resize(entities.size());order.resize(entities.size())
	for i in entities.size():
		var entity:Dictionary=entities[i]
		depths[i]=float(entity.depth);keys[i]=str(entity.type)+str(entity.entry.get("id",0));order[i]=i
	order.sort_custom(func(a:int,b:int):
		var ad:float=depths[a];var bd:float=depths[b]
		return ad<bd if not is_equal_approx(ad,bd) else keys[a]<keys[b])
	return order

# Optional resources belong to the active candidate only.
var frame_library

func _frame_item(_entity:Dictionary)->bool:
	return false

func _frame_actor(_entity:Dictionary,_pose:Dictionary,_action:String,_moving:bool,_seated:bool,_payload:String,_progress:float,_reach:Vector2)->bool:
	return false

func _draw():
	if plain_water != null and is_instance_valid(game):plain_water.begin_frame(self)
	var playtest_started=Time.get_ticks_usec()
	ground_occlusion_start=-1;ground_occlusion_end=-1
	canvas_stream.begin(self,use_command_retention and use_retained_geometry and is_instance_valid(game) and icon_kind=="" and material==null and not use_parent_material and clip_children==CanvasItem.CLIP_CHILDREN_DISABLED)
	retained_geometry.begin_frame()
	rounded_seen_previous=rounded_seen_current;rounded_seen_current={}
	render_contacts.clear()
	if icon_kind!="":
		background_cache.hide()
		ui_scale=1; tile=Vector2(39,19.5); origin=Vector2.ZERO
		art_transform(Vector2(49,57),0,Vector2(.80,.80))
		if not preload("res://scripts/rendering/kitchen_hd.gd").icon(self,icon_kind,icon_rotation):
			item(icon_kind,Vector2.ZERO,icon_rotation,0)
		art_transform(Vector2.ZERO)
		return
	if not is_instance_valid(game):
		background_cache.hide();return
	var size=get_viewport_rect().size
	var show_service=not game.editing
	var show_objects=not objects_hidden()
	_begin_drawing_lookups()
	# Keep admission in landed coordinates, including the complete descent band.
	# Changing the admitted prefix while descending shifts painter-order slots
	# and rebuilds unchanged downstream art. Godot still culls retained nodes to
	# the actual viewport; this conservative band only stabilizes their admission.
	var stable_admission = use_retained_presentation and use_native_object_nodes and get_global_transform_with_canvas()==Transform2D.IDENTITY and self_modulate==Color.WHITE and modulate==Color.WHITE
	var preparing = use_retained_presentation and game.cafe_intro!=null and game.cafe_intro.preparing
	_warmup_view=Rect2(Vector2(0,-size.y*1.35),Vector2(size.x,size.y*2.35)) if stable_admission or preparing else Rect2()
	render_wall_attachments=game.build_tools.get_render_attachments() if game.build_tools!=null and game.build_tools.has_method("get_render_attachments") else game.model.wall_attachments
	var use_wall_manifest: bool = _use_desktop_wall_manifest and show_objects and use_native_object_nodes and not game.editing
	var wall_queries: WallQueries
	if use_wall_manifest:
		_refresh_installed_wall_manifest(game.model.built_walls, render_wall_attachments)
		wall_queries = _wall_manifest_queries
	elif show_objects:
		wall_queries = WallQueries.new(game.model.built_walls, render_wall_attachments)
	var openings:Array=wall_queries.apertures if wall_queries!=null else []
	update_projection()
	# Resolve input picking before switching to draw-local coordinates. A
	# projection refresh during drawing would apply the retained camera pan twice.
	var pointer=get_viewport().get_mouse_position()
	var hovered_parcel=hit_parcel(pointer) if game.editing and game.interaction!=null and not game.interaction._over_ui(pointer) else ""
	# Camera translation belongs to retained CanvasItem transforms. Keep world
	# geometry in the same coordinates while the input projection stays global.
	var gameplay_view = _warmup_view
	var camera_translation=pan_offset if stable_admission else Vector2.ZERO
	origin-=camera_translation
	if _warmup_view.has_area():_warmup_view.position-=camera_translation
	var gameplay_origin = origin
	# Prepare the complete landed scene behind the opaque loading cover, so
	# its meshes are allocated and uploaded before Welcome starts moving.
	var intro_offset=Vector2.ZERO
	if game.cafe_intro!=null and not game.cafe_intro.preparing:intro_offset=game.cafe_intro.render_offset(size)
	_presentation_offset=intro_offset+camera_translation if use_retained_presentation else Vector2.ZERO
	if not use_retained_presentation:origin+=intro_offset
	art_transform(Vector2.ZERO)
	var ground_view=Rect2(Vector2.ZERO,size).grow(3.0)
	ground_art.prepare(game.model)
	if not use_background_cache:background_cache.hide()
	var cached_background=false
	if use_background_cache:
		cached_background=background_cache.update(self,gameplay_origin,_presentation_offset) if use_retained_presentation else background_cache.update(self)
	if not cached_background:
		art_draw_set_transform_matrix(Transform2D.IDENTITY)
		art_draw_rect(Rect2(Vector2.ZERO,size),Color("c6d5ad"))
		art_transform(Vector2.ZERO)
		_grass(size)
		Neighborhood.draw_ground(self,_parking_owned())
		if use_batched_ground:ground_art.draw_pavement(self)
		else:_draw_legacy_pavement(ground_view)
		Neighborhood.draw_crossing(self,_parking_owned())
	Neighborhood.draw_props(self,_draw_bus_stop_people.bind(true,show_service),_draw_bus_stop_people.bind(false,show_service))
	road_traffic.draw(self)
	if use_batched_ground:ground_art.draw_floor(self)
	else:_draw_legacy_floor(ground_view)
	_parcel_ground(hovered_parcel)
	var interaction=game.interaction if "interaction" in game else null
	var preview=show_objects and interaction!=null and interaction.preview_active
	# A preview alone needs a private list for filtering and insertion.
	var render_items: Array = game.model.items if show_objects and not preview else []
	if preview:
		var moving_members=game.model.logical_members(int(interaction.drag_item_id)) if interaction.drag_active and int(interaction.drag_item_id)>=0 else []
		for actual in game.model.items:
			if int(actual.id) not in moving_members:render_items.append(actual)
	if preview and (int(interaction.drag_item_id)<0 or interaction.drag_active):
		for part in game.model.placement_parts(interaction.drag_kind,interaction.drag_cell.x,interaction.drag_cell.y,interaction.drag_rotation,interaction.drag_item_id):
			var entry=part.duplicate();entry["preview"]=true
			if int(entry.x)>=0 and int(entry.x)<game.model.MAX_WIDTH and int(entry.z)>=0 and int(entry.z)<game.model.MAX_DEPTH:render_items.append(entry)
	# Exterior mats are ground art. A player's own rug can cover them.
	for opening in openings:OpeningArt.entrance_mat(self,opening)
	_draw_ground_rugs(render_items)
	_draw_staff_ground_rings(show_service)
	if game.build_tools!=null:game.build_tools.draw_floor_preview(self)
	if show_objects and game.editing and game.selected_id>=0 and not ("interaction" in game and game.interaction!=null and game.interaction.drag_active):
		var selected=_presentation_item(game.selected_id)
		if not selected.is_empty():
			for member in game.model.logical_members(game.selected_id):
				var part=_presentation_item(member)
				for cell in game.model.furniture_cells(part):
					var x=float(cell.x);var z=float(cell.y)
					var corners=[iso(x+.04,z+.04),iso(x+.96,z+.04),iso(x+.96,z+.96),iso(x+.04,z+.96)]
					poly(corners,Color(.96,.92,.68,.38))
					for i in range(4):line(corners[i],corners[(i+1)%4],"90a072",1.2)
	for record in game.service_guests.values()+game.floor_tasks.messes.values():
		if not show_service:break
		_draw_floor_mess(record)
	if game.interaction!=null and game.interaction.get("manual_cleanup")!=null:game.interaction.manual_cleanup.draw(self)
	if canvas_stream.active and use_native_object_nodes:
		canvas_stream.cursor = maxi(canvas_stream.cursor, WORLD_FIRST_ORDER)
		ground_occlusion_start = canvas_stream.cursor
	for opening in openings:OpeningArt.threshold(self,opening)
	if preview and (int(interaction.drag_item_id)<0 or interaction.drag_active):
		var outline=Color(.34,.50,.28,.80) if interaction.drag_footprint_valid else Color(.62,.37,.29,.80)
		for part in game.model.placement_parts(interaction.drag_kind,interaction.drag_cell.x,interaction.drag_cell.y,interaction.drag_rotation,interaction.drag_item_id):
			for c in game.model.furniture_cells(part):
				var corners=[iso(c.x+.03,c.y+.03),iso(c.x+.97,c.y+.03),iso(c.x+.97,c.y+.97),iso(c.x+.03,c.y+.97)]
				var placement_fill:=Color("cad2b6") if interaction.drag_footprint_valid else Color("ddcbb6")
				if str(part.kind)=="rug":placement_fill.a=.24
				poly(corners,placement_fill)
				for i in range(4):line(corners[i],corners[(i+1)%4],outline,1.7)
	# Placement colors belong only to the dragged furnishing's own footprint.
	# Exterior rear foliage sits behind the cafe shell and its furnishings.
	_scenery_tree(Vector2(13.5,-.5),1.10)
	var street_trees=[]
	var scenery_trees=[]
	for tree in Neighborhood.TREES:
		var ground:Vector2=tree.ground
		if not _scenery_tree_visible_at(ground):continue
		var depth_entry={"depth":ground.x+ground.y,"type":"scenery_tree","entry":{"id":str(ground)},"tree_id":tree.id,"position":ground,"scale":tree.scale,"variant":tree.variant}
		if tree.occlusion=="street":street_trees.append(depth_entry)
		else:scenery_trees.append(depth_entry)
	_draw_street_people(show_service,street_trees)
	# All installed edges share the same local depth-sorted renderer.
	var entities=[]
	# Corner foliage shares the ground-depth order of props and people.
	entities.append({"depth":26.90,"type":"scenery_tree","entry":{"id":-1},"position":Vector2(14.95,11.95),"scale":.78,"variant":"oak"})
	entities.append_array(scenery_trees)
	if use_wall_manifest:
		entities.append_array(_wall_manifest_entries)
	else:
		for opening in openings:entities.append_array(OpeningArt.depth_entries(opening))
		for wall in game.model.built_wall_segments() if show_objects else []:
			for piece in OpeningArt.built_depth_entries(wall):entities.append(piece)
	if show_objects and game.build_tools!=null and game.build_tools.active() and not game.build_tools.paint_stroke.active and not game.build_tools.preview.is_empty():
		for piece in OpeningArt.built_depth_entries(game.build_tools.preview):
			piece["wall_preview"]=true;piece.depth+=.001;entities.append(piece)
	for entry in render_items:
		if entry.kind=="rug":continue
		var meal_offset=_meal_chair_offset(entry)
		if not _render_anchor_visible(iso(entry.x+.5+meal_offset.x,entry.z+.5+meal_offset.y)):continue
		append_furniture_layers(entities,entry,meal_offset)
	_append_people(entities,show_service)
	_paint_rows(entities,show_service,wall_queries)
	if ground_occlusion_start>=0 and canvas_stream.active and use_native_object_nodes:ground_occlusion_end=canvas_stream.cursor
	if game.editing and game.build_tools!=null:
		game.build_tools.draw_wall_selection(self)
		for opening in openings:
			if int(opening.id)==game.build_tools.opening_source_id:OpeningArt.selection_outline(self,opening)
	if show_objects and game.build_tools!=null:game.build_tools.paint_stroke.draw_walls(self)
	# Plot boards are editing affordances. Keep their ground anchors centered
	# inside the actual purchase boundary and readable over retained foliage.
	if game.editing and game.model.has_method("expansion_parcels"):
		for parcel in game.model.expansion_parcels():
				if not parcel.owned and parcel.visible:_parcel_sign(parcel)
	# Do not expose the presentation offset to resize anchoring or input projection.
	origin = gameplay_origin+camera_translation
	# Simulation, picking and visibility queries outside _draw use projected
	# screen coordinates. Restore the matching view after local-space painting.
	_warmup_view = gameplay_view
	_presentation_offset = intro_offset if use_retained_presentation else Vector2.ZERO
	art_transform(Vector2.ZERO)
	_finish_native_objects()
	canvas_stream.finish()
	character_pick_geometry.drawing(self)
	_finish_drawing_lookups()
	playtest_draw_ms=(Time.get_ticks_usec()-playtest_started)/1000.0

# Body and reach are independent painter passes. The resident artist
# supplies stable rows while the reference artist borrows none.
var _people_pool:Variant=null
var _people_count:=0
var _order_changed:=true
var _moved_slots:Array[int]=[]

# In a live cafe the array is a persistent roster. Keep the original traversal
# order (including split hands) as the tie breaker for ambiguous depths.
func _person_slot(entities:Array,row:Dictionary):
	if _people_pool==null:
		entities.append(row)
		return
	if _people_count==entities.size():
		entities.append(row)
		_order_changed=true
	elif not is_same(entities[_people_count],row):
		entities[_people_count]=row
		_order_changed=true
	_people_count+=1

func _add_person(entities:Array,key:String,entry:Dictionary,depth:float,anchor:Vector2,index:int,split:bool,overlay:bool):
	var identity=key+"/hand" if overlay else key
	var row:Dictionary={} if _people_pool==null else _people_pool.get(identity,{})
	if row.is_empty():
		row={"type":"guest" if index<0 else "staff","motion_key":key,"entry":entry,"depth":depth,"anchor":anchor}
		if overlay:row.reach_overlay=true
		else:row.hide_reach=split
		if index>=0:row.index=index
		if _people_pool!=null:_people_pool[identity]=row
	else:
		if not is_same(row.entry,entry):row.entry=entry
		if row.depth!=depth:
			row.depth=depth
			_moved_slots.append(_people_count)
		if row.anchor!=anchor:row.anchor=anchor
		if not overlay and row.hide_reach!=split:row.hide_reach=split
	if _people_pool!=null:
		row.seen=canvas_stream.frame_id
		var id=entry.get("id",0)
		if not row.has("tie_id") or not is_same(row.tie_id,id):
			row.tie_id=id
			row.tie_key=row.type+str(id)
			_order_changed=true
	_person_slot(entities,row)

func _append_people(entities:Array,show_service:bool):
	if basic_sink!=null:basic_sink.after_hand.clear()
	# Admission and painting share the same projection within this draw.
	for guest in game.model.customers:
		if not show_service:break
		if float(guest.x)<0 or float(guest.z)<0 or guest.phase in ["dirty","cleaning"]:continue
		var motion_key="guest_%s"%guest.id
		var render_pos=_render_position(motion_key,Vector2(float(guest.x),float(guest.z)))
		var anchor=iso(render_pos.x,render_pos.y)
		var body_depth=render_pos.x+render_pos.y+.15
		# A visible body needs a surface only for a split reach. A guest
		# outside the view can still reach in from a table or register.
		var inside:bool=_warmup_view.has_point(anchor)
		var dining:bool=guest.phase=="eating" and CheckoutArt.guest_action(guest,game.service_guests.get(int(guest.id),{}))=="eating"
		var split:=false
		var surface_depth:=0.0
		if dining or guest.phase=="paying" or not inside:
			var surface=_presentation_item(int(guest.table_id) if dining else int(guest.get("checkout_register_id",-1)))
			if not inside:
				var target=Vector2.INF if surface.is_empty() else iso(float(surface.x)+.5,float(surface.z)+.5)
				if not _render_anchor_visible(anchor,target):continue
			surface_depth=float(surface.get("x",-100)+surface.get("z",-100))+1.0
			split=(guest.phase=="paying" or dining) and not surface.is_empty() and body_depth<surface_depth
		_add_person(entities,motion_key,guest,body_depth,anchor,-1,split,false)
		if split:_add_person(entities,motion_key,guest,surface_depth+.02,anchor,-1,split,true)
	for i in range(game.staff_states.size()):
		if not show_service:break
		var staff=game.staff_states[i]
		var motion_key="staff_%s"%i
		var render_pos=_render_position(motion_key,staff.pos)
		var anchor=iso(render_pos.x,render_pos.y)
		var body_depth=render_pos.x+render_pos.y+.15
		if not _warmup_view.has_point(anchor):
			var contact=staff.get("art_target",staff.get("art_station",staff.pos))
			if not _render_anchor_visible(anchor,iso(contact.x,contact.y)):continue
		var staff_action=str(staff.get("art_action",""))
		var visual_action=_kitchen_visual_action(staff_action,true,str(staff.role))
		var interacting=visual_action in ["cooking","plating","preparing_drink","placing_plate","dropping_dishes","collecting_plate","collecting_drink","serving","collecting","wiping","washing","disposing_trash","taking_payment"]
		if not interacting:
			_add_person(entities,motion_key,staff,body_depth,anchor,i,false,false)
			continue
		var target=_presentation_item(int(staff.get("art_target_id",-1)))
		var target_depth=float(target.get("x",-100)+target.get("z",-100))+1.0
		var split=body_depth<target_depth
		_add_person(entities,motion_key,staff,body_depth,anchor,i,split,false)
		if split:
			# Torso remains behind the cabinet. Its reaching forearm and held
			# order are above the actual worktop, not painted underneath it.
			_add_person(entities,motion_key,staff,target_depth+.02,anchor,i,split,true)
			if game.model.service_kind(target.get("kind",""))=="beverage" and posmod(int(target.get("rot",0)),4) in [1,2]:
				# The worktop sits below the reaching hand; the tall rear-facing
				# espresso unit stays in front until the cup is withdrawn clear.
				if plain_water == null or not plain_water.owns(self,int(target.rot),int(target.id)) or plain_water.defer_face(int(target.id)):
					_person_slot(entities,{"depth":target_depth+.04,"type":"beverage_foreground","entry":target})
			if basic_sink!=null and visual_action=="dropping_dishes" and target.get("kind","")=="sink":
				if basic_sink.defer_side_drop(target,staff.destination-game.model.workface_cell(target)):
					_person_slot(entities,{"depth":target_depth+.04,"type":"sink_foreground","entry":target})

# The renderer owns the retained node. The base painter remains valid when
# thumbnails, capture modes or a different renderer don't have a resident.
func _reuse_diner(_row:Dictionary)->bool:
	return false

func _guest_symbol(row:Dictionary, moving:bool, pose:Dictionary, saved:Dictionary={}):
	var guest:Dictionary=row.entry
	var symbol="…" if str(guest.phase)=="ordering" else ""
	if game.has_method("_guest_bubble_symbol"):
		# Only seated ordering guests can be waiting on a previous table.
		var rows = _drawing_guests("table",int(guest.table_id)) if guest.phase=="ordering" and guest.get("seated",false) else null
		symbol=game._guest_bubble_symbol(guest,rows)
	var end_order:int=canvas_stream.cursor+GUEST_SYMBOL_ORDERS
	if not row.get("reach_overlay",false) and symbol!="":
		var anchor:Vector2
		if saved.has("bubble_anchor"):anchor=saved.bubble_anchor
		else:
			if pose.has("action"):
				pose=pose.duplicate()
				pose.erase("action")
			anchor=_character_bubble_anchor(int(guest.id),false,moving,pose)
			if not saved.is_empty():saved.bubble_anchor=anchor
		art_transform(row.anchor,0,Vector2.ONE*ui_scale*zoom*(1.55 if game.wall_detail else 1.0))
		_draw_world_bubble(anchor,symbol)
	if ground_occlusion_start>=0:canvas_stream.cursor=maxi(canvas_stream.cursor,end_order)


# A split hand is a second painter slot for the same person. Reuse only
# within this traversal. Keep the two deferred paints independently owned.
func _paint_rows(entities:Array,show_service:bool,wall_queries,slots:Variant=null):
	var hands:Dictionary={}
	var order=painter_order(entities) if slots==null else slots
	for slot in order:
		var e:Dictionary=entities[slot]
		if slots!=null:canvas_stream.cursor=e.order
		if e.type=="scenery_tree":
			_draw_depth_tree(e)
			continue
		if e.type=="opening_frame":
			OpeningArt.casing(self,e.entry,e.part,.65 if bool(e.entry.get("preview",false)) else 1.0,Color("c6e1ae") if bool(e.entry.get("preview",false)) else Color.WHITE);continue
		if e.type=="built_wall":
			var is_preview=bool(e.get("wall_preview",false))
			if not is_preview and game.build_tools!=null and game.build_tools.active() and game.build_tools.replacing and game.build_tools.preview_valid and WallGeometry.key_of(e.entry)==game.build_tools.selected_key and not game.build_tools.preview.is_empty():continue
			var tint=Color.WHITE
			if is_preview:
				tint=Color("eeb9a1") if not game.build_tools.preview_valid else (Color("efd095") if game.build_tools.preview_warning!="" else Color("c6e1ae"))
			_draw_wall_slice(e,.68 if is_preview else 1.0,tint,wall_queries);continue
		if e.type in ["item","chair_back","beverage_foreground","sink_foreground"]:
			var d=e.entry
			var meal_offset:Vector2=e.get("meal_offset",Vector2.ZERO)
			var p=iso(d.x+.5+meal_offset.x,d.z+.5+meal_offset.y)
			opacity=.63 if bool(d.get("preview",false)) else 1.0
			art_transform(p,0,Vector2.ONE*ui_scale*zoom*(1.55 if game.wall_detail else 1.0))
			if frame_library != null and _frame_item(e):
				art_transform(Vector2.ZERO)
				opacity=1.0
				continue
			var art_kind=game.model.furniture_art_kind(d.kind)
			var static_body = (art_kind in ["table", "chair", "bench", "plant", "lamp", "bookshelf", "divider", "rug"] or (use_retained_register and d.kind=="register")) and e.type in ["item", "chair_back"]
			if static_body:
				_present_static_furniture(e.type, d, int(e.get("rot", 0)), art_kind)
			else:
				_paint_furniture_body(e.type,d,int(e.get("rot",0)),str(d.get("dining_variant","")),art_kind)
			if d.kind=="table" and show_service: _meal(d.id)
			if d.kind=="sink" and e.type=="item":
				if show_service:_sink_dishes(d.id)
				if basic_sink!=null and not basic_sink.after_hand.has(int(d.id)):basic_sink.draw(self,Vector2.ZERO,int(d.rot),1)
			if d.kind=="counter" and show_service: _station_payloads(d.id,d.kind,int(d.rot))
			art_transform(Vector2.ZERO)
			opacity=1.0
		else:
			var d=e.entry
			if frame_library!=null and e.type=="guest" and blink_service==null and _reuse_diner(e):continue
			var key: String=e.motion_key
			var p: Vector2=e.anchor
			if e.get("reach_overlay",false):
				var hand=hands.get(key)
				if hand!=null and is_same(hand.entry,d) and hand.anchor==p:
					_set_art_matrix(hand.transform)
					_submit_person(e,hand.pose,hand.moving,hand.seated,hand.action,hand.progress,hand.reach,hand.direction,hand.payload)
					continue
			var cached=_staff_samples.get(key) if frame_library!=null and e.type=="staff" and not e.get("reach_overlay",false) else null
			if cached!=null and not is_same(cached[0],d):cached=null
			var pose=cached[1] if cached!=null else motion.render_sample(key)
			if cached!=null:_staff_samples.erase(key)
			var moving=pose.blend>.02
			var seat_mix=float(seat_blends.get(int(d.get("id",-1)),1.0 if bool(d.get("seated",false)) else 0.0)) if e.type=="guest" else 0.0
			pose["seat_mix"]=seat_mix
			pose["dismounting"]=e.type=="guest" and bool(d.get("dismounting",false)) and seat_mix>.01
			var direction=Vector2.ZERO
			var table:Dictionary={}
			var seated=e.type=="guest" and (bool(d.get("seated",false)) or seat_mix>.01)
			if e.type=="guest":
				direction=d.get("heading",Vector2.ZERO)
				if seated and not bool(d.get("dismounting",false)):
					table=_presentation_item(int(d.table_id))
					direction=Vector2(float(table.x)+.5,float(table.z)+.5)-Vector2(float(d.x),float(d.z))
			else:direction=cached[2] if cached!=null else _staff_visual_heading(d,pose)
			if e.type=="guest" and moving and not seated and str(d.phase) not in ["checkout_wait","paying"]:direction=pose.heading
			var face:=_place_actor(d,pose,p,direction,character_facings.get(key))
			if e.type=="staff":
				var held:Vector2=carry_hand_offsets.get(key,Vector2(17*face,-23))
				pose["carry_hand"]=Vector2(held.x*face,held.y)
				# Only the stove pose consumes heat and the recipe clock.
				if d.get("art_action")=="cooking":
					pose["cooking_strength"]=0.0 if _cooking_reduced_motion() or _stove_heat_state(int(d.get("station_id",-1))).is_empty() else cooking_motion_strength
					pose["cooking_elapsed"]=float(d.get("job_elapsed",0.0))
					var cooking_progress=float(d.get("art_phase",0.0))
					pose["cooking_remaining"]=float(pose.cooking_elapsed)*(1.0-cooking_progress)/cooking_progress if cooking_progress>.000001 else -1.0
			pose["hide_reach"]=bool(e.get("hide_reach",false))
			pose["reach_overlay"]=bool(e.get("reach_overlay",false))
			var record=game.service_guests.get(int(d.id),{}) if e.type=="guest" else null
			var action=str(d.get("art_action","idle")) if e.type=="staff" else CheckoutArt.guest_action(d,record)
			var progress=float(d.get("art_phase",0.0)) if e.type=="staff" else clampf(float(d.get("elapsed",0.0))/maxf(.01,float(d.get("duration",1.0))),0.0,1.0)
			if e.type=="guest" and d.phase=="paying":progress=CheckoutArt.guest_progress(game,d)
			if (e.type=="guest" and d.phase in ["checkout_wait","paying"]) or action=="taking_payment":moving=false
			var payload=str(d.get("art_payload","none"))
			if plain_water != null and e.type=="staff" and payload=="drink":
				var water_order:Dictionary=game.service_guests.get(int(d.get("job_guest_id",-1)),{})
				if (water_order.get("drink_owner")=="staff" and water_order.get("token")==d.get("job_token")
					and water_order.get("drink_staff_index")==e.index and plain_water.serves(self,water_order)):
					pose["plain_water"]=true
			if e.type=="guest":
				if _drink_in_hand(d,record):
					payload="drink"
					if plain_water != null and plain_water.serves(self,record):pose["plain_water"]=true
			var reach=Vector2(18,-28)
			var target=d.get("art_target",d.get("art_station",Vector2.ZERO)) if e.type=="staff" else Vector2.ZERO
			if e.type=="guest" and d.phase=="paying":
				var register=_presentation_item(int(d.get("checkout_register_id",-1)))
				if not register.is_empty():target=Vector2(register.x+.5,register.z+.5)
			elif seated and not bool(d.get("dismounting",false)):
				target=Vector2(table.x+.5,table.z+.5)
			if target!=Vector2.ZERO:
				var unit_scale=ui_scale*zoom*(1.55 if game.wall_detail else 1.0)
				var ground=(iso(target.x,target.y)-p)/unit_scale
				var target_item=_presentation_item(int(d.get("art_target_id",-1))) if e.type=="staff" else (_presentation_item(int(d.get("checkout_register_id",-1))) if d.phase=="paying" else table)
				var kind=game.model.service_kind(target_item.get("kind","table"))
				pose["local_trash_disposal"]=e.type=="staff" and action=="disposing_trash" and target_item.is_empty() and int(d.get("art_target_id",0))==-3000000-int(e.index)
				var drink_job="drink" in str(d.get("art_service_kind","")) or str(d.get("art_service_kind",""))=="brew" or action in ["collecting_drink","preparing_drink","drinking"]
				var surface=FurnitureArt.KitchenGeometry.surface(Vector2.ZERO,31) if kind in ["counter","sink"] else Vector2(0,-31)
				if kind=="table":
					surface=_table_surface_point(int(target_item.get("id",-1)),drink_job)
					if action=="wiping":
						# The compact arm aims toward the top and meets its near edge;
						# the character painter owns the fixed-length contact stroke.
						surface=Vector2(0,-DiningPlacement.TABLE_HEIGHT-1.0)
				elif kind=="sink" and action=="washing":
					var wash=_sink_wash_state(int(target_item.id))
					if not wash.is_empty():
						var wash_geometry=SinkWashArt.geometry(int(target_item.rot),float(wash.seconds),int(wash.count),basic_sink!=null)
						surface=wash_geometry.center
						var axes:Transform2D=wash_geometry.basis
						pose["washing_basis"]=Transform2D(Vector2(axes.x.x*face,axes.x.y),Vector2(axes.y.x*face,axes.y.y),Vector2.ZERO)
						pose["washing_seconds"]=float(wash.seconds)
						var ref=SinkWashArt.geometry(int(target_item.rot),1.0,int(wash.count),basic_sink!=null);var ref_axes:Transform2D=ref.basis
						pose["washing_grip_reference"]={"center":(ground+ref.center)*Vector2(face,1),"basis":Transform2D(ref_axes.x*Vector2(face,1),ref_axes.y*Vector2(face,1),Vector2.ZERO)}
				elif kind=="sink" and action=="dropping_dishes":
					var drop=_sink_drop_geometry(d,int(e.index))
					pose["sink_drop_center"]=(ground+drop.center)*Vector2(face,1)
				elif kind=="register":surface=CheckoutArt.contact_surface(int(target_item.get("rot",0)),e.type=="staff")
				elif kind=="bin":surface=Vector2(0,-25)
				elif kind=="beverage":
					surface=_drink_surface_point(int(target_item.get("rot",0)),int(target_item.id))
					if plain_water!=null and e.type=="staff" and int(target_item.rot) in [0,3] and plain_water.owns(self,int(target_item.rot),int(target_item.id)):
						pose["water_tray"]=true
					if action=="collecting_drink":
						pose["drink_pickup"]=CafeModel.DRINK_PICKUP_PHASE
						if plain_water!=null and e.type=="staff" and posmod(int(target_item.get("rot",-1)),4)==2:
							var take:Dictionary=plain_water.collect_t2(self,int(target_item.id),d,int(e.index))
							if not take.is_empty():pose["signed_t2_take"]=take
					if plain_water!=null and e.type=="staff" and action=="preparing_drink" and int(target_item.get("rot",-1)) in [0,3]:
						var press:Dictionary=plain_water.press_opaque(int(target_item.rot),self,int(target_item.id),d,int(e.index))
						if not press.is_empty():
							press["pad"]=(ground+press.pad)*Vector2(face,1)
							pose["signed_water_press"]=press
				elif kind=="stove":
					surface=FurnitureArt.stove_food_surface(int(target_item.get("rot",0)))
					if action=="collecting_plate":
						var rotation=int(target_item.rot)
						pose["pickup_grip"]=(ground+FurnitureArt.KitchenGeometry.surface(Vector2(0,.27),34,rotation))*Vector2(face,1)
						pose["pickup_plate"]=(ground+_stove_plate_point(rotation))*Vector2(face,1)
					if action=="cooking":
						surface=FurnitureArt.stove_handle_points(int(target_item.get("rot",0)))[1]+_stove_vessel_motion(int(target_item.get("id",-1))).pot
						pose["cooking_grip"]=true
				var anchor=Vector2(2,-2) if drink_job else Vector2(4,0 if payload=="dishes" or action in ["collecting","washing"] else -2)
				if action=="cooking":anchor=Vector2.ZERO
				elif pose.has("drink_pickup"):anchor=DirectionalCharacter.DRINK_HAND_TO_CUP
				elif action=="eating":anchor=Vector2.ZERO
				elif action in ["wiping","paying","taking_payment","washing"]:anchor=Vector2.ZERO
				elif payload=="trash" or action=="disposing_trash":anchor=Vector2(3,-3)
				if action in ["picking_litter","sweeping","mopping"]:surface=Vector2.ZERO;anchor=Vector2(3,-3)
				var contact=ground+surface
				reach=Vector2(contact.x*face,contact.y)-anchor
			if e.get("hide_reach",false):
				# Both planes use one completed solution, including cooking
				# weight. Never apply that displacement again to the overlay.
				if frame_library!=null and action!="walking" and not d.has("art_species"):
					var legs:=DirectionalCharacter.solve_legs(pose,moving,pose.phase,pose.view_back,false,e.type=="staff",action)
					legs.make_read_only()
					pose["split_legs"]=legs
				var split:Dictionary={}
				split.entry=d
				split.anchor=p
				split.transform=_art_transform
				split.pose=pose.duplicate()
				split.pose.hide_reach=false
				split.pose.reach_overlay=true
				split.moving=moving
				split.seated=seated
				split.action=action
				split.progress=progress
				split.reach=reach
				split.direction=direction
				split.payload=payload
				hands[key]=split
			_submit_person(e,pose,moving,seated,action,progress,reach,direction,payload)

func _submit_person(e:Dictionary,pose:Dictionary,moving:bool,seated:bool,action:String,progress:float,reach:Vector2,direction:Vector2,payload:String):
	var d:Dictionary=e.entry
	var p:Vector2=e.anchor
	_native_indoor_guest_call=e.type=="guest"
	_native_indoor_sweep_call=e.type=="staff" and action=="sweeping"
	var baked = blink_service!=null and blink_service.draw(self,e,action,progress,direction,seated)
	if not baked and (frame_library == null or not _frame_actor(e,pose,action,moving,seated,payload,progress,reach)):
		# Hand off the private sample once. Only visible guest symbols
		# need a second view without the walking lift accent.
		if moving and ((e.type=="staff" and action!="blocked") or (e.type=="guest" and not seated and action=="walking" and payload=="none")):
			_submission_pose=pose
		character(Vector2.ZERO,int(e.get("index",d.get("id",1))),e.type=="staff",moving,seated,action,progress,reach,direction,payload,str(d.get("art_tool","none")),pose,str(d.get("art_role",d.get("role","chef"))))
		_submission_pose=null
	_native_indoor_guest_call=false
	_native_indoor_sweep_call=false
	if e.type=="staff" and not bool(d.get("on_duty",true)):
		ellipse(Vector2(0,-80),Vector2(5.5,5.5),"f1eddc")
		line(Vector2(-1.7,-82.5),Vector2(-1.7,-77.5),"819071",1.4);line(Vector2(1.7,-82.5),Vector2(1.7,-77.5),"819071",1.4)
	if e.type=="guest":_guest_symbol(e,moving,pose)
	elif not e.get("reach_overlay",false) and action=="blocked":
		var anchor=_character_bubble_anchor(int(e.index),true,moving,pose,str(d.get("art_role",d.get("role","chef"))))
		art_transform(p,0,Vector2.ONE*ui_scale*zoom*(1.55 if game.wall_detail else 1.0))
		_draw_world_bubble(anchor,"!")
	art_transform(Vector2.ZERO)

func _refresh_installed_wall_manifest(walls: Array, attachments: Array) -> void:
	# Direct edits may mutate an existing Array/Dictionary; own exact snapshots.
	if _wall_manifest_queries != null and walls == _wall_manifest_walls and attachments == _wall_manifest_attachments:
		return
	_wall_manifest_walls = walls.duplicate(true)
	_wall_manifest_attachments = attachments.duplicate(true)
	_wall_manifest_queries = WallQueries.new(_wall_manifest_walls, _wall_manifest_attachments)
	_wall_manifest_entries = []
	for opening in _wall_manifest_queries.apertures:
		_wall_manifest_entries.append_array(OpeningArt.depth_entries(opening))
	for wall in _wall_manifest_walls:
		_wall_manifest_entries.append_array(OpeningArt.built_depth_entries(wall))

func _draw_wall_slice(piece:Dictionary,alpha:float,tint:Color,wall_queries=null):
	# Keep each depth slice in its original painter slot. Reuse the existing
	# native draw-list owner instead of rebuilding unchanged wall polygons.
	# Each draw's existing preparation owns the exact geometry dependency
	# values, including neighboring end/corner cuts and draft openings. Keep
	# neither whole-model copies nor a persistent layout cache in every slice.
	var preparation=OpeningArt.built_preparation(self,piece,render_wall_attachments,wall_queries)
	var shape=["wall-slice",piece.wall_t0,piece.wall_t1,piece.wall_end,
		preparation,alpha,tint,origin]
	# The retained callback owns derived geometry only, never model/draft arrays.
	var prepared_piece={"wall_t0":piece.wall_t0,"wall_t1":piece.wall_t1,"wall_end":piece.wall_end,"wall_preparation":preparation}
	var callback=_paint_wall_slice.bind(prepared_piece,alpha,tint,origin)
	if not retain_native_local_object(callback,shape,_art_transform):
		OpeningArt.draw_built_piece(self,piece,render_wall_attachments,alpha,tint)

func _paint_wall_slice(piece:Dictionary,alpha:float,tint:Color,draw_origin:Vector2):
	# Preserve the exact projected vertices. Only the existing presentation
	# transform moves to the retained parent; do not change float arithmetic.
	var previous_origin=origin
	origin=draw_origin
	if not OpeningArt.try_native_solid_slice(self,piece,alpha,tint):
		OpeningArt.draw_built_piece(self,piece,[],alpha,tint)
	origin=previous_origin

func _draw_legacy_pavement(ground_view: Rect2):
	var rows=Neighborhood.visible_pavement_rows(self)
	for z in range(maxi(rows.x,ExteriorExtent.PAVEMENT_Z_MIN),mini(rows.y,ExteriorExtent.PAVEMENT_Z_MAX)):
		for x in [PAVEMENT_EDGE, PAVEMENT_EDGE+PAVEMENT_ROW_WIDTH, PAVEMENT_EDGE+PAVEMENT_ROW_WIDTH*2]:
			if not _ground_cell_visible(x,z,ground_view):continue
			poly([iso(x,z),iso(x+PAVEMENT_ROW_WIDTH,z),iso(x+PAVEMENT_ROW_WIDTH,z+1),iso(x,z+1)],"d7dcc2" if z%2 else "dfe0c8")
			line(iso(x,z),iso(x+PAVEMENT_ROW_WIDTH,z),"c7cbae",.7)
			line(iso(x,z),iso(x,z+1),"c7cbae",.7)
func _draw_legacy_floor(ground_view: Rect2):
	for z in range(game.model.MAX_DEPTH):
		for x in range(game.model.MAX_WIDTH):
			if not _ground_cell_visible(x,z,ground_view):continue
			if game.model.has_method("is_floor_owned") and not game.model.is_floor_owned(Vector2i(x,z)):continue
			var style=game.model.floor_style_at(Vector2i(x,z))
			if style=="":continue
			var palette=ground_art.floor_palette(style)
			poly([iso(x,z),iso(x+1,z),iso(x+1,z+1),iso(x,z+1)],palette[posmod(x+z,2)])
			line(iso(x,z),iso(x+1,z),ground_art.floor_line(style),.65)
			line(iso(x,z),iso(x,z+1),ground_art.floor_line(style),.65)
			if style=="warm_oak" and (x*7+z*13)%11==0:
				line(iso(x+.3,z+.4),iso(x+.56,z+.4),Color(.69,.56,.35,.13),.6)
func _grass(size: Vector2):
	prepare_grass(size)
	# Match the floor transform: a tuft stays on the same piece of land while
	# panning, zooming and resizing. Road, pavement and finishes cover it later.
	art_transform(origin,0,Vector2.ONE*(tile.x/39.0))
	if use_grass_mesh:
		art_draw_mesh(grass_mesh,null)
	else:
		art_draw_multiline(_grass_left,col(Color(.44,.57,.30,.33)),.75,true)
		art_draw_multiline(_grass_right,col(Color(.53,.64,.37,.30)),.70,true)
	art_transform(Vector2.ZERO)

func prepare_grass(_size: Vector2):
	if _grass_left.is_empty():
		# One finite field around the entire 18x18 map, with broad camera margins.
		# Integer hashes supply stable gaps, offset, height and occasional paired
		# tufts without RNG state, per-frame arrays, or physical/collision nodes.
		for z in range(ExteriorExtent.GRASS_MIN,ExteriorExtent.GRASS_MAX):
			for x in range(ExteriorExtent.GRASS_MIN,ExteriorExtent.GRASS_MAX):
				# Leave the fixed street/pavement strip and its AA edge clear.
				if x>=-6 and x<0:continue
				var seed=posmod((x*73856093) ^ (z*19349663) ^ 41717,104729)
				if seed%11!=0:continue
				var p=GroundArt.point(x+.20+float(seed%97)/162.0,z+.20+float((seed/97)%89)/149.0)
				var height=3.2+float(seed%29)*.065
				var spread=.80+float(seed%17)*.03
				var form=posmod(seed/11,3)
				if form==0:
					# Quiet three-blade fan.
					_grass_left.append(p);_grass_left.append(p+Vector2(-2.3*spread,-height*.80))
					_grass_left.append(p+Vector2(.35,0));_grass_left.append(p+Vector2(.10,-height))
					_grass_right.append(p);_grass_right.append(p+Vector2(2.4*spread,-height*.70))
				elif form==1:
					# A looser upright clump, with staggered roots and leaning tips.
					for j in range(4):
						var root=p+Vector2(j*.75,0)
						_grass_left.append(root);_grass_left.append(root+Vector2(-.9+j*.65,-height*(.65+j*.13)))
				else:
					# A low wind-swept pair; open space separates the two leaves.
					_grass_left.append(p);_grass_left.append(p+Vector2(-3.8*spread,-height*.36))
					_grass_right.append(p+Vector2(1.8,0));_grass_right.append(p+Vector2(5.2*spread,-height*.51))
				if seed%3==0:
					var nearby=p+Vector2(4.3*spread,1.2-float(seed%5)*.35)
					_grass_left.append(nearby);_grass_left.append(nearby+Vector2(-1.6*spread,-height*.60))
					_grass_right.append(nearby);_grass_right.append(nearby+Vector2(1.7*spread,-height*.55))
	# Geometry and feather widths live in world space. Camera changes only the
	# draw transform; the mesh rebuilds solely for an explicit opacity change.
	if use_grass_mesh and (grass_mesh==null or _grass_opacity!=opacity):
		# Retained tapered blades reuse the existing deterministic anchors. The
		# wider accents are confined outside the full buildable and walkway reserves.
		grass_mesh=ExteriorGrassArt.make_mesh(_grass_left,_grass_right,opacity)
		_grass_opacity=opacity
		grass_mesh_rebuilds+=1
func hit_wall(screen:Vector2)->Dictionary:
	if objects_hidden():return {}
	update_projection()
	var walls=game.model.built_wall_segments()
	walls.sort_custom(func(a,b):return int(a.x+a.z)>int(b.x+b.z))
	for wall in walls:
		var ends=WallGeometry.endpoints(wall)
		var normal=WallGeometry.visual_front(wall)
		var a:Vector2=ends[0]+normal;var b:Vector2=ends[1]+normal
		var height=float(WallGeometry.HEIGHT_PIXELS[wall.height])
		var polygon=PackedVector2Array([iso(a.x,a.y),iso(b.x,b.y),iso(b.x,b.y,height),iso(a.x,a.y,height)])
		if Geometry2D.is_point_in_polygon(screen,polygon):return wall
	return {}

func _scenery_tree_visible_at(world:Vector2)->bool:
	# Render-only scenery. Sale signs need clear ground while their plots are
	# shown in Decorate; leaving that view restores trees on unowned land.
	var cell=Vector2i(floori(world.x),floori(world.y))
	if game.model.is_floor_owned(cell):return false
	if not game.editing:return true
	var parcel=game.model.parcel_at(cell)
	return parcel.is_empty() or not parcel.visible
func _scenery_tree(world:Vector2,scale:float):
	if _scenery_tree_visible_at(world):_tree(iso(world.x,world.y),scale)
func _tree(p: Vector2,s: float):
	# Stable authored variants use the existing tree identities (source scales).
	# The rear tree is mirrored; the corner sapling is slightly narrower. These
	# value-only transforms preserve ground anchors and add no draw calls.
	var horizontal_scale := -1.0 if is_equal_approx(s,.86) else (.92 if is_equal_approx(s,.78) else 1.0)
	s*=ui_scale*zoom*(1.55 if is_instance_valid(game) and game.wall_detail else 1.0)
	var crown_bounds=RenderVisibility.local_bounds(p,s,Rect2(-58,-145,116,152))
	var shadow_bounds=Rect2(p+Vector2(2,0)-Vector2(35,11)*s,Vector2(70,22)*s)
	if not render_bounds_visible(crown_bounds.merge(shadow_bounds)):return
	# Its old two-pixel shadow offset is screen-relative, so keep it live.
	ellipse(p+Vector2(2,0),Vector2(35,11)*s,Color(.45,.57,.32,.12))
	if use_cached_moving_art and is_equal_approx(opacity,1.0) and moving_atlas.is_ready():
		var rect:Rect2=moving_atlas.rectangles["tree"]
		var stretch:=Vector2(s*horizontal_scale,s)
		var destination:=Rect2(p+rect.position*stretch,rect.size*stretch)
		# Godot flips negative widths in place; it does not move their origin.
		# Supply the mirrored left edge while retaining the negative flip flag.
		if destination.size.x<0:destination.position.x+=destination.size.x
		if absf(s)<=MovingAtlas.BAKE_SCALE or not destination.abs().intersects(get_viewport_rect()):
			art_draw_texture_rect_region(moving_atlas.texture,destination,moving_atlas.regions["tree"])
			return
	_tree_crown_legacy(p,s,horizontal_scale)
func _tree_crown_legacy(p:Vector2,s:float,horizontal_scale:float=1.0):
	if absf(s)<.5 and native_draw_target==null and not (canvas_stream.active and use_native_object_nodes):
		if overview_oak_triangles.is_empty():
			for layer in exterior_tree_art.layers:overview_oak_triangles.append(PolygonTriangulation.indices(layer[1]))
		var transform=Transform2D(Vector2(s*horizontal_scale,0),Vector2(0,s),p)
		for index in exterior_tree_art.layers.size():
			var layer=exterior_tree_art.layers[index]
			var vertices=transform*layer[1];var tint=col(layer[0]);var indices=overview_oak_triangles[index]
			var target=get_canvas_item() if not canvas_stream.active else canvas_stream.command(["overview-oak",indices,vertices,tint])
			if target.is_valid():RenderingServer.canvas_item_add_triangle_array(target,indices,vertices,PackedColorArray([tint]))
			vertices.append(vertices[0]);art_polyline(vertices,tint,.7)
		return
	# Both the cached atlas and fallback share the same authored tree contours.
	exterior_tree_art.draw_tree(self,p,s,horizontal_scale)
func _parcel_ground(hovered:String):
	if not game.editing or not game.model.has_method("expansion_parcels"):return
	for parcel in game.model.expansion_parcels():
		if parcel.owned or not parcel.visible:continue
		var x=float(parcel.x);var z=float(parcel.z);var w=float(parcel.w);var h=float(parcel.h)
		var corners=[iso(x+.07,z+.07),iso(x+w-.07,z+.07),iso(x+w-.07,z+h-.07),iso(x+.07,z+h-.07)]
		poly(corners,("dce1bd" if parcel.unlocked else "d5d7bd") if str(parcel.id)==hovered else "cdd6b5")
		if str(parcel.id)==hovered:
			for i in range(4):line(corners[i],corners[(i+1)%4],"788f62",2.0*ui_scale)
		for i in range(4):
			var a=corners[i];var b=corners[(i+1)%4]
			var pieces=maxi(2,int(a.distance_to(b)/9))
			for j in range(pieces):
				if j%2==0:line(a.lerp(b,float(j)/pieces),a.lerp(b,float(j+1)/pieces),"8ea57c",1.1)
		for xx in range(int(x)+1,int(x+w)):line(iso(xx,z+.08),iso(xx,z+h-.08),Color(.57,.66,.46,.25),.7)
		for zz in range(int(z)+1,int(z+h)):line(iso(x+.08,zz),iso(x+w-.08,zz),Color(.57,.66,.46,.25),.7)
func _parcel_sign_point(parcel:Dictionary)->Vector2:
	# Every sign stays centered. Scenery on visible sale plots is hidden
	# temporarily by _scenery_tree_visible_at; hit testing shares this anchor.
	return iso(float(parcel.x)+float(parcel.w)*.5,float(parcel.z)+float(parcel.h)*.5)

func _parcel_sign(parcel):
	var center=_parcel_sign_point(parcel)
	var unit=ui_scale*zoom*(1.55 if game.wall_detail else 1.0)
	art_transform(center,0,Vector2.ONE*unit)
	ellipse(Vector2(0,1),Vector2(13,4),Color(.32,.42,.24,.13))
	line(Vector2(0,0),Vector2(0,-29),"a2885d",4)
	rounded_poly([Vector2(-44,-57),Vector2(44,-57),Vector2(44,-19),Vector2(-44,-19)],3,"dfc795" if parcel.unlocked else "d4c6a7")
	line(Vector2(-41,-54),Vector2(41,-54),"ecdbb2",1)
	var font=game.ArtFont
	art_draw_string(font,Vector2(-34,-39),"FOR SALE",HORIZONTAL_ALIGNMENT_CENTER,68,12,Color("617452"))
	art_draw_string(font,Vector2(-38,-25),preload("res://scripts/gameplay/cafe_money.gd").amount(int(parcel.cost)),HORIZONTAL_ALIGNMENT_CENTER,76,13,Color("796746"))
	if not parcel.unlocked:
		# Small geometry-only lock, avoiding emoji/font fallback or extra words.
		poly([Vector2(32,-43),Vector2(39,-43),Vector2(39,-37),Vector2(32,-37)],"8b876b")
		line(Vector2(33,-43),Vector2(33,-46),"8b876b",1.4);line(Vector2(33,-46),Vector2(38,-46),"8b876b",1.4);line(Vector2(38,-46),Vector2(38,-43),"8b876b",1.4)
	art_transform(Vector2.ZERO)
func hit_parcel(screen:Vector2) -> String:
	if not is_instance_valid(game) or not game.editing or not game.model.has_method("expansion_parcels"):return ""
	update_projection()
	var unit=ui_scale*zoom*(1.55 if game.wall_detail else 1.0)
	var parcels=game.model.expansion_parcels();parcels.reverse()
	for parcel in parcels:
		if parcel.owned or not parcel.visible:continue
		var center=_parcel_sign_point(parcel)
		if Rect2(center+Vector2(-46,-59)*unit,Vector2(92,43)*unit).has_point(screen):return str(parcel.id)
	var parcel=game.model.parcel_at(screen_to_cell(screen))
	return str(parcel.id) if not parcel.is_empty() and not parcel.owned and parcel.visible else ""

func prism(p: Vector2,w: float,d: float,h: float,top,left,right):
	d=w*.5 # Same 2:1 projection as floor and wall edges.
	var a=p+Vector2(-w/2,-d/2);var b=p+Vector2(w/2,-d/2);var c=p+Vector2(w/2,d/2);var e=p+Vector2(-w/2,d/2)
	# Isometric local diamonds, independently shaded with pastel fills.
	a=p+Vector2(0,-d);b=p+Vector2(w,0);c=p+Vector2(0,d);e=p+Vector2(-w,0)
	rounded_poly([e,c,c-Vector2(0,h),e-Vector2(0,h)],1.8,left)
	rounded_poly([c,b,b-Vector2(0,h),c-Vector2(0,h)],1.8,right)
	rounded_poly([a-Vector2(0,h),b-Vector2(0,h),c-Vector2(0,h),e-Vector2(0,h)],2.4,top)

func _dining_style(id:int,variant:String="")->String:
	if variant=="" and is_instance_valid(game):variant=game.model.dining_variant_for(id)
	return DiningStyles.style_for_variant(variant)

func item(kind: String,p: Vector2,rot: int,id: int,variant:String=""):
	if DiningStyles.is_product(kind):
		variant=DiningStyles.variant_for_product(kind)
		var direction=Vector2.DOWN.rotated(rot*PI/2);var offset=Vector2((direction.x-direction.y)*28,(direction.x+direction.y)*14)
		var table_at=p-offset*.5;var seat_at=p+offset*.5
		var seat_kind=str(DiningStyles.VARIANTS[variant].seat)
		if offset.y<0:item(seat_kind,seat_at,rot,0,variant)
		item("table",table_at,rot,0,variant)
		if offset.y>=0:item(seat_kind,seat_at,rot,0,variant)
		return
	if kind=="sink" and basic_sink!=null:
		basic_sink.draw(self,p,rot,0)
		basic_sink.draw(self,p,rot,1)
		return
	if kind == "beverage" and plain_water != null and plain_water.owns(self,rot,id):
		plain_water.paint(self,p,id,posmod(rot,4))
		return
	if furniture_art.draw_item(self,kind,p,rot,id): return
	match kind:
		"table":
			if not dining_art.table(self,p,rot,_dining_style(id,variant)):_table_body(p)
			var vase=p+_table_vase_point(id)
			ellipse(vase,Vector2(3,1.5),"b37e4a")
			poly([vase+Vector2(-3,-8),vase+Vector2(3,-8),vase+Vector2(2,0),vase+Vector2(-2,0)],"e6dcb8")
			line(vase+Vector2(0,-7),vase+Vector2(0,-16),"6f9455",1.5)
			ellipse(vase+Vector2(2,-13),Vector2(3,1.7),"85a161")
		"chair":
			if rot in [1,2]: _chair(p,rot,true,_dining_style(id,variant))
			_chair(p,rot,false,_dining_style(id,variant))
			if rot in [0,3]: _chair(p,rot,true,_dining_style(id,variant))
		"stove":
			prism(p,30,11,27,"81998b","c3a068","ae8d55")
			line(p+Vector2(-26,-22),p+Vector2(-3,-13),"d5b57d",1.2)
			ellipse(p+Vector2(3,-27),Vector2(12,5.5),"526f64")
			ellipse(p+Vector2(3,-30),Vector2(10,4.8),"bdc3a4")
			ellipse(p+Vector2(3,-32),Vector2(8.4,3.8),"e4bc6c")
			line(p+Vector2(13,-31),p+Vector2(25,-29),"547167",2.8)
			ellipse(p+Vector2(-14,-32),Vector2(7.5,3.4),"607d70")
		"beverage":
			prism(p,30,11,28,"eee0b6","b6b99a","9aa98b")
			prism(p+Vector2(0,-28),16,7,15,"6f8b79","5b786b","446958")
			line(p+Vector2(-8,-35),p+Vector2(11,-29),"b8a66d",2)
			for d in [Vector2(-5,-21),Vector2(8,-17)]:
				poly([p+d+Vector2(-3,-6),p+d+Vector2(3,-6),p+d+Vector2(2,0),p+d+Vector2(-2,0)],"fff1cf")
				ellipse(p+d+Vector2(0,-6),Vector2(3,1.5),"b29466")
			prism(p+Vector2(-18,-34),4,3,13,"e8d7a0","d3ae68","c19a55")
		"sink":
			prism(p,29,11,27,"91aaa0","b2b295","9da68b")
			outlined_ellipse(p+Vector2(0,-27),Vector2(18,9),"abc9be","6c978d",3)
			ellipse(p+Vector2(0,-27),Vector2(13,6),"7da79c")
			line(p+Vector2(5,-33),p+Vector2(5,-45),"d4e4cf",2.5)
			art_arc(p+Vector2(1,-45),4,PI,TAU,12,col("d4e4cf"),2.5)
			line(p+Vector2(-3,-45),p+Vector2(-3,-41),"d4e4cf",2.5)
		"bin": _bin(p,rot,id)
		"counter":
			prism(p,29,11,28,"e5c78f","c3a168","b3925b")
			line(p+Vector2(-24,-23),p+Vector2(-3,-14),"a17e4b",1.2)
			line(p+Vector2(-24,-23),p+Vector2(-24,-3),"a17e4b",1.2)
			line(p+Vector2(-3,-14),p+Vector2(-3,6),"a17e4b",1.2)
			line(p+Vector2(-16,-12),p+Vector2(-10,-9),"8f7950",1.5)
			line(p+Vector2(5,-11),p+Vector2(24,-21),"a98b55",1)
			line(p+Vector2(5,-11),p+Vector2(5,9),"a98b55",1)
			line(p+Vector2(24,-21),p+Vector2(24,-2),"a98b55",1)
			line(p+Vector2(11,-9),p+Vector2(17,-12),"8f7950",1.5)
		"plant": _plant(p)
		"lamp": _lamp(p)
		"bookshelf":
			prism(p,22,11,61,"c7a169","a5804b","b58d51")
			for row in range(2):
				var y=-18-row*24
				poly([p+Vector2(-19,y-24),p+Vector2(-1,y-15),p+Vector2(-1,y+4),p+Vector2(-19,y-5)],"7c724b")
				for i in range(4):
					var x=-16+i*4;var yy=y-18+i*2
					line(p+Vector2(x,yy),p+Vector2(x,yy+15),["e2dcb5","8da077","d0b17a","b9c29a"][i],2.7)
			ellipse(p+Vector2(0,-71),Vector2(7,4),"94a269")
			poly([p+Vector2(-4,-69),p+Vector2(4,-69),p+Vector2(3,-61),p+Vector2(-3,-61)],"b99867")
		"rug":
			poly([p+Vector2(0,-19),p+Vector2(35,0),p+Vector2(0,19),p+Vector2(-35,0)],"cfaa70")
			for i in range(-2,3):
				line(p+Vector2(-25+i*4, -i*2),p+Vector2(i*4,13-i*2),"eddbac",2)
				line(p+Vector2(i*5,-13+i*2.5),p+Vector2(25+i*5,i*2.5),"eddbac",2)
		"bench":
			prism(p,25,12,19,"b4bd92","96a577","91a174")
			poly([p+Vector2(-25,-20),p+Vector2(0,-7),p+Vector2(0,-32),p+Vector2(-25,-45)],"a1b28b")
			for x in [-18,18]: line(p+Vector2(x,2),p+Vector2(x,-13),"a2824f",3)
		"divider":
			prism(p,27,5,57,"e6ddb8","9baa85","889d7a")
			line(p+Vector2(-25,-53),p+Vector2(0,-40),"b3c09d",2)
		_: pass

func _table_body(p:Vector2):
	if furniture_art.try_draw_static(self,"table_body",p,0):return
	ellipse(p+Vector2(1,1),Vector2(25,10),Color(.45,.39,.23,.09))
	for d in DiningPlacement.BASIC_LEGS:
		line(p+d,p+d+Vector2(0,-DiningPlacement.table_height(30)),"947340",3)
		line(p+d+Vector2(1,-1),p+d+Vector2(1,-DiningPlacement.table_height(29)),"b3915b",1)
	ellipse(p+Vector2(0,-DiningPlacement.table_height(29)),DiningPlacement.ROUND_TOP,"b38c55")
	outlined_ellipse(p+Vector2(0,-DiningPlacement.table_height(33)),DiningPlacement.ROUND_TOP,"d1ad74","bb9966",1.0)
	ellipse(p+Vector2(0,-DiningPlacement.table_height(34)),Vector2(22,9.5),"dbb984")

func _lamp(p:Vector2):
	if furniture_art.try_draw_static(self,"lamp",p,0):return
	LampArt.draw_lamp(self,p)

func _plant(p: Vector2):
	if furniture_art.try_draw_static(self,"plant",p,0):return
	ellipse(p+Vector2(1,1),Vector2(12,5),Color(.45,.39,.23,.08))
	rounded_poly([p+Vector2(-10,-17),p+Vector2(10,-17),p+Vector2(7,-1),p+Vector2(-7,-1)],1.5,"bc8958")
	ellipse(p+Vector2(0,-17),Vector2(10,4),"d0a472")
	ellipse(p+Vector2(0,-18),Vector2(7,2.5),"947345")
	line(p+Vector2(0,-18),p+Vector2(1,-35),"849255",1.8)
	line(p+Vector2(1,-35),p+Vector2(-1,-67),"849255",1.8)
	var leaves=[[-11,-49,-.56,9,4.3],[11,-44,.60,10,4.5],[-10,-32,-.48,8.8,4.1],[9,-60,.30,8.5,4.3],[-3,-67,-.15,7.3,4.2]]
	for i in range(leaves.size()):
		var d=leaves[i]
		var q=p+Vector2(d[0],d[1])
		line(p+Vector2(0,d[1]+4),q,"849255",1.3)
		var points=[]
		for k in range(24): points.append(q+Vector2(cos(k*TAU/24)*d[3],sin(k*TAU/24)*d[4]).rotated(d[2]))
		poly(points,"73924f" if i%2 else "88a15e")
		line(q+Vector2(-d[3]*.6,0).rotated(d[2]),q+Vector2(d[3]*.6,0).rotated(d[2]),Color(.65,.73,.43,.65),.7)

func _staff_visual_heading(staff:Dictionary,pose:Dictionary) -> Vector2:
	# Feet track the rendered body (including a short within-cell work lean),
	# but a traveller looks along its actual route. Retreating from a work lean
	# must not turn a north-west walk into a one-frame front-facing diagonal.
	var travelling=str(staff.get("art_action","idle")) in ["walking","carrying_to_pass","carrying_plate","carrying_drink","carrying_dishes","carrying_trash"]
	if travelling:
		var path:Array=staff.get("path",[])
		for index in range(int(staff.get("index",0)),path.size()):
			var cell=path[index]
			var heading=Vector2(cell.x+.5,cell.y+.5)-staff.pos
			if heading.length_squared()>.000025:return heading.normalized()
		var last:Vector2=staff.get("art_heading",Vector2.ZERO)
		if last.length_squared()>.000025:return last.normalized()
	var direction:Vector2=staff.get("art_station",staff.pos+Vector2(1,-1))-staff.pos
	if str(staff.get("art_action","")) in ["sweeping","mopping"]:direction=staff.get("art_target",staff.pos)-staff.pos
	if direction.length_squared()<.01:direction=staff.get("art_heading",Vector2(1,-1))
	# Once a work action begins, face its station immediately. A decaying walk
	# blend must not flip the body/held order halfway through the .65 handoff.
	var working=str(staff.get("art_action","")) in ["taking_order","preparing_food","cooking","plating","preparing_drink","placing_plate","dropping_dishes","collecting_plate","collecting_drink","serving","collecting","wiping","washing","disposing_trash","sweeping","mopping","taking_payment"]
	if not working and float(pose.get("blend",0))>.02:direction=pose.get("heading",direction)
	# Rendering reads these values; it never writes the routing heading back.
	return direction

static func _kitchen_visual_action(action:String,staff:bool,role:String)->String:
	return "idle" if staff and role=="chef" and action in ["preparing_food","plating"] else action

const CUSTOMER_SHIRTS := ["9cbbbd","c98e83","d6b16b","a9b78a"]
const STAFF_SHIRTS := {"chef":"739c7f","waiter":"b99578","cleaner":"91b2ad","cashier":"b68b92"}

func character(p:Vector2,id:int,staff=false,moving=false,seated=false,action="idle",progress=0.0,reach=Vector2(18,-28),look=Vector2(1,0),payload="none",tool="none",pose={},role="chef"):
	var species=pose.appearance.shape if pose.has("appearance") else posmod(id,3)
	var away=bool(pose.get("view_back",look.x+look.y<-.5))
	var options:Dictionary=pose if is_same(_submission_pose,pose) else pose.duplicate()
	if payload!="none":character_appearance.apply_payload(payload,options)
	options.role=role if staff else "customer"
	options.shirt=pose.outfit if pose.has("outfit") else (STAFF_SHIRTS.get(role,"739c7f") if staff else CUSTOMER_SHIRTS[id%4])
	options.action=_kitchen_visual_action(action,staff,role)
	options.progress=progress
	options.payload=payload
	options.tool=tool
	options.reach=reach
	options.seat_mix=float(pose.get("seat_mix",1.0 if seated else 0.0))
	options.blink=is_instance_valid(game) and fposmod(game.animation_time+id*1.73,4.6)<.13
	options.chef_hat=staff and role=="chef" and not pose.has("headwear")
	var phase = float(pose.get("phase", 0))
	# Relaxed standby consumes no action-clock geometry. Keep its live contact
	# metadata current without rebuilding unchanged native commands.
	var retained_standby=staff and not moving and not seated and action=="standby" and payload=="none" and tool=="none" and float(options.seat_mix)==0.0
	# Fully seated, empty-handed waiting guests do not use the action clock for art.
	var quiet_guest: bool = (
		_native_guest_progress_key and _native_indoor_guest_call and canvas_stream.active
		and use_native_object_nodes and not staff and seated and not moving
		and action in ["ordering","waiting_meal","waiting_drink"]
		and payload=="none" and tool=="none" and float(options.seat_mix)==1.0
		and not bool(options.get("reach_overlay",false))
		and not bool(options.get("dismounting",false))
	)
	# Only the initial broom stance is static. Retain the live stroke through removal.
	# Keep the service clock live even when the stance commands are reused.
	var quiet_sweep: bool = false
	if _native_guest_progress_key and _native_indoor_sweep_call and canvas_stream.active and use_native_object_nodes and staff and role=="cleaner" and action=="sweeping" and tool=="broom" and not seated and not moving and progress>=0.0 and progress<=DirectionalCharacter.CleaningPose.SWEEP_START:
		var blend: float = float(options.get("blend",0.0))
		quiet_sweep = blend>=0.0 and blend<=.02 and float(options.seat_mix)==0.0 and not bool(options.get("dismounting",false)) and not bool(options.get("reach_overlay",false)) and not bool(options.get("hide_reach",false))
	var retain_contact_clock: bool = retained_standby or quiet_guest or quiet_sweep
	var visual_progress: float = 0.0 if retain_contact_clock else progress
	if retain_contact_clock:options.progress=visual_progress
	if quiet_sweep:
		options.cooking_elapsed=0.0
		options.cooking_remaining=-1.0
		options.blend=0.0
	var callback = _paint_native_character.bind(p, id, staff, moving, species, away, phase, action, visual_progress, reach, payload, options)
	if retain_native_local_object(callback, ["character", p, id, staff, moving, species, away, phase, action, visual_progress, reach, payload, options], _art_transform):
		var owner=native_object_nodes[canvas_stream.cursor-1]
		owner.contact_progress=progress if retain_contact_clock else NAN
		if retain_contact_clock:
			for contact in owner.contacts:contact.progress=progress
		return
	var contact: Dictionary = callback.call()
	if retain_contact_clock and not contact.is_empty():contact.progress=progress
	if capture_render_contacts and not contact.is_empty():render_contacts.append(contact)

func _paint_native_character(p: Vector2, id: int, staff: bool, moving: bool, species: int, away: bool, phase: float, action: String, progress: float, reach: Vector2, payload: String, options: Dictionary) -> Dictionary:
	var geometry=directional_character.draw(self,p,species,away,moving,phase,staff,false,options)
	return _character_contact(geometry,id,staff,action,progress,reach,payload)

func _character_contact(geometry:Dictionary,id:int,staff:bool,action:String,progress:float,reach:Vector2,payload:String)->Dictionary:
	var payment_pose=geometry.get("payment_pose",{})
	var cooking_pose=geometry.get("cooking_pose",{})
	var dining_pose=geometry.get("dining_pose",{})
	var pickup_pose:Dictionary=geometry.get("pickup_pose",{})
	var water_pose:Dictionary=geometry.get("water_place",{})
	var t2_take:Dictionary=geometry.get("t2_take",{})
	var press:Dictionary=geometry.get("water_press",{})
	var east_pose:Dictionary=geometry.get("water_east",{})
	if is_instance_valid(game):return {"water_place":water_pose,"t2_take":t2_take,"water_press":press,"water_east":east_pose,"id":id,"staff":staff,"action":action,"progress":progress,"payload":payload,"arm_length":12.0 if not cooking_pose.is_empty() or not pickup_pose.is_empty() else 10.5,"leg_length":9.5,"limb_segments":2 if not cooking_pose.is_empty() or not pickup_pose.is_empty() else 1,"target_error":geometry.near_hand.distance_to(reach),"prop_target_error":geometry.carry.distance_to(reach),"pickup_pose":pickup_pose,"washing_pose":geometry.get("washing_pose",{}),"drop_pose":geometry.get("drop_pose",{}),"dining_pose":dining_pose,"payment_pose":payment_pose,"payment_target_error":payment_pose.hand.distance_to(payment_pose.target) if not payment_pose.is_empty() else -1.0,"lean":0.0}
	return {}

func _round_limb(start:Vector2,finish:Vector2,color,width:float):
	if use_cached_moving_art and is_equal_approx(opacity,1.0) and moving_atlas.is_ready():
		var key=moving_atlas.limb_key(start.distance_to(finish),color,width)
		if key!="" and art_cache_covers(Rect2(start,Vector2.ZERO).expand(finish).grow(width),MovingAtlas.BAKE_SCALE):moving_atlas.draw_limb(self,key,start,finish);return
	_round_limb_legacy(start,finish,color,width)

func _round_limb_legacy(start:Vector2,finish:Vector2,color,width:float):
	# One rounded piece: no elbow, knee, extra joint or target-driven length.
	if native_draw_target != null and start != finish:
		var saved = _art_transform
		var direction = finish-start
		_set_art_matrix(saved*Transform2D(direction.angle(),start))
		line(Vector2.ZERO,Vector2(direction.length(),0),color,width)
		_set_art_matrix(saved)
	else:
		line(start,finish,color,width)
	ellipse(start,Vector2.ONE*width*.5,color)
	ellipse(finish,Vector2.ONE*width*.5,color)

func _rigid_part(key:String,p:Vector2)->bool:
	if use_cached_moving_art and is_equal_approx(opacity,1.0) and moving_atlas.is_ready() and art_cache_covers(Rect2(p+moving_atlas.rectangles[key].position,moving_atlas.rectangles[key].size),MovingAtlas.BAKE_SCALE):moving_atlas.draw_part(self,key,p);return true
	return false
func _person_shadow_legacy(p:Vector2):ellipse(p,Vector2(8.5,3.2),Color(.36,.43,.27,.17))
func _foot_legacy(p:Vector2):ellipse(p,Vector2(3.8,2.3),"817657")
func _fox_tail_legacy(body:Vector2,fur):
	rounded_poly([body+Vector2(-7,-20),body+Vector2(-17,-16),body+Vector2(-23,-22),body+Vector2(-20,-27),body+Vector2(-14,-23),body+Vector2(-7,-26)],2.5,fur)
	rounded_poly([body+Vector2(-23,-22),body+Vector2(-20,-27),body+Vector2(-16,-24),body+Vector2(-18,-20)],1.2,"f3e7ca")
func _body_shape_legacy(body:Vector2,shirt:String,seated:bool,fwd:Vector2,side:Vector2):
	if seated:
		rounded_poly([body+Vector2(-8,-27),body+Vector2(8,-27),body+Vector2(10,-17),body+Vector2(-9,-17)],4.0,shirt)
		rounded_poly([body-side*.16-Vector2(0,19),body+side*.16-Vector2(0,19),body+fwd*.33+side*.16-Vector2(0,16),body+fwd*.33-side*.16-Vector2(0,16)],3.5,shirt)
	else:
		rounded_poly([body+Vector2(-8,-28),body+Vector2(8,-28),body+Vector2(10,-12),body+Vector2(-10,-12)],4.3,shirt)
	line(body+Vector2(-6,-14),body+Vector2(6,-14),Color(.96,.91,.76,.28),1.0)
func _apron_legacy(body:Vector2):
	rounded_poly([body+Vector2(-5,-25),body+Vector2(5,-25),body+Vector2(7,-13),body+Vector2(-7,-13)],2,"efe5c5")
	line(body+Vector2(-4,-28),body+Vector2(-3,-21),"d4cdae",1.4)
	line(body+Vector2(4,-28),body+Vector2(3,-21),"d4cdae",1.4)
	rounded_poly([body+Vector2(-3,-19),body+Vector2(3,-19),body+Vector2(2.5,-15),body+Vector2(-2.5,-15)],1,"d5d8b9")

func _draw_head(p:Vector2,species:int,away:bool,blink:bool,chef_hat:bool,blocked:bool,view:int=-1):
	var cached=use_cached_heads and is_equal_approx(opacity,1.0) and head_atlas.is_ready() and art_cache_covers(Rect2(p+HeadAtlas.ART_RECT.position,HeadAtlas.ART_RECT.size),HeadAtlas.BAKE_SCALE)
	# Keep the same native group in both representations. Crossing the atlas
	# resolution limit then reuses its children instead of deleting a vector
	# group for a sprite, and creating all those children again on the next zoom.
	if use_retained_head_nodes:
		var paint=_paint_retained_head.bind(species,away,blink,chef_hat,blocked,view,cached)
		if retain_native_body_group(paint,["head",species,away,blink,chef_hat,blocked,view,cached],_art_transform.translated_local(p)):return
	if cached:head_atlas.draw_head(self,p,species,away,blink,chef_hat,blocked,view)
	else:_draw_head_legacy(p,species,away,blink,chef_hat,blocked,view)

func _paint_retained_head(species:int,away:bool,blink:bool,chef_hat:bool,blocked:bool,view:int,cached:bool):
	if cached:head_atlas.draw_head(self,Vector2.ZERO,species,away,blink,chef_hat,blocked,view)
	else:_draw_head_legacy(Vector2.ZERO,species,away,blink,chef_hat,blocked,view)

func _face_ellipse(p:Vector2,size:Vector2,c):
	# Facial marks must not inherit the general helper's0.7px AA outline.
	# At play scale that outline made a tiny catchlight fill the entire eye.
	art_draw_colored_polygon(_ellipse_vertices(p,size),col(c))
func _face_line(a:Vector2,b:Vector2,c,width:float):art_draw_line(a,b,col(c),width,false)

func _draw_head_legacy(p:Vector2,species:int,away:bool,blink:bool,chef_hat:bool,blocked:bool,view:int=-1):
	var artist=DirectionalCharacter.new();artist.a=self;artist.origin=p;artist.back=away;artist.profile=view==2;artist.blink=blink;artist.chef_hat=chef_hat;artist.blocked=blocked;artist.head(species)

func _table_guest_direction(table_id:int) -> Vector2:
	if not is_instance_valid(game):return Vector2.DOWN
	var table=_presentation_item(table_id)
	if table.is_empty():return Vector2.DOWN
	var center=Vector2(table.x+.5,table.z+.5)
	for guest in _drawing_guests("table",table_id):
		if int(guest.table_id)==table_id:
			var chair=_presentation_item(int(guest.chair_id))
			if not chair.is_empty():return (Vector2(chair.x+.5,chair.z+.5)-center).normalized()
	if table_dining_directions.has(table_id):return table_dining_directions[table_id]
	if _drawing_chair_cells!=null:
		var table_cell:=Vector2i(int(table.x),int(table.z))
		var first_rank:int=game.model.items.size()
		var direction:=Vector2.DOWN
		for dir in [Vector2i.LEFT,Vector2i.RIGHT,Vector2i.UP,Vector2i.DOWN]:
			var rank:=int(_drawing_chair_cells.get(table_cell+dir,first_rank))
			if rank<first_rank:
				first_rank=rank;direction=Vector2(dir)
		return direction
	for chair in game.model.items:
		if str(chair.kind) in ["chair","bench"] and abs(int(chair.x)-int(table.x))+abs(int(chair.z)-int(table.z))==1:
			return Vector2(int(chair.x)-int(table.x),int(chair.z)-int(table.z))
	return Vector2.DOWN
func _table_surface_point(table_id:int,drink=false) -> Vector2:
	var layout=DiningPlacement.layout(_table_guest_direction(table_id))
	return layout.cup if drink else layout.plate
func _table_vase_point(table_id:int) -> Vector2:
	return DiningPlacement.layout(_table_guest_direction(table_id)).vase

func _character_bubble_anchor(id:int,staff:bool,moving:bool,pose:Dictionary,role="chef") -> Vector2:
	var species=pose.appearance.shape if pose.has("appearance") else posmod(id,3)
	var bounds=DirectionalCharacter.head_bounds(species,false,staff and role=="chef" and not pose.has("headwear"))
	if pose.has("headwear"):
		bounds=bounds.merge(pose.headwear.rear if pose.get("view_back",false) else pose.headwear.front)
	var body=DirectionalCharacter.body_offset(pose,moving,float(pose.get("phase",0)))
	# The oval sits beside the upper-right ear/hat, not directly overhead.
	# Mirror only the owner's body offset; this UI placement stays screen-right.
	return Vector2((body.x+bounds.get_center().x)*float(pose.get("mirror",1.0))+32.0,body.y+bounds.position.y-7.0)

# The world painter already owns these commands. Keep their original canvas
# transforms and raster-space vertices, including the fractional AA positions.
var _bubble_commands: Dictionary[int, Dictionary] = {}
const MAX_RETAINED_BUBBLES := 128
const EMPTY_BUBBLE_COMMANDS := {}


func _draw_world_bubble(p: Vector2, words: String) -> void:
	if not canvas_stream.active or not use_native_object_nodes or native_draw_target != null or _plate_transform != Transform2D.IDENTITY or not _plate_clip.is_empty():
		bubble(p,words)
		return
	var first: int = canvas_stream.cursor
	var entry: Dictionary = _bubble_commands.get(first, EMPTY_BUBBLE_COMMANDS)
	var frame: int = canvas_stream.frame_id
	if not entry.is_empty() and entry.frame == frame-1 and entry.center == p and entry.symbol == words and entry.placement == _art_transform and entry.raster == _stroke_to_raster and entry.tint == opacity and entry.modulate == self_modulate and entry.ellipse_mesh == use_retained_ellipse_geometry:
		for shape in entry.shapes:
			shape.generation = frame
			_next_shapes.append(shape)
		canvas_stream.cursor += entry.shapes.size()
		entry.frame = frame
		return
	bubble(p,words)
	if entry.is_empty():
		if _bubble_commands.size() >= MAX_RETAINED_BUBBLES:
			_bubble_commands.erase(_bubble_commands.keys()[0])
		entry = {"shapes":[]}
		_bubble_commands[first] = entry
	entry.frame = frame
	entry.placement = _art_transform
	entry.raster = _stroke_to_raster
	entry.center = p
	entry.symbol = words
	entry.tint = opacity
	entry.modulate = self_modulate
	entry.ellipse_mesh = use_retained_ellipse_geometry
	entry.shapes.clear()
	for order in range(first,canvas_stream.cursor):
		entry.shapes.append(native_world_shapes[order])


func bubble(p: Vector2,words: String):
	ellipse(p,Vector2(13,10),"fff6d9")
	# The leftward tail returns to the owner's upper-right head edge, with
	# clear space beside the ear/hat rather than moving the old tail wholesale.
	poly([p+Vector2(-11,4),p+Vector2(-7,8),p+Vector2(-16,12)],"fff6d9")
	var mark=bubble_symbol_geometry(words)
	if mark.is_empty():
		art_draw_string(ThemeDB.fallback_font,p+Vector2(-6,3),words,HORIZONTAL_ALIGNMENT_LEFT,-1,13,col("829270"))
		return
	# Optically centered vector marks replace the old left-aligned font glyphs.
	# Submit in final raster coordinates so AA remains one pixel at any zoom.
	var raster=_stroke_raster_scale>0.0
	if raster:art_draw_set_transform_matrix(_stroke_from_raster)
	var scale=_stroke_raster_scale if raster else 1.0
	var tint=col(str(mark.get("color","829270")))
	if mark.has("face_radius"):
		var center=_stroke_to_raster*p if raster else p
		art_draw_circle(center,float(mark.face_radius)*scale,col(str(mark.face_fill)),true,-1.0,true)
	for point in mark.dots:
		var center=_stroke_to_raster*(p+point) if raster else p+point
		art_draw_circle(center,float(mark.radius)*scale,tint,true,-1.0,true)
	if mark.has("stem"):
		var start=_stroke_to_raster*(p+mark.stem[0]) if raster else p+mark.stem[0]
		var finish=_stroke_to_raster*(p+mark.stem[1]) if raster else p+mark.stem[1]
		art_draw_line(start,finish,tint,float(mark.width)*scale,true)
	for stroke in mark.get("strokes",[]):
		var points=PackedVector2Array()
		for point in stroke:points.append(_stroke_to_raster*(p+point) if raster else p+point)
		var width=float(mark.width)*scale
		art_draw_polyline(points,tint,width,true)
		for endpoint in [points[0],points[-1]]:art_draw_circle(endpoint,width*.5,tint,true,-1.0,true)
	if raster:art_draw_set_transform_matrix(_art_transform)

static func bubble_symbol_geometry(words:String)->Dictionary:
	if words=="…":return {"dots":[Vector2(-3.5,0),Vector2(0,0),Vector2(3.5,0)],"radius":.85}
	if words=="!":return {"dots":[Vector2(0,4.0)],"radius":.8,"stem":[Vector2(0,-4.0),Vector2(0,1.5)],"width":1.5}
	if words=="angry":return {"face_radius":7.0,"face_fill":"e6b079","color":"57674d",
		"dots":[Vector2(-2.6,-.45),Vector2(2.6,-.45)],"radius":.8,"width":1.15,
		"strokes":[[Vector2(-4.2,-3.0),Vector2(-1.1,-1.6)],[Vector2(1.1,-1.6),Vector2(4.2,-3.0)],
			[Vector2(-2.8,3.65),Vector2(-2.2,3.15),Vector2(-1.5,2.8),Vector2(-.75,2.57),Vector2(0,2.5),Vector2(.75,2.57),Vector2(1.5,2.8),Vector2(2.2,3.15),Vector2(2.8,3.65)]]}
	return {}
func _meal(table_id: int):
	if game==null: return
	for guest in _drawing_guests("table",table_id):
		if int(guest.table_id)!=table_id: continue
		var record=game.service_guests.get(int(guest.id),{}) if "service_guests" in game else {}
		var dirty=str(guest.phase) in ["checkout_wait","checkout_walk","paying","leaving","dirty","cleaning"]
		var plate=str(record.get("plate_owner","table" if str(guest.phase) in ["eating","checkout_wait","checkout_walk","paying","leaving","dirty","cleaning"] else "kitchen"))=="table"
		var drink=str(record.get("drink_owner",""))=="table" and not bool(record.get("dishes_collected",false)) and not _drink_in_hand(guest,record)
		if not plate and not drink:continue
		var layout=DiningPlacement.layout(_table_guest_direction(table_id))
		if plate:
			var remaining=DirectionalCharacter.DiningPose.remaining(float(guest.elapsed)/maxf(.01,float(guest.duration))) if str(guest.phase)=="eating" else 1.0
			_table_item(table_id,layout.plate,&"plate",remaining,dirty)
		if drink:
			var water:bool=plain_water!=null and plain_water.serves(self,record)
			_table_item(table_id,layout.cup,&"water" if water else &"juice",0.0,false)
			if water and blink_service!=null:blink_service.landing(self,guest,record,layout.cup)

func _table_item(_table_id:int,at:Vector2,kind:StringName,remaining:float,dirty:bool):
	match kind:
		&"plate":_plate(at,remaining,dirty)
		&"water":plain_water.glass(self,at,true)
		&"juice":_cup(at)

func _chair_rotation(entry) -> int:
	# Occupied chairs face the table they actually serve; other placed chairs
	# retain their independently editable four-way orientation.
	for guest in _drawing_guests("chair",int(entry.id)):
		if int(guest.chair_id)==int(entry.id) and (bool(guest.get("seated",false)) or float(seat_blends.get(int(guest.id),0))>.01):
			var table=_presentation_item(int(guest.table_id))
			var d=Vector2i(int(table.x-entry.x),int(table.z-entry.z))
			if d.y<0: return 0
			if d.x<0: return 3
			if d.y>0: return 2
			return 1
	return int(entry.rot)%4

func _chair_point(p: Vector2,x: float,z: float,h: float,r: int) -> Vector2:
	var v=Vector2(x,z).rotated(r*PI/2)
	return p+Vector2((v.x-v.y)*25,(v.x+v.y)*12.5-h)

func _chair(p: Vector2,r: int,back_only: bool,style:String="basic"):
	if dining_art.chair(self,p,r,back_only,style):return
	if furniture_art.try_draw_static(self,"chair_back" if back_only else "chair_seat",p,r):return
	if back_only:
		for x in [-.30,.30]:
			line(_chair_point(p,x,.28,17,r),_chair_point(p,x,.28,34,r),"ad8c55",2.6)
		var a=_chair_point(p,-.34,.28,33,r);var b=_chair_point(p,.34,.28,33,r)
		rounded_poly([a,b,b+Vector2(0,5),a+Vector2(0,5)],1.6,"d4b882")
		line(a,b,"b89964",1)
		return
	ellipse(p+Vector2(0,1),Vector2(14,6),Color(.45,.39,.23,.06))
	# Ground contacts belong to this chair-local transform, so a visual dining
	# dock carries its feet and shadows together without changing the model cell.
	for d in [Vector2(-.28,-.28),Vector2(.28,-.28),Vector2(-.28,.28),Vector2(.28,.28)]:
		ellipse(_chair_point(p,d.x*1.1,d.y*1.1,0,r),Vector2(2.2,1.1),Color(.45,.39,.23,.14))
	for d in [Vector2(-.28,-.28),Vector2(.28,-.28),Vector2(-.28,.28),Vector2(.28,.28)]:
		line(_chair_point(p,d.x*1.1,d.y*1.1,0,r),_chair_point(p,d.x,d.y,17,r),"ad8c55",2.6)
	var points=[]
	for d in [Vector2(-.35,-.35),Vector2(.35,-.35),Vector2(.35,.35),Vector2(-.35,.35)]: points.append(_chair_point(p,d.x,d.y,18,r))
	var lower=[]
	for q in points: lower.append(q+Vector2(0,2.5))
	rounded_poly(lower,2,"b79965")
	rounded_poly(points,2.5,"d7bd89")

func hit_item(screen: Vector2) -> int:
	if objects_hidden():return -1
	var ordered=game.model.items.duplicate()
	ordered.sort_custom(func(a,b):
		if (a.kind=="rug")!=(b.kind=="rug"): return b.kind=="rug"
		return (a.x+a.z)>(b.x+b.z) if a.x+a.z!=b.x+b.z else a.id>b.id)
	var scale=ui_scale*zoom*(1.55 if game.wall_detail else 1.0)
	for d in ordered:
		var local=(screen-iso(d.x+.5,d.z+.5))/scale
		var art_kind=game.model.furniture_art_kind(d.kind)
		var height={"table":52,"chair":47,"plant":74,"lamp":86,"bookshelf":80,"divider":64,"beverage":62,"stove":48,"sink":55,"counter":43,"bench":49,"rug":19,"bin":33}.get(art_kind,45)
		var width={"table":30,"chair":19,"plant":23,"lamp":19,"bookshelf":24,"rug":35,"bin":19}.get(art_kind,31)
		if Rect2(Vector2(-width,-height),Vector2(width*2,height+9)).has_point(local): return int(d.id)
	return -1

const CUP_RIM_HEIGHT := 9.0

func _cup(bottom:Vector2,filled=true,surface_shadow=true):
	# One small clear tumbler, amber juice, planted base and quiet highlight.
	if surface_shadow:ellipse(bottom+Vector2(.5,.5),Vector2(4.2,1.6),Color(.34,.39,.25,.14))
	rounded_poly([bottom+Vector2(-3.7,-9),bottom+Vector2(3.7,-9),bottom+Vector2(2.8,0),bottom+Vector2(-2.8,0)],1,"e1e9d1")
	var level=clampf(float(filled),0,1)
	if level>.01:
		var surface=-.8-5.8*level;var wide=2.3+.7*level
		rounded_poly([bottom+Vector2(-wide,surface),bottom+Vector2(wide,surface),bottom+Vector2(2.3,-.8),bottom+Vector2(-2.3,-.8)],.7,"e7bd68")
		# The shallow first pour cannot extend below the planted base.
		ellipse(bottom+Vector2(0,surface),Vector2(wide,minf(1.1,-surface-.1)),"f3ce80")
	art_polyline(PackedVector2Array([bottom+Vector2(-3.7,-8.5),bottom+Vector2(-2.8,0),bottom+Vector2(2.8,0),bottom+Vector2(3.7,-8.5)]),col("a8b7a1"),.7)
	outlined_ellipse(bottom+Vector2(0,-CUP_RIM_HEIGHT),Vector2(3.7,1.4),"d4ddc6","f4efd7",.8)
	line(bottom+Vector2(-2.3,-7.4),bottom+Vector2(-1.8,-2.3),Color(1,1,.92,.6),.8)

func _action_prop(p: Vector2,hand_offset: Vector2,action: String,t: float,payload: String,tool: String,work_hand=Vector2.ZERO,gesture_hand=Vector2.ZERO,tool_floor=Vector2(22,2),served_water:bool=false):
	var hand=p+hand_offset
	if payload=="plate":_plate(hand+Vector2(4,-2),1.0,false)
	elif payload=="covered_plate":_covered_plate(hand+Vector2(4,-2))
	elif payload=="drink":
		# Grip the lower glass wall, with the complete rim below the chin.
		# Keep the original head depth; never repaint the cup across the face.
		if served_water and plain_water != null:plain_water.glass(self,hand+DirectionalCharacter.DRINK_HAND_TO_CUP,false)
		else:_cup(hand+DirectionalCharacter.DRINK_HAND_TO_CUP,true,false)
	elif payload=="dishes":
		_plate(hand+Vector2(4,0),0.0,true)
		rounded_poly([hand+Vector2(0,-7),hand+Vector2(5,-7),hand+Vector2(4,-1),hand+Vector2(1,-1)],1,"eee2bf")
	elif payload=="trash" and action!="sweeping":_dustpan(p+gesture_hand+Vector2(3,10),p+gesture_hand,Vector2(1,.45).normalized(),true)
	# Working utensils follow the compact gesture; held dishes follow prop path.
	hand=p+gesture_hand if gesture_hand!=Vector2.ZERO else hand
	if tool=="cloth":
		var cloth=p+work_hand
		rounded_poly([cloth+Vector2(-4,0),cloth+Vector2(3,-3),cloth+Vector2(7,1),cloth+Vector2(0,4)],1.5,"c2d1b2")
	elif action=="washing":
		pass # Sink-anchored water/foam and solved hand contact own this action.
	elif action=="cooking":
		line(hand,hand+Vector2(2,5),"a78c58",1.7)
		ellipse(hand+Vector2(2,5),Vector2(2.4,1.3),"b69b64")
	elif action=="taking_order":
		rounded_poly([p+Vector2(7,-31),p+Vector2(16,-30),p+Vector2(16,-19),p+Vector2(7,-20)],1,"eee0bc")
		line(p+Vector2(10,-28),p+Vector2(14,-27),"a9a380",.7)
		line(p+Vector2(8,-24),p+Vector2(13,-31),"8c8058",1)
	elif action in ["sweeping","mopping"]:
		var grip=p+work_hand
		var tip=p+tool_floor+Vector2(sin(t*TAU*2)*2.0,0)
		line(grip,tip,"ac9764",1.9)
		if action=="mopping":
			ellipse(tip,Vector2(6,2.3),"aac0b5")
			for i in range(4):line(tip+Vector2(-4+i*2,-1),tip+Vector2(-5+i*2,3),"d1dccb",1.5)
		else:rounded_poly([tip+Vector2(-5,-2),tip+Vector2(4,-2),tip+Vector2(6,3),tip+Vector2(-7,3)],1,"c9b57a")


func _dustpan(at:Vector2,grip:Vector2,axis:Vector2,loaded:bool):
	# A tall handle and shallow scooped tray are distinct from a plate or a bag.
	var across=Vector2(-axis.y,axis.x)*Vector2(1,.42)
	var mouth=at-axis*3.5;var back=at+axis*3.5
	line(grip,back+Vector2(0,-2),"809c8e",1.8)
	poly([mouth-across*6,mouth+across*6,back+across*4+Vector2(0,-2),back-across*4+Vector2(0,-2)],"78958a")
	poly([mouth-across*5,mouth+across*5,back+across*3+Vector2(0,-1.2),back-across*3+Vector2(0,-1.2)],"a7beb0")
	line(mouth-across*6,mouth+across*6,"d2d9bf",1.0)
	line(back-across*4+Vector2(0,-2),back+across*4+Vector2(0,-2),"668277",1.3)
	if loaded:
		for offset in [Vector2(-2,0),Vector2(1,-.5),Vector2(3,.5)]:ellipse(at+offset+Vector2(0,-1),Vector2(1.45,.95),"aa895d")

func _draw_floor_tools(at:Vector2,pose:Dictionary,action:String,payload:String):
	var axis:Vector2=pose.axis;var across=Vector2(-axis.y,axis.x)*Vector2(1,.42)
	var brush:Vector2=at+pose.brush
	if action=="sweeping":_dustpan(at+pose.pan,at+pose.far_hand,axis,payload=="trash")
	line(at+pose.shaft_top,brush,"aa9161",1.9)
	if action=="mopping":
		ellipse(brush,Vector2(6,2.3),"aac0b5")
		for i in range(4):line(brush+across*(-4+i*2)-axis,brush+across*(-5+i*2)+axis*3,"d1dccb",1.5)
	else:
		# Bristles spread across the floor, perpendicular to the sweeping stroke.
		var heel=brush-axis*1.5;var edge=brush+axis*2.5
		poly([heel-across*4.5,heel+across*4.5,edge+across*6,edge-across*6],"c4aa6b")
		line(heel-across*4.5,heel+across*4.5,"947957",2.0)
		for i in range(6):line(heel+across*(-3.75+i*1.5),edge+across*(-5+i*2),"ddc68d",.7)


var sink_drop_lowering={}
func _sink_draw_row(sink_id:int)->Variant:
	# Lazy within the synchronous world draw, so icon/editing and off-screen
	# sinks do no grouping. Standalone/archived painters keep the old queries.
	if _drawing_guest_rows==null or not "dishwashing" in game:return null
	if _drawing_sink_rows==null:
		_drawing_sink_rows={}
		for dish in game.dishwashing.dishes.values():
			_sink_draw_bucket(int(dish.sink_id)).ids.append(int(dish.id))
		for index in range(game.staff_states.size()):
			var staff=game.staff_states[index]
			var action=str(staff.get("art_action",""))
			if action=="dropping_dishes":
				_sink_draw_bucket(int(staff.get("art_target_id",-1))).drops.append({"staff":staff,"index":index})
			elif action=="washing" and staff.get("role")=="cleaner" and staff.get("job_kind")=="wash":
				_sink_draw_bucket(int(staff.get("station_id",-1))).washers.append(staff)
	return _drawing_sink_rows.get(sink_id,{})

func _sink_draw_bucket(sink_id:int)->Dictionary:
	if not _drawing_sink_rows.has(sink_id):_drawing_sink_rows[sink_id]={"ids":[],"drops":[],"washers":[]}
	return _drawing_sink_rows[sink_id]

func _sink_wash_state(sink_id:int)->Dictionary:
	var row=_sink_draw_row(sink_id)
	if row==null:return SinkWashArt.state(game,sink_id)
	if row.is_empty():return {}
	if not row.has("wash"):
		row.wash={} if row.washers.is_empty() else SinkWashArt.state(game,sink_id,_presentation_item(sink_id),row.washers,row.ids.size())
	return row.wash

func _sink_queue_ids(sink_id:int,active_id:int)->Array:
	var row=_sink_draw_row(sink_id)
	if row!=null:
		if row.is_empty():return []
		if row.get("active")!=active_id:
			row.active=active_id
			row.queue=row.ids.filter(func(id):return id!=active_id)
			row.queue.sort()
		return row.queue
	var ids=[]
	for dish in game.dishwashing.dishes.values():
		if int(dish.sink_id)==sink_id and int(dish.id)!=active_id:ids.append(int(dish.id))
	ids.sort();return ids

func _sink_drop_geometry(staff:Dictionary,index:int)->Dictionary:
	var sink=_presentation_item(int(staff.art_target_id))
	var key="staff_%s"%index;var at=_render_position(key,staff.pos)
	var scale=ui_scale*zoom*(1.55 if game.wall_detail else 1.0)
	var origin=(iso(at.x,at.y)-iso(sink.x+.5,sink.z+.5))/scale
	var facing=character_facings.get(key,{"back":false,"mirror":1.0})
	var carry=carry_hand_offsets.get(key,DirectionalCharacter.carry_anchor(bool(facing.back))*Vector2(float(facing.mirror),1))
	var start=origin+carry+Vector2(4*float(facing.mirror),0)
	var wash=_sink_wash_state(int(sink.id))
	var active_id=-1 if wash.is_empty() else int(wash.worker.job_dish_id)
	var ids=_sink_queue_ids(int(sink.id),active_id)
	var record=game.service_guests.get(int(staff.job_guest_id),{})
	var slot=ids.find(int(record.get("dish_id",-1)))
	if slot<0:slot=0 if int(record.get("dish_id",-1))==active_id else ids.size()
	var phase=float(staff.art_phase)
	var front_drop=staff.destination==game.model.workface_cell(sink)
	var result=SinkWashArt.drop_geometry(int(sink.rot),phase,start,slot,front_drop)
	# A queue can advance during the .25-second withdrawal. Rebase the
	# remaining lowering path from its previous sample rather than jump slots.
	var identity=[int(staff.job_guest_id),int(staff.job_token),int(sink.id),int(sink.rot)]
	var previous=sink_drop_lowering.get(index,{})
	if previous.is_empty() or previous.identity!=identity or phase<float(previous.phase):
		previous={"identity":identity,"slot":slot,"from":result.release,"from_height":result.release_height,"from_phase":.65}
	elif phase>=.65 and slot!=int(previous.slot):
		previous.from=previous.center;previous.from_height=previous.height;previous.from_phase=previous.phase;previous.slot=slot
	if phase>=.65:
		var blend=smoothstep(float(previous.from_phase),1.0,phase)
		var final=FurnitureArt.KitchenGeometry.sink_plate_anchor(int(sink.rot))+Vector2(0,-slot*2.2)
		result.center=(previous.from as Vector2).lerp(final,blend)
		result.height=lerpf(float(previous.from_height),FurnitureArt.KitchenGeometry.height(FurnitureArt.KitchenGeometry.SINK_STACK_HEIGHT)+slot*2.2,blend)
		if basic_sink!=null and front_drop:
			BasicSink.settle(result,previous,final,FurnitureArt.KitchenGeometry.height(FurnitureArt.KitchenGeometry.SINK_STACK_HEIGHT)+slot*2.2,phase)
	previous.center=result.center;previous.height=result.height;previous.phase=phase
	sink_drop_lowering[index]=previous
	return result

func _sink_dishes(sink_id: int):
	var sink=_presentation_item(sink_id)
	var row=_sink_draw_row(sink_id)
	var count:int=0
	var dropping:Array=[]
	if row!=null:
		if row.is_empty():return
		count=row.ids.size();dropping=row.drops
	else:
		count=game.dishwashing.count_at(sink_id) if "dishwashing" in game else 0
		if not "dishwashing" in game:
			for record in game.service_guests.values():
				if record.plate_owner=="sink" and int(record.plate_target_id)==sink_id:count+=1
		for index in game.staff_states.size():
			var staff=game.staff_states[index]
			if str(staff.get("art_action",""))=="dropping_dishes" and int(staff.get("art_target_id",-1))==sink_id:dropping.append({"staff":staff,"index":index})
	if count<=0 and dropping.is_empty():return
	var rotation=int(sink.get("rot",0));var geometry=FurnitureArt.KitchenGeometry
	var aperture=BasicSink.openings[posmod(rotation,4)] if basic_sink!=null else geometry.sink_outline(geometry.SINK_BASIN_INNER,geometry.SINK_OPENING_HEIGHT,rotation)
	var at=geometry.sink_plate_anchor(rotation)
	var wash=_sink_wash_state(sink_id)
	var active_id=-1 if wash.is_empty() else int(wash.worker.job_dish_id)
	# The static basin already owns the original rim color and silhouette.
	# Mask submerged dishes to its opening below instead of repainting the
	# rim with a second outline. Raised dishes stay above it; keep the tap last.
	var ids=_sink_queue_ids(sink_id,active_id);var in_flight=[]
	for drop in dropping:
		var record=game.service_guests.get(int(drop.staff.job_guest_id),{})
		if float(drop.staff.art_phase)>=.65:in_flight.append(int(record.get("dish_id",-1)))
	for index in ids.size():
		if in_flight.has(ids[index]):continue
		_plate_clip=aperture if geometry.height(geometry.SINK_STACK_HEIGHT)+index*2.2<geometry.height(geometry.SINK_OPENING_HEIGHT) else PackedVector2Array()
		_plate(at+Vector2(0,-index*2.2),0.0,true)
	_plate_clip=PackedVector2Array()
	for drop in dropping:
		var drop_geometry=_sink_drop_geometry(drop.staff,drop.index)
		_plate_clip=aperture if float(drop_geometry.height)<geometry.height(geometry.SINK_OPENING_HEIGHT) else PackedVector2Array()
		_plate(drop_geometry.center,0.0,true)
		if bool(drop_geometry.held):
			var mirror=float(character_facings.get("staff_%s"%drop.index,{"mirror":1.0}).mirror)
			var hand:Vector2=drop_geometry.center-Vector2(4*mirror,0)
			rounded_poly([hand+Vector2(0,-7),hand+Vector2(5*mirror,-7),hand+Vector2(4*mirror,-1),hand+Vector2(mirror,-1)],1,"eee2bf")
		_plate_clip=PackedVector2Array()
	if not wash.is_empty() and not in_flight.has(active_id):
		var action_geometry=SinkWashArt.geometry(rotation,float(wash.seconds),count,basic_sink!=null)
		_plate_transform=action_geometry.transform
		_plate_clip=aperture if float(action_geometry.height)<geometry.height(geometry.SINK_OPENING_HEIGHT) else PackedVector2Array()
		_plate(Vector2.ZERO,-1.0,false)
		var dirt=float(action_geometry.dirt)
		if dirt>.001:
			for q in [Vector2(-4,1),Vector2(5,1),Vector2(-1,-2)]:ellipse(q,Vector2(.9,.6),Color(.70,.64,.46,dirt))
		_plate_transform=Transform2D.IDENTITY;_plate_clip=PackedVector2Array()
		SinkWashArt.draw_water(self,wash,action_geometry)
		SinkWashArt.draw_foam(self,action_geometry)
	if basic_sink==null:_sink_front_tap(rotation)

func _sink_front_tap(rotation:int):
	furniture_art.draw_sink_front_tap(self,Vector2.ZERO,rotation)

func _drink_in_hand(_guest,_record) -> bool:
	# Dining uses a tiny nod/gesture. The cup stays on its tabletop anchor.
	return false

func _station_payloads(item_id: int,kind: String,rotation: int=0):
	if game==null or ("editing" in game and game.editing):return
	if kind=="beverage" and plain_water != null and plain_water.owns(self,rotation,item_id):
		if plain_water.payload(self,item_id,posmod(rotation,4)):return
	if kind=="stove":
		if _has_stove_output(item_id):_covered_plate(_stove_plate_point(rotation))
		return
	for record in game.service_guests.values()+game.floor_tasks.messes.values():
		if kind=="counter" and str(record.get("plate_owner",""))=="counter" and int(record.get("plate_target_id",-1))==item_id:
			_plate(FurnitureArt.KitchenGeometry.surface(Vector2.ZERO,31),1.0,false)
		if kind=="beverage":
			var fill=_station_drink_fill(record,item_id)
			if fill>=0.0:
				var bottom=_drink_surface_point(rotation,item_id)
				if fill>=1.0 and plain_water != null and plain_water.serves(self,record):plain_water.glass(self,bottom,true)
				else:_cup(bottom,fill)
				if fill>0.0 and fill<1.0 and posmod(rotation,4) in [0,3]:
					var rim=bottom-Vector2(0,CUP_RIM_HEIGHT)
					line(rim-Vector2(0,.5),rim+Vector2(0,1.3),"e7bd68",.75)

func _has_stove_output(item_id:int)->bool:
	var outputs:Variant=_drawing_stove_outputs
	if outputs==null:
		outputs={}
		for id in game.service_guests:
			var record=game.service_guests[id]
			if record.plate_owner=="station":outputs[int(record.plate_target_id)]=true
		if _drawing_guest_rows!=null:_drawing_stove_outputs=outputs
	return outputs.has(item_id)

func _station_drink_fill(record:Dictionary,item_id:int)->float:
	var owner=str(record.get("drink_owner",""))
	if owner=="station" and int(record.get("drink_target_id",-1))==item_id:return 1.0
	if owner!="beverage" or int(record.get("drink_station_id",-1))!=item_id:return -1.0
	# A reservation survives travel and saved jobs. Draw the working cup only
	# when its own waiter has started the fill at that station.
	for staff in game.staff_states:
		if int(staff.get("art_target_id",-1))==item_id and str(staff.get("art_action",""))=="preparing_drink" and int(staff.get("art_guest_id",-1))==int(record.guest.id) and int(staff.job_token)==int(record.token):
			if game.get("blink_review")==true and game._blink_order(staff):
				return game.BlinkTiming.fill(staff.art_phase*game.BlinkTiming.PREP)
			# Show the empty glass on placement and settle the liquid before
			# pickup. Only the presentation changes, never the service clock.
			return clampf((float(staff.art_phase)-.15)/.70,0.0,1.0)
	return -1.0

func _stove_food_remaining(item_id:int) -> float:
	if not is_instance_valid(game) or game.editing:return 0.0
	for staff in game.staff_states:
		if int(staff.get("art_target_id",-1))!=item_id:continue
		var action=str(staff.get("art_action",""))
		if action not in ["cooking","plating"]:continue
		var record=game.service_guests.get(int(staff.get("art_guest_id",-1)),{})
		if int(record.get("meal_station_id",-1))!=item_id or str(record.get("plate_owner",""))!="kitchen":continue
		# Hold the finished ingredients until the authoritative ready-meal handoff.
		return 1.0
	return 0.0

func _stove_heat_state(item_id:int)->Dictionary:
	if not is_instance_valid(game) or game.editing:return {}
	if _native_stove_heat_index and _drawing_guest_rows!=null:
		var worker:Dictionary=_drawing_stove_worker(item_id)
		return {} if worker.is_empty() else _stove_heat_for_worker(item_id,worker)
	for staff in game.staff_states:
		if str(staff.get("job_kind",""))!="cook" or int(staff.get("job_step",-1))!=1:continue
		if int(staff.get("station_id",-1))!=item_id or str(staff.get("blocked_reason",""))!="":continue
		var record=game.service_guests.get(int(staff.get("job_guest_id",-1)),{})
		if int(record.get("meal_station_id",-1))!=item_id or str(record.get("plate_owner",""))!="kitchen":continue
		return _stove_heat_for_worker(item_id,staff)
	return {}

func _drawing_stove_worker(item_id:int)->Dictionary:
	# First eligible worker wins, as in the roster scan. This index belongs
	# to the synchronous draw only; delayed or standalone draws use the scan.
	if _drawing_stove_workers==null:
		_drawing_stove_workers={}
		for staff in game.staff_states:
			if str(staff.get("job_kind",""))!="cook" or int(staff.get("job_step",-1))!=1 or str(staff.get("blocked_reason",""))!="":continue
			var id:int=int(staff.get("station_id",-1))
			if _drawing_stove_workers.has(id):continue
			var record:Dictionary=game.service_guests.get(int(staff.get("job_guest_id",-1)),{})
			if int(record.get("meal_station_id",-1))!=id or str(record.get("plate_owner",""))!="kitchen":continue
			_drawing_stove_workers[id]=staff
	return _drawing_stove_workers.get(item_id,{})

func _stove_heat_for_worker(item_id:int,staff:Dictionary)->Dictionary:
	var elapsed=float(staff.get("job_elapsed",0.0))
	var station=_presentation_item(item_id)
	var remaining=game.Model.cooking_seconds(game.Model.stove_speed_multiplier(station))-elapsed
	return {"elapsed":elapsed,"remaining":remaining,"strength":0.0 if _cooking_reduced_motion() else cooking_motion_strength}

func _stove_vessel_motion(item_id:int)->Dictionary:
	if is_instance_valid(game) and not game.editing and item_id>0 and _has_stove_output(item_id):
		return {"pot":Vector2.ZERO,"lid":Vector2.ZERO,"visible":false}
	var state=_stove_heat_state(item_id)
	if state.is_empty():
		var visible=not is_instance_valid(game) or game.editing or item_id<=0
		if not visible:
			visible=game.staff_states.any(func(staff):return staff.job_kind=="cook" and int(staff.station_id)==item_id and int(staff.job_step)==1 and float(staff.job_elapsed)>0.0)
		return {"pot":Vector2.ZERO,"lid":Vector2.ZERO,"visible":visible}
	return FurnitureArt.CookingFood.vessel(state.elapsed,state.remaining,state.strength)

func _stove_heat(item_id:int,rotation:int):
	var heat=_stove_heat_state(item_id)
	if not heat.is_empty():furniture_art.draw_stove_heat(self,Vector2.ZERO,rotation,0.0 if _cooking_reduced_motion() else heat.elapsed)

func _cooking_food_owned_by_pose(item_id:int)->bool:
	if not is_instance_valid(game) or game.editing:return false
	for staff in game.staff_states:
		if str(staff.get("art_action",""))!="cooking" or int(staff.get("art_target_id",-1))!=item_id:continue
		var record=game.service_guests.get(int(staff.get("art_guest_id",-1)),{})
		if int(record.get("meal_station_id",-1))==item_id and str(record.get("plate_owner",""))=="kitchen":return true
	return false

func _stove_food(_item_id:int,_rotation:int):
	# Cooking stays covered. Only authoritative finished plates show food.
	pass

func _drink_surface_point(rotation:int,item_id:int=-1) -> Vector2:
	if plain_water != null and plain_water.owns(self,rotation,item_id):return plain_water.pickup(posmod(rotation,4))
	# Cup bottom is a local point on the worktop, shared with the reaching hand.
	return FurnitureArt.KitchenGeometry.surface(Vector2(.17,.24),30,rotation)

func _stove_plate_point(rotation:int) -> Vector2:
	return FurnitureArt.KitchenGeometry.surface(Vector2.ZERO,34,rotation)

func _stove_pan_point(rotation:int) -> Vector2:
	# The blade and live food share one exact surface, in every rotation.
	return FurnitureArt.stove_food_surface(rotation)

func _covered_plate(at:Vector2):
	_plate_rim(at)
	# The serving lid uses the same matte finish and wood grip as the pot.
	var dome:Array=[]
	for index in range(17):
		var angle=PI+float(index)*PI/16.0
		dome.append(at+Vector2(cos(angle)*11.7,-1.0+sin(angle)*8.0))
	poly(dome,"b5c2a7")
	outlined_ellipse(at+Vector2(0,-.8),Vector2(11.7,3.0),"b5c2a7","dce0c9",.9)
	line(at+Vector2(-7,-5.7),at+Vector2(-4,-7.5),"dce0c9",1.0)
	ellipse(at+Vector2(0,-9.6),Vector2(2.1,1.0),"79674e")

func _plate_rim(at:Vector2):
	ellipse(at+Vector2(.5,1.2),Vector2(14.0,6.4),Color(.48,.42,.28,.14))
	ellipse(at+Vector2(0,.8),Vector2(14.0,6.4),"d4c7a7")
	outlined_ellipse(at,Vector2(14.0,6.4),"faf0d8","e3d7b8",.7)

func _plate(at:Vector2,remaining=1.0,dirty=false):
	# Readable cafe lunch: rice, a grilled cutlet, greens and carrot coins.
	# The ceramic remains after the ingredients are eaten, then is collected.
	_plate_rim(at)
	ellipse(at+Vector2(0,-.15),Vector2(11.2,4.7),"eee3c7")
	var eaten=1.0 if dirty else (1.0-clampf(remaining,0,1) if remaining>=0 else 0.0)
	if eaten>0.0:
		ellipse(at+Vector2(2,-.6),Vector2(3.5,1.1)*lerpf(.45,1.0,eaten),"cbbb93")
		var crumbs=[Vector2(-4,1),Vector2(5,1),Vector2(-1,-2)]
		for i in range(ceili(eaten*3.0)):ellipse(at+crumbs[i],Vector2(.9,.6),"b4a376")
	if not dirty and remaining>0:
		var rice_scale=clampf(remaining*1.3,.25,1)
		ellipse(at+Vector2(-4,-1.6),Vector2(5.3,3.1)*rice_scale,"fff5da")
		for q in [Vector2(-6,-2),Vector2(-3,-3),Vector2(-2,-1)]:
			if remaining>.48:line(at+q,at+q+Vector2(.8,.2),"ded9b5",.65)
		if remaining>.25:
			ellipse(at+Vector2(3,-1.5),Vector2(5.5,2.8),"aa7548")
			ellipse(at+Vector2(3,-2),Vector2(5.0,2.4),"d5a362")
			for x in [0.5,3,5.5]:line(at+Vector2(x-1,-3.2),at+Vector2(x+1,-.8),"b6834e",.85)
		if remaining>.50:
			for q in [Vector2(-2,-4),Vector2(0,-4.6),Vector2(-.6,-3.6)]:ellipse(at+q,Vector2(2.3,1.3),"88a068")
		if remaining>.75:
			for q in [Vector2(7,1),Vector2(5.2,2)]:outlined_ellipse(at+q,Vector2(1.8,1.1),"e1a561","c88a50",.5)

func _bin(p:Vector2,rotation:int,id:int):
	if not _rigid_part("bin/%d"%posmod(rotation,4),p):_bin_body_legacy(p,rotation)
	if is_instance_valid(game) and not game.editing:
		for record in game.service_guests.values()+game.floor_tasks.messes.values():
			if str(record.get("trash_owner",""))=="bin" and int(record.get("trash_target_id",-1))==id:
				_trash(p+Vector2(0,-25))

func _bin_body_legacy(p:Vector2,_rotation:int):
	# Open rim, no pedal or directional front. All rotations share this body.
	ellipse(p+Vector2(0,2),Vector2(18,7),Color(.36,.43,.27,.13))
	rounded_poly([p+Vector2(-15,-24),p+Vector2(15,-24),p+Vector2(12,0),p+Vector2(-12,0)],3,"8da597")
	ellipse(p,Vector2(12,5),"789384")
	line(p+Vector2(-9,-18),p+Vector2(-8,-3),"b0bd9f",1.2)
	line(p+Vector2(8,-18),p+Vector2(7,-3),"789080",1.2)
	outlined_ellipse(p+Vector2(0,-24),Vector2(16,7),"adc0a4","749180",1.4)
	ellipse(p+Vector2(0,-25),Vector2(11.5,4.6),"597b69")

func _trash(at:Vector2):
	# A small paper bundle with a yellow peel remains identifiable in transit.
	rounded_poly([at+Vector2(-5,0),at+Vector2(-4,-5),at+Vector2(2,-6),at+Vector2(6,-1),at+Vector2(3,3)],1.8,"c0b184")
	line(at+Vector2(-2,-3),at+Vector2(1,1),"e1d7b5",1.4)
	_banana_peel(at+Vector2(2,-4),.65)

func _banana_peel(at:Vector2,scale=1.0):
	ellipse(at+Vector2(0,2)*scale,Vector2(7.5,2.2)*scale,Color(.40,.31,.16,.13))
	poly([at+Vector2(-1.5,-5)*scale,at+Vector2(1,-5)*scale,at+Vector2(2,0)*scale,at+Vector2(7.5,2)*scale,at+Vector2(5.5,4)*scale,at+Vector2(0,1)*scale,at+Vector2(-5.5,4)*scale,at+Vector2(-7.5,2)*scale,at+Vector2(-2,0)*scale],"b99339")
	line(at+Vector2(0,-3.5)*scale,at+Vector2(0,.5)*scale,"f4d878",1.7*scale)
	line(at+Vector2(0,.5)*scale,at+Vector2(5.5,2.6)*scale,"e7c660",1.5*scale)
	line(at+Vector2(-1,.5)*scale,at+Vector2(-5.3,2.6)*scale,"efd174",1.5*scale)

func _record_character_pick_frame():
	character_pick_geometry.presented(self)
	if is_instance_valid(game) and game.get("interaction")!=null and game.interaction.get("manual_cleanup")!=null:game.interaction.manual_cleanup.presented()

func _record_character_pick_submission():
	character_pick_geometry.submitting(self)

func ground_hit_alpha_state()->Array:
	return furniture_art.static_atlas.hit_alpha_state()

func ground_hit_images()->Dictionary:
	var atlas=furniture_art.static_atlas
	var alpha:Image=atlas.hit_alpha_for(atlas.texture)
	return {atlas.texture:alpha} if alpha!=null else {}

func ground_mess_occluded(screen:Vector2)->bool:
	return character_pick_geometry.occludes(self,screen)

func _floor_mess_active(record:Dictionary) -> bool:
	var phase=str(record.get("guest",{}).get("phase",""))
	return bool(record.get("floor_dirty",phase in ["checkout_wait","checkout_walk","paying","leaving","dirty","cleaning"])) and not bool(record.get("floor_cleaned",false))

func _draw_floor_mess(record:Dictionary):
	if not _floor_mess_active(record):return
	if game.interaction!=null and game.interaction.get("manual_cleanup")!=null:game.interaction.manual_cleanup.draw_record(self,record)
	else:FloorMessArt.draw(self,record)

func hit_wall_host(screen:Vector2)->Dictionary:
	if objects_hidden():return {}
	update_projection()
	var hosts=game.model.selectable_wall_hosts()
	hosts.sort_custom(func(a,b):return float(a.a.x+a.a.y+a.b.x+a.b.y)>float(b.a.x+b.a.y+b.b.x+b.b.y))
	for host in hosts:
		if OpeningArt.hit_host(self,screen,host):return host
	return {}
func hit_wall_attachment(screen:Vector2)->int:
	if objects_hidden():return -1
	update_projection()
	var openings=game.model.wall_openings()
	openings.sort_custom(func(a,b):return float(a.a.x+a.a.y+a.b.x+a.b.y)>float(b.a.x+b.a.y+b.b.x+b.b.y))
	for opening in openings:
		if OpeningArt.hit_opening(self,screen,opening):return int(opening.id)
	return -1


func retain_native_car(at: Vector2, heading: Vector2, tint, oriented: bool) -> bool:
	if use_retained_car_geometry and get_global_transform_with_canvas()==Transform2D.IDENTITY and not oriented and canvas_stream.active and use_native_object_nodes and is_instance_valid(game) and not game.wall_detail and _art_transform==Transform2D(0,_presentation_offset):
		if car_geometry.draw(self,at,int(heading.y),tint):return true
	var callback = Neighborhood.draw_oriented_car.bind(self, Vector2.ZERO, heading, tint) if oriented else Neighborhood.draw_car.bind(self, Vector2.ZERO, int(heading.y), tint)
	return retain_native_world_object(callback, at, ["car", heading, tint, oriented])

func retain_native_world_object(callback: Callable, at: Vector2, shape: Array) -> bool:
	return retain_native_local_object(callback, shape, Transform2D(0, iso(at.x, at.y) + _presentation_offset))

func retain_native_body_group(callback: Callable, shape: Array, placement: Transform2D) -> bool:
	if native_draw_target == null:return false
	var outer = native_draw_target.get_global_transform_with_canvas()
	var basis=outer*placement
	var scalable=NativeDrawNode.can_retain_scalable_body(shape) and is_equal_approx(basis.x.length_squared(),basis.y.length_squared()) and is_zero_approx(basis.x.normalized().dot(basis.y.normalized()))
	var key=[shape,opacity] if scalable else [shape,opacity,outer.x,outer.y]
	native_draw_target.submit_group(self, callback, key, placement)
	return true

func retain_native_local_object(callback: Callable, shape: Array, placement: Transform2D) -> bool:
	if not use_native_object_nodes or not canvas_stream.active:
		return false
	# Godot retains this slot's draw list. The cursor selects a painter-order
	# slot, not a permanent object ID; the appearance key invalidates its paint.
	var order = canvas_stream.cursor
	canvas_stream.cursor += 1
	if not native_object_nodes.has(order):
		var created = NativeDrawNode.new()
		_insert_native_canvas_child(created, order)
		native_object_nodes[order] = created
	var node: NativeDrawNode = native_object_nodes[order]
	_next_objects.append(node)
	node.generation = canvas_stream.frame_id
	node.draw_order = order
	var outer = get_global_transform_with_canvas()
	var appearance = [shape, tile, ui_scale, zoom, outer.x, outer.y, opacity,
		use_cached_heads, head_atlas.texture, use_cached_moving_art, moving_atlas.texture,
		furniture_art.cache_enabled, furniture_art.static_atlas.texture]
	node.configure(self, callback, appearance, placement)
	return true

func _submit_native_world_shape(method: StringName, arguments: Array, placement: Transform2D) -> void:
	var order = canvas_stream.cursor
	canvas_stream.cursor += 1
	var shape: WorldShape = native_world_shapes.get(order)
	if shape == null:
		shape = WorldShape.new()
		_insert_native_canvas_child(shape, order)
		native_world_shapes[order] = shape
	shape.generation = canvas_stream.frame_id
	_next_shapes.append(shape)
	if shape.self_modulate != self_modulate:
		shape.self_modulate = self_modulate
	shape.configure(method, arguments, placement)

var _painter_orders: Array[int] = []
var _painter_index_valid := false
var _placing_child := false

func _children_changed() -> void:
	if not _placing_child:_painter_index_valid=false

# All native child insertions and moves maintain the same sorted index.
# A scene-tree edit outside the presenter invalidates the whole snapshot.
func _ensure_painter_index() -> void:
	if _painter_index_valid and _painter_orders.size()==get_child_count():return
	if not child_order_changed.is_connected(_children_changed):
		child_order_changed.connect(_children_changed)
	_painter_orders.clear()
	for sibling in get_children():
		_painter_orders.append(int(sibling.get_meta(&"native_painter_order",-1)))
	_painter_orders.sort()
	_painter_index_valid=true


func _insert_native_canvas_child(child: Node2D, order: int) -> void:
	_ensure_painter_index()
	var destination := _painter_orders.bsearch(order, false)
	child.set_meta(&"native_painter_order", order)
	_placing_child=true
	add_child(child)
	move_child(child, destination)
	_placing_child=false
	_painter_orders.insert(destination, order)

func _finish_native_objects() -> void:
	# configure() already shows submitted nodes. A consecutive bubble cache hit
	# was visible last frame. Only last frame's set can become hidden now.
	var frame: int = canvas_stream.frame_id
	for shape in _visible_shapes:
		if shape.generation != frame:
			shape.hide()
	for node in _visible_objects:
		if node.generation != frame:
			node.hide()
	_visible_shapes.clear()
	_visible_objects.clear()
	var old_shapes := _visible_shapes
	_visible_shapes = _next_shapes
	_next_shapes = old_shapes
	var old_objects := _visible_objects
	_visible_objects = _next_objects
	_next_objects = old_objects
	if capture_render_contacts:
		for node in native_object_nodes.values():
			if node.visible:render_contacts.append_array(node.contacts)

func paint_native_object(target: Node2D, callback: Callable) -> void:
	# Helpers keep the original geometry and raster stroke rules. Only the
	# draw recipient changes, during this Node2D's native _draw callback.
	var saved_origin = origin
	var saved_presentation_offset = _presentation_offset
	var saved_art_transform = _art_transform
	var saved_use_retained_geometry = use_retained_geometry
	var saved_use_screen_culling = use_screen_culling
	var saved_canvas_stream_active = canvas_stream.active
	var saved_stroke_to_raster = _stroke_to_raster
	var saved_stroke_from_raster = _stroke_from_raster
	var saved_stroke_raster_scale = _stroke_raster_scale
	var saved_dynamic_fills = retained_geometry.use_dynamic_fills
	var saved_native_command_transform = native_command_transform
	var saved_opacity = opacity
	native_draw_target = target
	opacity = target.paint_opacity
	origin = Vector2.ZERO
	_presentation_offset = Vector2.ZERO
	use_retained_geometry = false
	retained_geometry.use_dynamic_fills = false
	use_screen_culling = false
	canvas_stream.active = false
	art_transform(Vector2.ZERO)
	var result = callback.call()
	if result is Dictionary and not result.is_empty():
		_record_contact(target,result)
	origin = saved_origin
	_presentation_offset = saved_presentation_offset
	_art_transform = saved_art_transform
	use_retained_geometry = saved_use_retained_geometry
	use_screen_culling = saved_use_screen_culling
	canvas_stream.active = saved_canvas_stream_active
	_stroke_to_raster = saved_stroke_to_raster
	_stroke_from_raster = saved_stroke_from_raster
	_stroke_raster_scale = saved_stroke_raster_scale
	retained_geometry.use_dynamic_fills = saved_dynamic_fills
	native_command_transform = saved_native_command_transform
	opacity = saved_opacity
	native_draw_target = null

func _present_static_furniture(part: String, d: Dictionary, rotation: int, art_kind: String) -> void:
	var variant=_drawing_furniture_variant(d)
	var body = _paint_furniture_body.bind(part, d, rotation,variant,art_kind)
	var appearance = ["furniture", part, d, rotation, _dining_style(int(d.id),variant), _table_vase_point(int(d.id)) if d.kind=="table" else Vector2.ZERO]
	if art_kind!=d.kind:appearance.append(art_kind)
	if d.kind=="register":appearance.append(CheckoutArt.register_visual_state(self,int(d.id)))
	if not retain_native_local_object(body, appearance, _art_transform):body.call()

func _paint_furniture_body(part:String,d:Dictionary,rotation:int,variant:String,art_kind:String="")->void:
	if basic_sink!=null and d.kind=="sink":
		basic_sink.draw(self,Vector2.ZERO,int(d.rot),1 if part=="sink_foreground" else 0)
		return
	if part=="beverage_foreground":
		if plain_water != null and plain_water.owns(self,int(d.rot),int(d.id)):plain_water.foreground(self,Vector2.ZERO,posmod(int(d.rot),4))
		else:furniture_art.draw_beverage_foreground(self,Vector2.ZERO,int(d.rot))
	elif part=="chair_back":
		if d.kind=="bench":furniture_art.draw_bench_part(self,Vector2.ZERO,rotation,true)
		else:_chair(Vector2.ZERO,rotation,true,_dining_style(int(d.id),variant))
	elif d.kind=="chair": _chair(Vector2.ZERO,_chair_rotation(d),false,_dining_style(int(d.id),variant))
	elif d.kind=="bench":furniture_art.draw_bench_part(self,Vector2.ZERO,_chair_rotation(d),false)
	else: item(art_kind if art_kind!="" else d.kind,Vector2.ZERO,int(d.rot),int(d.id),variant)

func _paint_character_body_part(part: String, species: int, cloth: String, staff: bool, back: bool, profile: bool) -> void:
	var painter = DirectionalCharacter.new()
	painter.a = self
	painter.back = back
	painter.profile = profile
	if part == "torso":painter.draw_torso(species, cloth)
	else:painter.draw_apparel(species, staff)

func draw_scaled_contours(mesh:ArrayMesh,ground:Vector2,scale:float):
	_submit_native_world_shape(&"scaled_contours",[mesh,scale],canvas_stream.transform*Transform2D(0,ground))

func _record_contact(target:Node2D,result:Dictionary)->void:
	var owner_id = target.get_instance_id()
	if not is_nan(target.contact_progress):result["progress"]=target.contact_progress
	result["native_owner"] = owner_id
	target.contacts = [result]
	if capture_render_contacts:
		for index in range(render_contacts.size()-1, -1, -1):
			if render_contacts[index].get("native_owner", -1) == owner_id:
				render_contacts.remove_at(index)
		render_contacts.append(result)
