extends CanvasLayer
## Startup presentation only. Never writes camera, save, pause or audio state.
const DURATION = 6.5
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
	_prepare_clouds()
	for control in game.ui.get_children():
		if control is CanvasItem:hud_colors[control] = control.modulate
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
	if elapsed >= (2.25 if reduced_motion else DURATION):finish()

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

func _present():
	layout_content(get_viewport().get_visible_rect().size)
	_fade_hud(smoothstep(1.75,2.25,elapsed) if reduced_motion else smoothstep(4.8, DURATION, elapsed))
	cover.queue_redraw()

func cloud_center(spot:Vector2,view:Vector2) -> Vector2:
	if reduced_motion:return spot * view
	var speed = .65 + spot.y
	var drift = sin(cloud_time * .42 * speed) * 26.0
	return spot * view + Vector2(drift,-descent * view.y * speed)

# A shallow skyline slides past the camera. An opaque upper sky and a
# feathered lower edge keep the distant roofs off the playable street.
func _slope(u:float) -> float:
	return -.055*cos(6.6*u-1.1) + .024*sin(11*u)

func _draw_horizon(view: Vector2):
	if elapsed < 1.25 or reduced_motion:
		cover.draw_rect(Rect2(Vector2.ZERO,view),Color(.80,.89,.91,sky_alpha))
		return
	var t = smoothstep(1.25,5.35,elapsed)
	var alpha = smoothstep(1.25,2.38,elapsed) * (1.0-smoothstep(3.55,4.55,elapsed))
	var unit = minf(view.x / 1000.0,view.y / 620.0)
	var horizon = view.y * (.94-1.65*t)
	var street = horizon + view.y*(.285-.37*t)
	var edge = street + view.y*.10
	var sky = Color(.80,.89,.91)
	if edge>0:cover.draw_rect(Rect2(0,0,view.x,edge),sky)
	var foot = edge+view.y*.30
	if foot<=0:return
	cover.draw_polygon(PackedVector2Array([Vector2(0,edge),Vector2(view.x,edge),Vector2(view.x,foot),Vector2(0,foot)]),PackedColorArray([sky,sky,Color(sky,0),Color(sky,0)]))
	var sun = Vector2(view.x*.77,horizon-50*unit)
	var glow = Vector2.ONE * 180 * unit
	cover.draw_texture_rect(mist,Rect2(sun-glow,glow*2),false,Color(1,.94,.69,alpha*.52))
	cover.draw_circle(sun,33*unit,Color(1,.96,.76,alpha*.91))
	for layer in 3:
		var points = PackedVector2Array()
		var colors = PackedColorArray()
		var tint = [Color("91b8b6"),Color("78a69c"),Color("789971")][layer]
		for i in 49:
			var u = i / 48.0
			var wave = sin(u*12+layer*3)*.048 + cos(u*21+layer*2)*.026
			var y = lerpf(horizon,street,layer*.50) + view.y*wave
			if layer==2:y = street + view.y*_slope(u) - 14*unit
			points.append(Vector2(view.x*u,y))
			colors.append(Color(tint,alpha*.89))
		for x in [view.x,0]:
			points.append(Vector2(x,street+view.y*.29))
			colors.append(Color(tint,0))
		cover.draw_polygon(points,colors)
	for k in 19:
		var x = (k+.5)*view.x/19.0
		var base = street + view.y*_slope(x/view.x) + sin(k*1.37)*9*unit
		var h = (23+posmod(17*k,27))*unit
		var center = Vector2(x,base)
		var foliage = Color("759885") if k%3 else Color("91a678")
		cover.draw_circle(center-Vector2(0,h*.6),h*.65,Color(foliage,alpha*.80))
		cover.draw_circle(center+Vector2(h*.42,-h*.42),h*.45,Color(foliage,alpha*.80))
	for k in 7:
		var x = [.045,.215,.32,.42,.67,.755,.95][k]*view.x
		var y = street + view.y*_slope(x/view.x) + (k%3)*6*unit
		cover.draw_set_transform(Vector2(x,y),0,Vector2.ONE*unit)
		var roof = Color("b37a59") if k%2 else Color("667f78")
		var tower = k == 1
		var w = 17 if tower else 25+k%3*5
		var h = 94 if tower else 30+k%3*8
		cover.draw_rect(Rect2(-w,-h,2*w,h),Color("f0d8ac",alpha))
		cover.draw_rect(Rect2(w*.48,-h,w*.52,h),Color("d8b08a",alpha))
		if not tower:
			cover.draw_rect(Rect2(-w+6,-h-25,7,26),Color("a77863",alpha))
		var peak = -h-(43 if tower else 19)
		cover.draw_colored_polygon(PackedVector2Array([Vector2(-w-6,-h),Vector2(-w*.65,peak) if not tower else Vector2(0,peak),Vector2(w*.6,peak) if not tower else Vector2(w+1,-h-8),Vector2(w+6,-h)]),Color(roof,alpha))
		cover.draw_line(Vector2(-w-5,-h),Vector2(w+5,-h),Color("685846",alpha),2)
		if tower:
			cover.draw_line(Vector2(0,peak),Vector2(0,peak-11),Color("725d44",alpha),2)
			cover.draw_circle(Vector2(0,peak-12),3,Color("e5ae59",alpha))
			cover.draw_circle(Vector2(0,-73),12,Color("82725c",alpha))
			cover.draw_circle(Vector2(0,-73),10,Color("fff2cd",alpha))
			cover.draw_polyline(PackedVector2Array([Vector2(-4,-76),Vector2(0,-73),Vector2(3,-80)]),Color("665949",alpha),2)
		else:
			for i in [-1,0,1]:
				cover.draw_rect(Rect2(i*18-4,-h+8,8,12),Color("8c866d",alpha))
				cover.draw_rect(Rect2(i*18-3,-h+9,6,9),Color("fbe8b5",alpha))
			if k in [2,5]:
				for n in 8:
					cover.draw_rect(Rect2(-w+n*w*.25,-h+20,w*.25,6),Color("cf8664" if n%2 else "fff2d9",alpha))
		cover.draw_set_transform(Vector2.ZERO)
	# A low belt of treetops masks the bases of the houses.
	for i in 38:
		var u = i/37.0
		var at = Vector2(view.x*u,street+view.y*_slope(u)+(9+sin(i*2.4)*7)*unit)
		var radius = (14+posmod(i*7,19))*unit
		cover.draw_circle(at,radius,Color("789b78" if i%3 else "99b37c",alpha*.88))
	# Soft foreground mist across the change from elevation to isometric view.
	for i in 14:
		var u = i/13.0
		var center = Vector2(view.x*u,street+view.y*(.13+.032*sin(u*15+t*5)))
		var extent = Vector2(view.x*.14,view.y*(.13+.04*cos(i*3.6+t)))
		cover.draw_texture_rect(mist,Rect2(center-extent,extent*2),false,Color(.96,.98,.91,alpha*.82))

func _draw_sky():
	if sky_alpha <= 0.0:return
	var view = cover.size
	_draw_horizon(view)
	# Soft procedural clouds; no external asset or video dependency.
	for spot in [Vector2(.16,.18), Vector2(.78,.23), Vector2(.60,.68)]:
		var center = cloud_center(spot,view)
		for cloud in [Vector3(-26,4,23), Vector3(0,0,32), Vector3(30,6,25)]:
			var at=center+Vector2(cloud.x,cloud.y);var tint=Color(1,1,.98,sky_alpha*.42)
			if use_retained_clouds:cover.draw_mesh(cloud_meshes[float(cloud.z)],null,Transform2D(0,at),tint)
			else:cover.draw_circle(at,cloud.z,tint)

func render_offset(view: Vector2) -> Vector2:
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
