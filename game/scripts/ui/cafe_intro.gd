extends CanvasLayer
## Startup presentation only. Never writes camera, save, pause or audio state.
const Storefront = preload("res://scripts/rendering/opening_storefront.gd")
var storefront: Storefront
const DURATION = 6.5
const ENTRY_ZOOM = 2.35
const LAND = 8.50
var lens: ColorRect
var framing_room := false
const DESCENT_START = 1.0 # Preserve the original simulation boundary.
const CAMERA_START = 0.6
const LOAD_END = 1.2
var loading_caption: Label
var from_loading = false
var web_boot
var cloud_time = 0.0
var reduced_motion = false
static var shown_this_session = false
var game
var active = false
var preparing = false
var finish_after_preparation = false
var discard_preparation_delta = false
var elapsed = 0.0
var descent = 0.0
var sky_alpha = 1.0
var held = {}
var entry_requested = false
var hud_colors = {}
var hud_alpha = 1.0
var cover: Control
var content_group: Control
var title: TextureRect
var welcome: Label
var title_group: Control
const TITLE_TEXTURE = preload("res://assets/branding/little_leaf_approved_v3.png")
const LEAF = preload("res://assets/effects/opening_leaf.png")
const TITLE_ASPECT = 783.0 / 518.0
var hint: Label
var use_retained_clouds=true
var cloud_meshes={}
var mist: GradientTexture2D

func _prepare_clouds():
	if not reduced_motion:
		# A single feathered texture joins the foreground cloud bank without
		# hard circle intersections. Only its placement changes per frame.
		mist = GradientTexture2D.new()
		mist.width = 128
		mist.height = 128
		mist.fill = GradientTexture2D.FILL_RADIAL
		mist.fill_from = Vector2(.5,.5)
		mist.fill_to = Vector2(1,.5)
		mist.gradient = Gradient.new()
		mist.gradient.offsets = PackedFloat32Array([0,.37,.76,1])
		mist.gradient.colors = PackedColorArray([Color.WHITE,Color(1,1,1,.93),Color(1,1,1,.19),Color(1,1,1,0)])
	for radius in [23.0,32.0,25.0]:
		if cloud_meshes.has(radius):continue
		# Godot 4.6.3's filled circle: 64 segments and a center triangle fan.
		var vertices=PackedVector2Array();var indices=PackedInt32Array()
		var step=PackedFloat32Array([TAU/64.0])[0]
		for i in range(65):vertices.append(Vector2.from_angle(PackedFloat32Array([i*step])[0])*radius)
		vertices.append(Vector2.ZERO)
		for i in range(64):indices.append_array(PackedInt32Array([65,i,i+1]))
		var arrays=[];arrays.resize(Mesh.ARRAY_MAX)
		arrays[Mesh.ARRAY_VERTEX]=vertices;arrays[Mesh.ARRAY_INDEX]=indices
		var mesh=ArrayMesh.new();mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays,[],{},Mesh.ARRAY_FLAG_USE_2D_VERTICES)
		cloud_meshes[radius]=mesh

