extends CanvasLayer
## Startup presentation only. Never writes camera, save, pause or audio state.
const DURATION = 6.5
const DESCENT_START = 1.0
static var shown_this_session = false
var game
var active = false
var preparing = false
var motion
var trace_path
var bake_clock
var bake_frame := 0
var use_pack := false
var web_active := false
var draw_suspended := false
var last_view := Vector2.ZERO
var tap: AudioStreamPlayer
var tapped := false
var sign_pivot := Vector2.ZERO
var sign_rotation := 0.0
var label_alpha := 1.0
const WEB_DURATION = 8.36
const TRACK = "cloverlight-phrasefix-r3"

func _load_motion():
	if not OS.has_feature("web") or game.compact_ui.hud._reduced_motion_requested():return
	var base = "res://web/leaf/"
	if not FileAccess.file_exists(base+"entry.js"):return
	JavaScriptBridge.eval(FileAccess.get_file_as_string(base+"entry.js"),true)
	var args = OS.get_cmdline_user_args()
	if game.fresh_start and "--fresh-review" in args and ("--review-pack" in args or "--bake-opening" in args):
		game.save_writes_suppressed = true
	if game.fresh_start and game.save_writes_suppressed and "--bake-opening" in args and JavaScriptBridge.eval("!!window.bakeClock"):
		bake_clock = JavaScriptBridge.get_interface("bakeClock")
	if JavaScriptBridge.eval("!!window.trackOpening"):trace_path = JavaScriptBridge.get_interface("trackOpening")
	motion = JavaScriptBridge.get_interface("LittleLeafMotion")
	if motion != null:
		motion.prepare(Marshalls.raw_to_base64(FileAccess.get_file_as_bytes(base+"leaf.bin")),FileAccess.get_file_as_string(base+"atlas.json"))

func _sign(view:Vector2) -> Vector3:
	var rect:Rect2 = game.business_button.get_global_rect()
	var scale = minf(rect.size.x/120.0,rect.size.y/84.0)
	var center = rect.get_center() + Vector2(-1,8)*scale
	return Vector3(center.x/view.x,center.y/view.y,scale/view.x)

func start_web():
	if motion == null:return
	last_view = get_viewport().get_visible_rect().size
	var a = _sign(last_view)
	web_active = motion.begin(a.x,a.y,a.z) == true
	if not web_active:
		_release_web()
		return
	if game.fresh_start and game.save_writes_suppressed and game.model.operating_open and "--review-pack" in OS.get_cmdline_user_args() and last_view==Vector2(1360,880):
		use_pack = motion.createScene()==true
	if use_pack:
		RenderingServer.frame_post_draw.connect(_start_pack,CONNECT_ONE_SHOT)
	# Warm the settled camera under the opaque sky before live drawing resumes.
	if game.illustration.background_cache.has_method("prepare_opening"):
		game.illustration.background_cache.prepare_opening(self, use_pack)
		game.illustration.queue_redraw()
	cover.hide()
	sign_pivot = game.business_button.pivot_offset
	sign_rotation = game.business_button.rotation
	label_alpha = game.compact_ui.business_state.self_modulate.a
	tap = AudioStreamPlayer.new()
	tap.bus = "SFX"
	tap.stream = game.settings_controls.effects.get("place")
	tap.volume_db = -12.0
	tap.pitch_scale = 1.04
	add_child(tap)
	if game.settings_controls.music_track=="automatic" and game.music_enabled and not game.music_transport_paused and game.music_available.get(TRACK,false):
		game._switch_music(TRACK)
		if game.audio_players.has(TRACK):
			if is_instance_valid(game.music_tween):game.music_tween.kill()
			game._finish_music_crossfade(TRACK)
			game.audio_players[TRACK].play(0.02)
			game.audio_players[TRACK].volume_db = -22.6

func _start_pack():
	if not web_active or motion==null:return
	if RenderingServer.render_loop_enabled:
		RenderingServer.render_loop_enabled = false
		draw_suspended = true
	motion.align()

func _web_frame():
	var view = get_viewport().get_visible_rect().size
	if view != last_view:
		if use_pack:finish();return
		last_view = view
		var a = _sign(view)
		motion.resize(a.x,a.y,a.z)
	var t = float(motion.time())
	if bake_clock!=null:
		bake_frame += 1
		t = bake_frame/60.0
		bake_clock.step(bake_frame)
	elapsed = t
	if trace_path!=null:
		var art = game.illustration
		var cache = art.background_cache
		trace_path.sample(t,cache.bake_count,cache.cached_floor,art.road_traffic.cars[3].position.y,art.street_pedestrians.walkers[16].position.y,cache.terrain_quad.is_valid(),cache.rebuilds,art.ground_art.floor_rebuilds)
	descent = smoothstep(2.82,5.82,t)
	# The sky is opaque until the ground comes into view. Keep simulation
	# and sound active but do not submit a fully hidden WebGL framebuffer.
	if (use_pack or t<2.70) and not draw_suspended and RenderingServer.render_loop_enabled:
		RenderingServer.render_loop_enabled = false
		draw_suspended = true
	if t>=2.70 and not use_pack:_resume_draw()
	var alpha = smoothstep(6.00,6.66,t)
	if alpha!=hud_alpha:_fade_hud(alpha)
	var beat = maxf(0,t-6.9)
	var swing = exp(-5.1*beat)*sin(15*beat)*(1.0-smoothstep(.81,1.13,beat))
	if game.compact_ui.hud.sign_art.visible:
		var button = game.business_button
		button.pivot_offset = button.size*.5
		button.rotation = .082*swing
		game.compact_ui.business_state.self_modulate.a = smoothstep(.08,.38,t-6.9)
	if not tapped and t>=6.875:
		tapped = true
		if t<7.32 and game.settings_controls.sfx_enabled and not game.browser_suspended:tap.play(.12)
	if game.music_state==TRACK and game.audio_players.has(TRACK) and not game.music_transport_paused and game.settings_controls.music_track=="automatic":
		var gain = .42+.14*smoothstep(.12,1.2,t)-.13*smoothstep(6.62,6.9,t)+.37*smoothstep(6.97,7.39,t)
		game.audio_players[TRACK].volume_db = -17.0+linear_to_db(gain/.8)
	if (bake_clock==null and t>=WEB_DURATION) or bake_frame>502:finish()