func start(owner_game):
	game = owner_game
	layer = 100
	game.add_child(self)
	if shown_this_session or "--skip-intro" in OS.get_cmdline_user_args() or game.save_recovery_blocked or game.startup_notice != "":
		return
	shown_this_session = true
	active = true
	reduced_motion = game.compact_ui.hud._reduced_motion_requested()
	if not reduced_motion:
		var exterior = Storefront.new()
		if exterior.matches(game.model):storefront = exterior
	_prepare_clouds()
	for control in game.ui.get_children():
		if control is CanvasItem:hud_colors[control] = control.modulate
	if storefront != null:
		lens = ColorRect.new()
		lens.mouse_filter = Control.MOUSE_FILTER_IGNORE
		lens.hide()
		var shader = Shader.new()
		shader.code = """
shader_type canvas_item;
render_mode unshaded, blend_disabled;
uniform sampler2D room : hint_screen_texture, repeat_disable, filter_linear;
uniform vec2 focus;
uniform float inverse_zoom;
void fragment() {
	vec2 uv = focus + (SCREEN_UV - vec2(0.5)) * inverse_zoom;
	COLOR = vec4(textureLod(room, uv, 0.0).rgb, 1.0);
}
"""
		var mat = ShaderMaterial.new()
		mat.shader = shader
		lens.material = mat
		add_child(lens)
	cover = Control.new()
	content_group = Control.new()
	title_group = Control.new()
	title = TextureRect.new()
	welcome = Label.new()
	hint = Label.new()
	loading_caption = Label.new()
	loading_caption.visible = false
	add_child(cover)
	cover.mouse_filter = Control.MOUSE_FILTER_IGNORE
	cover.draw.connect(_draw_sky)
	cover.add_child(content_group)
	content_group.mouse_filter = Control.MOUSE_FILTER_IGNORE
	content_group.add_child(title_group)
	title_group.mouse_filter = Control.MOUSE_FILTER_IGNORE
	# Artwork and live copy share one fade; the sky keeps its own timeline.
	title.texture = TITLE_TEXTURE
	title.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	title.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	title.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	title.mouse_filter = Control.MOUSE_FILTER_IGNORE
	title_group.add_child(title)
	for label in [welcome, hint, loading_caption]:
		var parent = title_group if label == welcome else content_group
		if label == loading_caption:parent = cover
		parent.add_child(label)
		label.mouse_filter = Control.MOUSE_FILTER_IGNORE
		label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		label.add_theme_font_override("font", game.compact_ui.hud.font_bold)
		label.add_theme_color_override("font_color", Color("735f43"))
	welcome.text = "Welcome to"
	hint.text = "Tap or press Enter to enter · Esc to skip"
	_present()

func begin_loading():
	from_loading = true
	loading_caption.visible = not OS.has_feature("web")
	layout_content(get_viewport().get_visible_rect().size)

func begin_handoff():
	if OS.has_feature("web"):
		# Sample the browser's last painted cloud phase once, before revealing
		# the canvas. The HTML progress element fades independently of input.
		web_boot = JavaScriptBridge.get_interface("LittleLeafBoot")
		if web_boot != null:cloud_time = web_boot.beginIntro()
	_present()

func _sync_web_loading(alpha:float):
	if web_boot == null:return
	web_boot.fadeLoading(alpha)
	if alpha <= 0.0:web_boot = null

func _process(delta):
	if not active:return
	if preparing:
		# No simulation time or catch-up while atlases and HUD are prepared.
		if not reduced_motion:
			cloud_time += clampf(delta,0.0,0.1)
			cover.queue_redraw()
		return
	if discard_preparation_delta:
		discard_preparation_delta = false
		return
	# A suspended tab or frame stall lands immediately instead of trapping input.
	if delta > 1.0 or game.editing or game.settings.visible:
		finish();return
	if not reduced_motion:cloud_time += maxf(delta,0.0)
	# A first tap shortens the remaining hold without jumping the camera
	# or counting any of the truncated hold as service time.
	var step = maxf(delta,0.0)
	if entry_requested and elapsed + step < DESCENT_START:
		step = minf(step*1.5,DESCENT_START-elapsed)
	elapsed += step
	_update_camera()
	_present()
	if elapsed >= (2.25 if reduced_motion else (LAND if storefront != null else DURATION)):finish()

func _update_camera():
	descent = smoothstep(CAMERA_START, DURATION, elapsed)
	sky_alpha = 1.0 - smoothstep(1.4, 4.8, elapsed)
	if reduced_motion:
		descent = 1.0
		sky_alpha = 1.0 - smoothstep(1.2,2.2,elapsed)

func motion_delta(delta: float) -> float:
	# The title hold is not play time. Only the current frame's descending
	# portion advances the world; there is no catch-up after a stall or tab hide.
	if preparing or discard_preparation_delta:return 0.0
	if not is_finite(delta) or delta <= 0.0 or delta > 1.0:return 0.0
	return clampf(elapsed + delta - DESCENT_START, 0.0, delta) if active else delta

func layout_content(view: Vector2):
	cover.size = view
	content_group.size = view
	content_group.modulate.a = 1.0 - smoothstep(1.5, 3.25, elapsed)
	if reduced_motion:content_group.modulate.a = 1.0 - smoothstep(1.2,2.0,elapsed)
	var lift = 0.0 if reduced_motion else smoothstep(1.8,4.3,elapsed) * view.y * .36
	content_group.position = Vector2(0,-lift)
	if from_loading:
		welcome.modulate.a = smoothstep(.12,.94,elapsed)
		hint.modulate.a = smoothstep(1.15,1.55,elapsed)
		loading_caption.modulate.a = 1.0 - smoothstep(.1,LOAD_END,elapsed)
		_sync_web_loading(loading_caption.modulate.a)
		loading_caption.position = Vector2(8,view.y*.83-20)
		loading_caption.size = Vector2(view.x-16,40)
		loading_caption.add_theme_font_size_override("font_size",14 if view.y < 480 else 16)
	# Match the accepted portrait composition; cap by height for short landscapes.
	var width = minf(minf(view.x * 783.0 / 853.0, 620.0), view.y * .60 * TITLE_ASPECT)
	var art_size = Vector2(width, width / TITLE_ASPECT)
	title_group.position = Vector2((view.x - width) * .5, view.y * .428 - art_size.y * .5)
	title_group.size = art_size
	title.position = Vector2.ZERO
	title.size = art_size
	welcome.position = Vector2(-title_group.position.x, -18)
	welcome.size = Vector2(view.x, 34)
	welcome.add_theme_font_size_override("font_size", 18 if view.x < 700 else 24)
	hint.position = Vector2(16, view.y - 58 + lift)
	hint.size = Vector2(maxf(0, view.x - 32), 40)
	hint.add_theme_font_size_override("font_size", 12 if view.x < 700 else 14)

func _restore_room():
	if is_instance_valid(lens):lens.hide()
	framing_room = false

# Behind a fully opaque street, keep service and animation clocks running,
# but skip submitting the hidden restaurant. Resume before the light clears.
var hid_world := false

func _occlude_world(covered: bool):
	if covered:
		if not hid_world and game.illustration.visible:
			hid_world = true
			game.illustration.hide()
	elif hid_world:
		hid_world = false
		if is_instance_valid(game) and is_instance_valid(game.illustration):
			game.illustration.show()
			game.illustration.queue_redraw()

func _exit_tree():
	_occlude_world(false)
	_restore_room()

func _frame_room():
	if lens == null or reduced_motion or elapsed < 6.18 or elapsed >= 7.82:
		_restore_room()
		return
	var viewport = get_viewport()
	var size = viewport.get_visible_rect().size
	if size.x <= 0 or size.y <= 0:return
	var reveal = 1.0-smoothstep(6.69,7.82,elapsed)
	var zoom = pow(ENTRY_ZOOM,reveal)
	var focal = viewport.canvas_transform * game.illustration.iso(6.3,2.75,16.0) / size
	var edge = Vector2.ONE*(.5/zoom)
	var focus = Vector2(.5,.5).lerp(focal,reveal).clamp(edge,Vector2.ONE-edge)
	lens.size = size
	lens.material.set_shader_parameter("focus",focus)
	lens.material.set_shader_parameter("inverse_zoom",1.0/zoom)
	lens.show()
	framing_room = true

func _present():
	_occlude_world(storefront != null and not reduced_motion and elapsed >= 1.25 and elapsed < 6.05)
	_frame_room()
	layout_content(get_viewport().get_visible_rect().size)
	# Keep the toolbar out of the narrow opening between the door panels.
	var hud_start = 7.82 if storefront != null else 4.8
	_fade_hud(smoothstep(1.75,2.25,elapsed) if reduced_motion else smoothstep(hud_start,LAND if storefront != null else DURATION,elapsed))
	cover.queue_redraw()

func cloud_center(spot:Vector2,view:Vector2) -> Vector2:
	if reduced_motion:return spot * view
	var speed = .65 + spot.y
	var drift = sin(cloud_time * .42 * speed) * 26.0
	return spot * view + Vector2(drift,-descent * view.y * speed)