func _resume_draw():
	if draw_suspended:
		RenderingServer.render_loop_enabled = true
		draw_suspended = false

func _release_web():
	_resume_draw()
	if motion!=null:
		var cache = game.illustration.background_cache
		var landed = elapsed >= WEB_DURATION and last_view == get_viewport().get_visible_rect().size
		if cache.has_method("end_opening"):
			if not landed:
				cache.end_opening(game.illustration)
			elif not use_pack:
				# Keep the projection until a camera or floor change.
				cache.settled_review = true
		motion.stop()
		motion = null
	if web_active:
		game.business_button.rotation = sign_rotation
		game.business_button.pivot_offset = sign_pivot
		game.compact_ui.business_state.self_modulate.a = label_alpha
		if game.music_state==TRACK and game.audio_players.has(TRACK):game.audio_players[TRACK].volume_db = -17.0
		web_active = false
	if is_instance_valid(tap):tap.queue_free()

func _exit_tree():
	_resume_draw()
	if motion!=null:motion.stop()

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

func _prepare_clouds():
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
	_load_motion()
	_prepare_clouds()
	for control in game.ui.get_children():
		if control is CanvasItem:hud_colors[control] = control.modulate
	cover = Control.new()
	content_group = Control.new()
	title_group = Control.new()
	title = TextureRect.new()
	welcome = Label.new()
	hint = Label.new()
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
	for label in [welcome, hint]:
		(title_group if label == welcome else content_group).add_child(label)
		label.mouse_filter = Control.MOUSE_FILTER_IGNORE
		label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		label.add_theme_font_override("font", game.compact_ui.hud.font_bold)
		label.add_theme_color_override("font_color", Color("735f43"))
	welcome.text = "Welcome to"
	hint.text = "Tap or press Enter to enter · Esc to skip"
	_present()

func _process(delta):
	if not active or preparing:return
	if discard_preparation_delta:
		discard_preparation_delta = false
		return
	# A suspended tab or frame stall lands immediately instead of trapping input.
	if delta > 1.0 or game.editing or game.settings.visible:
		finish();return
	if web_active:
		_web_frame()
		return
	elapsed += maxf(delta, 0.0)
	descent = smoothstep(DESCENT_START, DURATION, elapsed)
	sky_alpha = 1.0 - smoothstep(1.4, 4.8, elapsed)
	_present()
	if elapsed >= DURATION:finish()

func motion_delta(delta: float) -> float:
	# The title hold is not play time. Only the current frame's descending
	# portion advances the world; there is no catch-up after a stall or tab hide.
	if preparing or discard_preparation_delta:return 0.0
	if not is_finite(delta) or delta <= 0.0 or delta > 1.0:return 0.0
	if bake_clock!=null and active:return 1.0/60.0 if bake_frame>=60 else 0.0
	return clampf(elapsed + delta - DESCENT_START, 0.0, delta) if active else delta

func _present():
	var view = get_viewport().get_visible_rect().size
	cover.size = view
	content_group.size = view
	content_group.modulate.a = 1.0 - smoothstep(1.5, 3.9, elapsed)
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
	hint.position = Vector2(16, view.y - 58)
	hint.size = Vector2(maxf(0, view.x - 32), 40)
	hint.add_theme_font_size_override("font_size", 12 if view.x < 700 else 14)
	_fade_hud(smoothstep(4.8, DURATION, elapsed))
	cover.queue_redraw()

func _draw_sky():
	var view = cover.size
	cover.draw_rect(Rect2(Vector2.ZERO, view), Color(.80, .89, .91, sky_alpha))
	# Soft procedural clouds; no external asset or video dependency.
	for spot in [Vector2(.16,.18), Vector2(.78,.23), Vector2(.60,.68)]:
		var center = spot * view - Vector2(0, descent * view.y * .35)
		for cloud in [Vector3(-26,4,23), Vector3(0,0,32), Vector3(30,6,25)]:
			var at=center+Vector2(cloud.x,cloud.y);var tint=Color(1,1,.98,sky_alpha*.42)
			if use_retained_clouds:cover.draw_mesh(cloud_meshes[float(cloud.z)],null,Transform2D(0,at),tint)
			else:cover.draw_circle(at,cloud.z,tint)

func render_offset(view: Vector2) -> Vector2:
	return Vector2(0, view.y * (1.16 if web_active else 1.35) * (1.0 - descent)) if active else Vector2.ZERO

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
				if web_active:return true
				elapsed = maxf(elapsed, DESCENT_START)
				descent = smoothstep(DESCENT_START, DURATION, elapsed)
				sky_alpha = 1.0 - smoothstep(1.4, 4.8, elapsed)
				hint.text = "Tap again or press Esc to skip"
				_present()
	return true

func finish():
	if not active:return
	if preparing:
		finish_after_preparation = true
		return
	_release_web()
	active = false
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