# A curved opening in the cloud bank reveals only the live game below.
func _draw_cloud_bank(view: Vector2):
	if elapsed < 1.25 or reduced_motion:
		cover.draw_rect(Rect2(Vector2.ZERO,view),Color(.80,.89,.91,sky_alpha))
		return
	var travel = smoothstep(1.25,5.1,elapsed)
	var light = smoothstep(1.25,2.7,elapsed) * (1.0-smoothstep(3.4,4.85,elapsed))
	var edge = view.y * (1.09-1.64*travel)
	var sky = Color(.80,.89,.91)
	var cream = sky.lerp(Color("fff2cd"),.73*light)
	var top = edge - view.y*.50
	if top>0:cover.draw_rect(Rect2(0,0,view.x,top),sky)
	# Keep a translucent edge over the street. No second scenery layer.
	for i in 2:
		var y = top if i==0 else edge
		var bottom = edge if i==0 else edge+view.y*.34
		var a = sky if i==0 else cream
		var b = cream if i==0 else Color(cream,0)
		cover.draw_polygon(PackedVector2Array([Vector2(0,y),Vector2(view.x,y),Vector2(view.x,bottom),Vector2(0,bottom)]),PackedColorArray([a,a,b,b]))
	var sun = Vector2(view.x*.69,edge-view.y*.17)
	var radius = minf(view.y,view.x)*.42
	var glow = Vector2.ONE*radius
	cover.draw_texture_rect(mist,Rect2(sun-glow,glow*2),false,Color(1,.95,.69,light*.78))
	cover.draw_circle(sun,radius*.122,Color(1,1,.88,light*.91))
	for layer in 2:
		for i in 11:
			var u = i*.10
			var wave = sin(u*12+layer*4)+.6*cos(u*19)
			var arc = absf(u-.5)*.36
			var drift = (.5-u)*travel*.32
			var x = view.x * (u + (drift if layer==0 else -drift))
			var y = edge+view.y*(arc+.042*wave+.03+layer*(.29-.40*travel))
			var extent = Vector2(view.x*.19,view.y*(.17+.027*wave))
			var tint = Color(.95,.98,1,.64*light) if layer==0 else Color(1,1,.93,.75*light)
			cover.draw_texture_rect(mist,Rect2(Vector2(x,y)-extent,extent*2),false,tint)

func _draw_leaf(view:Vector2):
	if reduced_motion or elapsed<1.25 or elapsed>=5.0:return
	var t = (elapsed-1.25)/3.75
	var start = title_group.position.x+title_group.size.x*.90
	var x = lerpf(start,view.x*.30,smoothstep(.17,.63,t))
	x += view.x*(.095*sin(TAU*t)+.26*smoothstep(.58,1.0,t))
	var y = view.y*(.52+.27*sin(PI*t)-.68*t*t+.06*sin(2*TAU*t))
	var size = minf(view.x*.20,view.y*.154)*(.38 + .81*smoothstep(.08,.81,t))
	var alpha = smoothstep(0,.12,t)*(1.0-smoothstep(.80,1.0,t))
	var angle = .48+1.05*sin(TAU*t+.7)+.26*cos(2*TAU*t)
	cover.draw_set_transform(Vector2(x,y),angle)
	# Sample by elapsed time. A single opaque pose avoids crossfade flicker.
	var pose = roundi(17.5+17.49*sin(t*TAU*1.64-.55))
	var tile = Vector2(pose%6,floori(pose/6.0))*128
	var dest = Rect2(-Vector2.ONE*size*.5,Vector2.ONE*size)
	cover.draw_texture_rect_region(LEAF,dest,Rect2(tile,Vector2(128,128)),Color(1,1,1,alpha))
	cover.draw_set_transform(Vector2.ZERO,0)

func _draw_sky():
	if storefront != null and not reduced_motion and elapsed>=1.25:
		if elapsed>=Storefront.END:
			if elapsed<7.12:storefront.light(cover,Rect2(Vector2.ZERO,cover.size),elapsed)
			return
		var screen = cover.size
		storefront.draw(cover,screen,elapsed,mist,game.compact_ui.hud.font_bold)
		if elapsed<4.8:
			_draw_cloud_bank(screen)
			_draw_distant_clouds(screen)
		var stem = title_group.position+content_group.position+title_group.size*Vector2(.94,.805)
		storefront.draw_leaf(cover,screen,elapsed,stem)
		return
	if sky_alpha <= 0.0 and (reduced_motion or elapsed>=5.0):return
	var view = cover.size
	_draw_cloud_bank(view)
	_draw_distant_clouds(view)
	_draw_leaf(view)

func _draw_distant_clouds(view:Vector2):
	for spot in [Vector2(.16,.18), Vector2(.78,.23), Vector2(.60,.68)]:
		var center = cloud_center(spot,view)
		for cloud in [Vector3(-26,4,23), Vector3(0,0,32), Vector3(30,6,25)]:
			var at=center+Vector2(cloud.x,cloud.y);var tint=Color(1,1,.98,sky_alpha*.42)
			if use_retained_clouds:cover.draw_mesh(cloud_meshes[float(cloud.z)],null,Transform2D(0,at),tint)
			else:cover.draw_circle(at,cloud.z,tint)

func render_offset(view: Vector2) -> Vector2:
	if storefront != null and elapsed>=5.38:return Vector2.ZERO
	return Vector2(0, view.y * 1.35 * (1.0 - descent)) if active and not reduced_motion else Vector2.ZERO

func handle_input(event) -> bool:
	var token = ""
	var pressed = false
	if event is InputEventScreenTouch:
		token = "touch_%s" % event.index;pressed = event.pressed
	elif event is InputEventMouseButton:
		token = "mouse_%s" % event.button_index;pressed = event.pressed
	elif event is InputEventKey:
		token = "key_%s" % event.keycode;pressed = event.pressed
	elif event is InputEventJoypadButton:
		token = "pad_%s" % event.button_index;pressed = event.pressed
	if token != "" and held.has(token):
		if not pressed:held.erase(token)
		return true
	# Touch-to-mouse emulation belongs to the same skip gesture.
	if event is InputEventMouseButton and event.device == InputEvent.DEVICE_ID_EMULATION and held.has("touch_skip"):
		if not event.pressed:held.erase("touch_skip")
		return true
	if not active:return false
	if preparing:
		if token != "" and pressed:
			held[token] = true
			if event is InputEventScreenTouch:held["touch_skip"] = true
		return true
	if token != "" and pressed:
		if event is InputEventKey and event.echo:return true
		var skip = (event is InputEventKey and event.keycode == KEY_ESCAPE) or (event is InputEventJoypadButton and event.button_index == JOY_BUTTON_B)
		var enter = event is InputEventScreenTouch or (event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT) or (event is InputEventKey and event.keycode in [KEY_ENTER, KEY_KP_ENTER, KEY_SPACE]) or (event is InputEventJoypadButton and event.button_index == JOY_BUTTON_A)
		if not skip and not enter:return true
		# A second finger or simultaneous button is part of the held gesture,
		# not an independent request to skip. Escape/B remains explicit skip.
		var another_held = false
		for key in held:
			if key != "touch_skip":another_held = true
		held[token] = true
		if event is InputEventScreenTouch:held["touch_skip"] = true
		if skip:finish()
		elif not another_held:
			if entry_requested:finish()
			else:
				entry_requested = true
				# Only shorten the non-playing title hold. Never catch simulation
				# up or jump over a descent already in progress. The trusted event
				# can unlock browser audio normally; it does not prove audibility.
				if not from_loading:elapsed = maxf(elapsed, DESCENT_START)
				_update_camera()
				hint.text = "Tap again or press Esc to skip"
				_present()
	return true

func finish():
	if not active:return
	if preparing:
		finish_after_preparation = true
		return
	active = false
	_occlude_world(false)
	_restore_room()
	_sync_web_loading(0.0)
	descent = 1.0
	cover.hide()
	_fade_hud(1.0)
	game.illustration.update_projection()
	game.illustration.queue_redraw()
	# Keep held releases owned until they arrive; a skip cannot click the cafe.

func _fade_hud(alpha: float):
	hud_alpha = alpha
	for control in hud_colors:
		if is_instance_valid(control):
			var color: Color = hud_colors[control]
			color.a *= alpha
			control.modulate = color
