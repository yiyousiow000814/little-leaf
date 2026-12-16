extends SceneTree
## Logic/projection checks only. Native rendering and real audio remain separate.
const Main = preload("res://scripts/main.gd")
const Intro = preload("res://scripts/ui/cafe_intro.gd")
class ProbedMain extends Main:
	var service_seconds=0.0
	var staff_seconds=0.0
	var autosave_calls=0
	func _tick_live_service(delta:float):
		service_seconds+=delta
		super(delta)
	func _animate_staff(delta:float, guests_synced:bool=false):
		staff_seconds+=delta
		super(delta,guests_synced)
	func _autosave():
		autosave_calls+=1

var checks = 0
var failures = []
var game
var view: SubViewport
var result_path = OS.get_environment("LL_INTRO_RESULT")
var minimum_landscape_size = Vector2i.ZERO

func _initialize(): run.call_deferred()

func check(ok, label):
	checks += 1
	if not ok:
		failures.append(label)
		printerr("FAIL ", label)

func audio_preferences()->Dictionary:
	var settings=game.settings_controls
	return {"paused":game.paused,"music_enabled":game.music_enabled,"transport_paused":game.music_transport_paused,"selection":settings.music_track,"bgm_enabled":settings.bgm_enabled,"sfx_enabled":settings.sfx_enabled,"bgm_volume":settings.bgm_volume,"sfx_volume":settings.sfx_volume}

func fresh_intro():
	game.cafe_intro.finish()
	Intro.shown_this_session = false
	var intro = Intro.new()
	intro.start(game)
	game.cafe_intro = intro
	return intro

func visible_alpha(item: CanvasItem) -> float:
	if not item.is_visible_in_tree():return 0.0
	var alpha = item.self_modulate.a
	var ancestor = item
	while ancestor is CanvasItem:
		alpha *= ancestor.modulate.a
		ancestor = ancestor.get_parent()
	return alpha

func check_restored(intro, label):
	check(not intro.active and intro.hud_alpha == 1.0, label + " releases intro and HUD")
	check(not intro.cover.visible, label + " hides overlay")
	for item in [intro.title, intro.welcome, intro.hint]:
		check(visible_alpha(item) == 0.0, label + " hides artwork and both text lines")
	check(intro.render_offset(view.size) == Vector2.ZERO, label + " has no presentation offset")
	for control in intro.hud_colors:
		if is_instance_valid(control):
			check(control.modulate.is_equal_approx(intro.hud_colors[control]), label + " restores HUD child " + str(control.name))

func check_live_motion_guards():
	var intro=fresh_intro()
	intro.elapsed=.9
	check(is_equal_approx(intro.motion_delta(.2),.1), "boundary frame advances only its descending portion")
	intro.elapsed=2.0
	for delta in [0.0,-1.0,1.01,300.0,INF,NAN]:
		check(intro.motion_delta(delta)==0.0, "invalid/stalled elapsed time never catches up during descent")
	var before_service=game.service_seconds
	var before_staff=game.staff_seconds
	var before_animation=game.animation_time
	var before_street=game.illustration.street_pedestrians.walkers.duplicate(true)
	for reason in ["paused","editing","recovery","viewport","background"]:
		game.paused=reason=="paused"
		game.editing=reason=="editing"
		game.save_recovery_blocked=reason=="recovery"
		game.compact_ui.viewport_too_small=reason=="viewport"
		game.browser_suspended=reason=="background"
		game._process(.25)
		game.illustration._process(.25)
		check(game.service_seconds==before_service and game.staff_seconds==before_staff and game.animation_time==before_animation, reason+" prevents live simulation during intro")
		check(game.illustration.street_pedestrians.walkers==before_street, reason+" prevents ambient intro movement")
	game.paused=false;game.editing=false;game.save_recovery_blocked=false
	game.compact_ui.viewport_too_small=false;game.browser_suspended=false
	game._resume_frame=Engine.get_process_frames()+1
	game._process(300.0);game.illustration._process(300.0)
	check(game.service_seconds==before_service and game.animation_time==before_animation and game.illustration.street_pedestrians.walkers==before_street, "first resumed frame discards background elapsed time")
	game._resume_frame=-1

	game._process(.25);game.illustration._process(.25)
	check(is_equal_approx(game.service_seconds-before_service,.25) and is_equal_approx(game.staff_seconds-before_staff,.25), "descent advances normal time once without double ticking")
	check(is_equal_approx(game.animation_time-before_animation,.25), "character clock remains presentation-rate")

	var held_timer=game.save_timer
	game.save_timer=100.0
	game._process(.25)
	check(game.autosave_calls==0 and game.save_timer==100.0, "even an already-due autosave waits until descent completes")
	game.save_timer=held_timer
	var previous_origin=game.illustration.origin
	var previous_tile=game.illustration.tile
	game.illustration.origin=Vector2(300,300)
	game.illustration.tile=Vector2(10,5)
	var road_time=game.illustration.road_traffic.elapsed
	var bus_time=game.illustration.bus_stop_pedestrians.elapsed
	game.illustration._update_street_pedestrians(.25)
	check(game.illustration.road_traffic.elapsed>road_time, "visible road traffic remains live in the descending scene")
	check(game.illustration.bus_stop_pedestrians.elapsed>bus_time, "visible bus-stop people remain live in the descending scene")
	game.illustration.origin=previous_origin;game.illustration.tile=previous_tile
	# A generated visitor provides live position evidence, independent of arrival cadence.
	game.model._spawn_customer()
	var visitors=game.model.visual_customers()
	check(not visitors.is_empty(), "generated moving guest is available during reveal")
	if not visitors.is_empty():
		var visitor=visitors[-1]
		var position=Vector2(visitor.x,visitor.z)
		game._process(.25);game.illustration._process(.25)
		check(Vector2(visitor.x,visitor.z)!=position, "restaurant visitor keeps walking while camera descends")
	intro.finish()
	before_service=game.service_seconds
	game._process(.25)
	check(is_equal_approx(game.service_seconds-before_service,.25), "arrival resumes normal processing once with no accumulated catch-up")
	# Seed in-progress service, as in a returning cafe, without using a player save.
	var walking_worker={}
	for frame in range(900):
		game._tick_live_service(.1);game._animate_staff(.1)
		for worker in game.staff_states:
			if worker.job_kind!="" and int(worker.index)<worker.path.size():walking_worker=worker;break
		if not walking_worker.is_empty():break
	check(not walking_worker.is_empty(), "generated in-progress staff trip is available for returning-cafe reveal")
	if not walking_worker.is_empty():
		intro=fresh_intro();intro.elapsed=2.0
		var worker_position:Vector2=walking_worker.pos
		game._process(.1);game.illustration._process(.1)
		check(walking_worker.pos!=worker_position, "working staff keep walking throughout a returning-cafe descent")
		intro.finish()

func intro_touch(index:int,pressed:bool,canceled:bool=false)->InputEventScreenTouch:
	var event = InputEventScreenTouch.new()
	event.index=index;event.position=Vector2(80,90);event.pressed=pressed;event.canceled=canceled
	return event

func intro_emulated_mouse(pressed:bool,canceled:bool=false)->InputEventMouseButton:
	var event = InputEventMouseButton.new()
	event.device=InputEvent.DEVICE_ID_EMULATION;event.button_index=MOUSE_BUTTON_LEFT
	event.position=Vector2(80,90);event.pressed=pressed;event.canceled=canceled
	return event

func check_web_intro_quarantine():
	var intro=fresh_intro()
	var lifecycle=game.web_lifecycle
	lifecycle.enabled=true # Simulate the native bridge callback, not a real browser.
	game._input(intro_touch(40,true));game._input(intro_touch(41,true))
	check(intro.active and intro.entry_requested and intro.held.has("touch_41"), "second finger belongs to the entrance gesture")

	# ProbedMain has processing disabled; explicitly route the synthetic releases
	# through the real Main callback rather than relying on engine dispatch here.
	lifecycle.canceling=true
	game._input(intro_touch(40,false,true));game._input(intro_touch(41,false,true))
	game._input(intro_emulated_mouse(false,true))
	check(intro.active and intro.held.is_empty(), "canceling still lets Welcome drain tracked releases")
	game._input(intro_touch(42,true))
	check(intro.active and intro.held.is_empty(), "press during the cancel drain cannot skip Welcome")
	lifecycle.canceling=false

	# The DOM callback leaves quarantine active while a physical finger survives.
	lifecycle._on_browser_event(["touchcancel",false,"[40,41]",true])
	game._input(intro_emulated_mouse(true))
	check(intro.active and intro.entry_requested and intro.held.is_empty(), "quarantined emulated mouse press cannot skip Welcome")
	game._input(intro_touch(43,true))
	check(intro.active and intro.entry_requested and intro.held.is_empty() and lifecycle.touches.has(43), "quarantined new touch is tracked but cannot skip Welcome")
	lifecycle._on_browser_event(["touchdrained",false,"[41,43]",false])
	check(not lifecycle.quarantined and lifecycle.touches.is_empty(), "physical drain clears quarantine and tracking")
	game._input(intro_touch(44,true));game._input(intro_touch(44,false))
	check_restored(intro, "fresh independent tap after the physical drain")

	intro=fresh_intro()
	lifecycle._on_browser_event(["touchcancel",false,"[]",true])
	var escape=InputEventKey.new()
	escape.keycode=KEY_F10;escape.pressed=true
	game._input(escape)
	check(intro.active and not intro.entry_requested and intro.held.is_empty(), "unrelated keyboard input does not advance quarantined Welcome")
	escape.keycode=KEY_ESCAPE;escape.pressed=true
	game._input(escape)
	check_restored(intro, "explicit keyboard skip during pointer quarantine")
	escape.pressed=false;game._input(escape)
	lifecycle.stop()

# This fixture exercises the actual retained opening cache on a meshless
# floor, independent of Web's unavailable JavaScript bridge in headless runs.
class GroundOpeningIntro extends Node2D:
	var preparing := true
	var web_active := true
	var offset := Vector2(0,-200)
	var cafe_intro = self
	func render_offset(_size:Vector2)->Vector2:return offset
class GroundOpeningArtist extends Node2D:
	var game
	var ground_art
	var origin := Vector2(240,210)

func check_meshless_opening_floor():
	var frame := SubViewport.new()
	frame.size=Vector2i(640,480)
	frame.disable_3d=true
	root.add_child(frame)
	var artist := GroundOpeningArtist.new()
	var intro := GroundOpeningIntro.new()
	frame.add_child(artist)
	frame.add_child(intro)
	artist.game=intro
	artist.ground_art=preload("res://scripts/rendering/illustrated_ground.gd").new()
	# PaletteFloor is meshless but has owned cells. Configure that one
	# input state; never mock the production opening/terrain draw code.
	artist.ground_art.floor_cells.append(Vector2i(2,2))
	artist.ground_art.floor_rebuilds=1
	var cache=preload("res://scripts/rendering/cafe_background_cache.gd").new()
	cache.canvas=cache._new_item(artist.get_canvas_item(),0)
	cache.screen_canvas=cache._new_item(artist.get_canvas_item(),-1)
	cache.prepare_opening(intro)
	check(is_instance_valid(cache.terrain) and is_instance_valid(cache.tiles),"opening prepares both retained layers")
	if not is_instance_valid(cache.terrain) or not is_instance_valid(cache.tiles):
		cache.release()
		frame.queue_free()
		return
	# A stale floor tile must not survive a representation change.
	cache.tile_rect=Rect2(40,50,22,28)
	cache.baked_frame=100
	cache.tiles.render_target_update_mode=SubViewport.UPDATE_ONCE
	cache._opening(artist,Vector2(frame.size),intro.offset,1.0)
	check(cache.terrain_quad.is_valid() and cache.terrain.render_target_update_mode==SubViewport.UPDATE_ONCE,"meshless floor retains moving terrain")
	check(not cache.tile_rect.has_area() and not cache.cached_floor and cache.baked_frame==-1,"meshless floor never advertises stale texture")
	check(cache.tiles.render_target_update_mode==SubViewport.UPDATE_DISABLED,"meshless floor disables only its optional texture")
	check(artist.ground_art.floor_cells.size()==1,"live floor cells stay owned by the floor painter")
	intro.offset=Vector2(0,-150)
	cache._opening(artist,Vector2(frame.size),intro.offset,1.0)
	check(cache.bake_count==1 and not cache.cached_floor,"meshless camera motion reuses captured terrain")
	artist.ground_art.floor_rebuilds+=1
	cache._opening(artist,Vector2(frame.size),intro.offset,1.0)
	check(cache.bake_count==2 and cache.terrain_quad.is_valid() and not cache.cached_floor,"meshless floor invalidation still recaptures terrain")
	var mesh:=ArrayMesh.new()
	var arrays:Array=[]
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX]=PackedVector2Array([Vector2(0,0),Vector2(18,12),Vector2(-12,12)])
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
	artist.ground_art.floor_mesh=mesh
	artist.ground_art.floor_rebuilds+=1
	cache._opening(artist,Vector2(frame.size),intro.offset,1.0)
	check(cache.bake_count==3 and cache.tile_rect.has_area() and cache.tiles.render_target_update_mode==SubViewport.UPDATE_ONCE,"existing mesh floor still schedules its capture")
	intro.preparing=false
	intro.web_active=false
	cache._opening(artist,Vector2(frame.size),Vector2.ZERO,1.0)
	check(not is_instance_valid(cache.terrain) and not cache.terrain_quad.is_valid() and not cache.cached_floor,"normal opening completion releases terrain and floor layers")
	cache.release()
	frame.queue_free()

func run():
	var data_root = OS.get_environment("XDG_DATA_HOME")
	check(not data_root.is_empty() and OS.get_user_data_dir().begins_with(data_root), "disposable save profile")
	check("--visual-qa" in OS.get_cmdline_user_args(), "save-writing suppression enabled")
	check_meshless_opening_floor()
	view = SubViewport.new()
	view.size = Vector2i(390, 844)
	view.disable_3d = true
	root.add_child(view)
	Intro.shown_this_session = false
	game = ProbedMain.new()
	game.process_mode = Node.PROCESS_MODE_DISABLED
	view.add_child(game)
	await process_frame
	check(game.cafe_intro.active, "clean startup runs once")
	check(game.cafe_intro.title is TextureRect and game.cafe_intro.title.texture != null, "approved artwork is a live texture")
	check(game.cafe_intro.title.texture.get_size() == Vector2(783, 518), "approved transparent crop dimensions")
	check(game.cafe_intro.welcome.text == "Welcome to", "greeting remains independent live text")
	check(game.cafe_intro.hint.text == "Tap or press Enter to enter · Esc to skip", "skip instruction keeps English copy")
	var intro = game.cafe_intro
	var zoom = game.illustration.zoom
	var pan = game.illustration.pan_offset
	var audio = game.audio_players.duplicate()
	var paused = game.paused
	var music_enabled = game.music_enabled
	var preferences = audio_preferences()
	var street_start=game.illustration.street_pedestrians.walkers[0].position
	var save_timer = game.save_timer
	var animation_time = game.animation_time
	for i in range(17):
		game._process(.5)
		game.illustration._process(.5)
		intro._process(.5)
		if i<2:
			check(game.service_seconds==0.0 and game.staff_seconds==0.0 and game.animation_time==animation_time, "opening title hold never advances live service")
			check(game.illustration.street_pedestrians.walkers[0].position==street_start, "opening title hold freezes ambient motion")
		var time = (i + 1) * .5
		check(is_equal_approx(intro.elapsed, time), "timeline advances " + str(time))
		check(is_equal_approx(intro.descent, smoothstep(2.82, 5.82, time)), "leaf entry eased descent " + str(time))
		if time < 8.36:
			check(is_equal_approx(visible_alpha(intro.title), 1.0 - smoothstep(1.46, 2.56, time)), "leaf entry effective title fade " + str(time))
			check(is_equal_approx(intro.sky_alpha, 1.0 - smoothstep(2.8, 4.9, time)), "leaf entry sky fade " + str(time))
			check(is_equal_approx(intro.hud_alpha, smoothstep(6.0, 6.66, time)), "leaf entry HUD fade " + str(time))
	check_restored(intro, "natural leaf landing completion")
	check(is_equal_approx(game.service_seconds,7.5) and is_equal_approx(game.staff_seconds,7.5), "descent advances customer/service and staff exactly once per live frame")
	check(is_equal_approx(game.animation_time-animation_time,7.5), "character animation stays live for the leaf flight and landing")
	check(game.illustration.street_pedestrians.walkers[0].position!=street_start, "street pedestrians walk during camera descent")
	check(game.save_timer==save_timer and game.autosave_calls==0, "intro defers periodic autosaves until entry")
	check(game.illustration.zoom == zoom and game.illustration.pan_offset.is_equal_approx(pan), "natural completion preserves camera")
	check(game.audio_players == audio and game.music_enabled == music_enabled and game.paused == paused, "natural completion preserves audio identity and user flags")
	var repeat = Intro.new()
	repeat.start(game)
	check(not repeat.active and repeat.cover == null, "same-session recreation does not replay")
	check_live_motion_guards()
	check(audio_preferences()==preferences, "motion guard exercise preserves user audio preferences")
	# The helper deliberately enters/exits Shop. Bounded players may retire there.
	# Take the identity baseline after that operation, before pure intro gestures.
	audio=game.audio_players.duplicate()

	# Sample the entire reveal at 60 fps. Compare effective inherited opacity,
	# so a sibling hint with a delayed fade or a doubled child fade fails here.
	intro = fresh_intro()
	check(visible_alpha(intro.title) == 1.0 and visible_alpha(intro.hint) == 1.0, "intro artwork and hint start fully visible")
	for frame in range(503):
		intro._process(1.0 / 60.0)
		var title_alpha = visible_alpha(intro.title)
		check(is_equal_approx(visible_alpha(intro.welcome), title_alpha), "greeting shares title fade at frame " + str(frame))
		check(is_equal_approx(visible_alpha(intro.hint), title_alpha), "skip hint shares title fade at frame " + str(frame))
		if intro.elapsed >= 2.56:
			check(is_zero_approx(title_alpha) and is_zero_approx(visible_alpha(intro.hint)), "no lingering text after title fade at frame " + str(frame))
	check_restored(intro, "60 fps natural completion")

	for kind in ["mouse", "touch", "key", "joypad"]:
		intro = fresh_intro()
		var event
		if kind == "mouse":
			event = InputEventMouseButton.new(); event.button_index = MOUSE_BUTTON_LEFT
		elif kind == "touch":
			event = InputEventScreenTouch.new(); event.index = 1
		elif kind == "key":
			event = InputEventKey.new(); event.keycode = KEY_ENTER
		else:
			event = InputEventJoypadButton.new(); event.button_index = JOY_BUTTON_A
		event.pressed = true
		check(intro.handle_input(event), kind + " entrance press owned")
		check(intro.active and intro.entry_requested and intro.elapsed == 0.0 and intro.descent == 0.0, kind + " first gesture preserves the continuous leaf path")
		check(intro.hint.text == "Tap again or press Esc to skip", kind + " subsequent skip instruction")
		check(intro.handle_input(event) and intro.active, kind + " held/repeat press cannot skip")
		event.pressed = false
		check(intro.handle_input(event) and intro.active, kind + " entrance release owned")
		if kind == "touch":
			var emulated = InputEventMouseButton.new()
			emulated.device = InputEvent.DEVICE_ID_EMULATION
			emulated.button_index = MOUSE_BUTTON_LEFT
			emulated.pressed = true
			check(intro.handle_input(emulated) and intro.active, "touch emulated mouse press does not skip entrance")
			emulated.pressed = false
			check(intro.handle_input(emulated) and intro.active, "touch emulated mouse release owned")
		event.pressed = true
		check(intro.handle_input(event), kind + " independent second gesture skips")
		check_restored(intro, kind + " explicit second skip")
		event.pressed = false
		check(intro.handle_input(event), kind + " skip release owned")
		check(not intro.handle_input(event), kind + " later independent event released")

	intro = fresh_intro()
	intro._process(.7);intro._process(.7);intro._process(.7)
	var late_elapsed = intro.elapsed
	var late_descent = intro.descent
	var key = InputEventKey.new();key.keycode = KEY_SPACE;key.pressed = true
	intro.handle_input(key)
	check(intro.active and intro.elapsed == late_elapsed and intro.descent == late_descent, "late first gesture never rewinds or jumps descent")
	key.pressed = false;intro.handle_input(key)
	key.pressed = true;key.echo = true
	check(intro.handle_input(key) and intro.active, "stray keyboard echo cannot skip after release")
	key.echo = false;key.keycode = KEY_ESCAPE
	check(intro.handle_input(key), "Escape explicitly skips")
	check_restored(intro, "Escape")

	intro = fresh_intro()
	var first_touch = InputEventScreenTouch.new();first_touch.index = 0;first_touch.pressed = true
	var second_touch = InputEventScreenTouch.new();second_touch.index = 1;second_touch.pressed = true
	intro.handle_input(first_touch);intro.handle_input(second_touch)
	check(intro.active, "simultaneous second finger is not a second gesture")
	first_touch.pressed = false;second_touch.pressed = false
	intro.handle_input(first_touch);intro.handle_input(second_touch)
	first_touch.pressed = true;intro.handle_input(first_touch)
	check_restored(intro, "independent tap after multitouch release")
	check_web_intro_quarantine()
	intro = fresh_intro()
	key.keycode = KEY_ESCAPE;key.pressed = true
	intro.handle_input(key)
	check_restored(intro, "Escape as first gesture")
	intro = fresh_intro()
	key.keycode = KEY_F10;intro.handle_input(key)
	check(intro.active and not intro.entry_requested and intro.elapsed == 0.0, "unrelated key does not advance entrance")
	check(game.audio_players == audio and game.music_enabled == music_enabled and game.paused == paused, "entrance gestures preserve audio identity and user settings")

	for kind in ["focus", "stall", "settings", "decorate"]:
		audio=game.audio_players.duplicate()
		var music_before=game.music_state
		intro = fresh_intro()
		if kind == "focus": game._notification(Node.NOTIFICATION_WM_WINDOW_FOCUS_OUT)
		elif kind == "stall": intro._process(1.01)
		elif kind == "settings":
			game.settings.show(); intro._process(.01); game.settings.hide()
		else:
			game._toggle_edit()
			check(game.music_state==Main.MusicCatalog.DECORATE, "explicit Decorate transition selects Shop music")
			var shop_audio=game.audio_players.duplicate()
			intro._process(.01)
			check(game.audio_players==shop_audio, "decorate intro interruption alone preserves audio identity")
			game._toggle_edit()
			check(game.music_state==music_before, "closing Decorate restores prior effective music")
			check(game.audio_players.size()<=2, "intentional mode transitions retain at most incoming and outgoing players")
		check_restored(intro, kind + " interruption")
		check(game.paused == paused and game.music_enabled == music_enabled and audio_preferences()==preferences, kind + " preserves user state/audio preferences")
		if kind!="decorate":check(game.audio_players == audio, kind + " intro interruption preserves audio identity")
		check(game.illustration.zoom == zoom and game.illustration.pan_offset.is_equal_approx(pan), kind + " preserves camera")
	check(not game.cafe_intro.active and Intro.shown_this_session, "decorate close does not restart intro")

	for dimensions in [Vector2i(390, 844), Vector2i(844, 390), Vector2i(1360, 880), Vector2i(320, 568), Vector2i(568, 320)]:
		view.size = dimensions
		await process_frame
		game._sync_window_scale()
		game.illustration.update_projection()
		var gameplay_origin = game.illustration.origin
		var cell = Vector2i(4, 4)
		var projected = game.illustration.iso(cell.x + .5, cell.y + .5)
		intro = fresh_intro()
		intro._process(.5)
		check(intro.cover.size == Vector2(dimensions), "resize sky matches " + str(dimensions))
		check(Rect2(Vector2.ZERO, Vector2(dimensions)).encloses(intro.title_group.get_rect()), "title artwork fits " + str(dimensions))
		check(is_equal_approx(intro.title.size.x / intro.title.size.y, 783.0 / 518.0), "title aspect preserved " + str(dimensions))
		check(intro.title_group.position.y + intro.welcome.position.y >= 10, "greeting safe margin " + str(dimensions))
		check(Rect2(Vector2.ZERO, Vector2(dimensions)).encloses(Rect2(intro.title_group.position + intro.welcome.position, intro.welcome.size)), "greeting full bounds fit " + str(dimensions))
		check(Rect2(Vector2.ZERO, Vector2(dimensions)).encloses(intro.hint.get_rect()), "skip hint full bounds fit " + str(dimensions))
		if dimensions == Vector2i(390, 844):
			check(absf(intro.title_group.position.y + intro.welcome.position.y - 214.59) < 1.0, "portrait greeting matches accepted native label position")
		check(intro.title_group.get_rect().end.y < intro.hint.position.y - 16, "title clears skip hint " + str(dimensions))
		check(intro.title_group.mouse_filter == Control.MOUSE_FILTER_IGNORE and intro.title.mouse_filter == Control.MOUSE_FILTER_IGNORE, "artwork never steals pointer input " + str(dimensions))
		check(intro.hint.position.y + intro.hint.size.y <= dimensions.y, "resize skip hint on screen " + str(dimensions))
		check(game.illustration.origin.is_equal_approx(gameplay_origin), "presentation does not change gameplay projection " + str(dimensions))
		check(game.illustration.screen_to_cell(projected) == cell, "input projection keeps cell " + str(dimensions))
		intro.finish()
		check(game.illustration.origin.is_equal_approx(gameplay_origin), "finish restores resize projection " + str(dimensions))
		check(game.illustration.screen_to_cell(projected) == cell, "finished projection keeps cell " + str(dimensions))


	# Exercise the current HUD's actual minimum landscape budget, not an assumed size.
	view.size = Vector2i(568, 320)
	for settle_step in range(3):
		await process_frame
		game._sync_window_scale()
		var hud = game.compact_ui.hud
		var minimum = preload("res://scripts/ui/cafe_viewport_layout.gd").minimum_size(hud.layout_host.get_global_rect().end.y, hud._safe_insets(), Vector2(view.size), game.compact_ui.shop_ui.browse_rect().size.y)
		minimum_landscape_size = Vector2i(568, int(ceil(minimum.y)))
		view.size = minimum_landscape_size
	await process_frame
	game._sync_window_scale()
	intro = fresh_intro()
	intro._process(.5)
	# Independent short-landscape budget: 80px world, two4px gaps and60px actions.
	var usable_world = game.compact_ui.shop_ui.browse_rect().position.y - game.compact_ui.hud.layout_host.get_global_rect().end.y - 8.0 - 60.0
	check(usable_world >= 80.0, "minimum landscape preserves actual world and action clearance")
	check(not game.compact_ui.viewport_too_small, "minimum landscape supports the current HUD budget")
	check(Rect2(Vector2.ZERO, Vector2(view.size)).encloses(intro.title_group.get_rect()), "minimum landscape title visible")
	check(Rect2(Vector2.ZERO, Vector2(view.size)).encloses(Rect2(intro.title_group.position + intro.welcome.position, intro.welcome.size)), "minimum landscape greeting visible")
	check(Rect2(Vector2.ZERO, Vector2(view.size)).encloses(intro.hint.get_rect()), "minimum landscape skip visible")
	check(intro.title_group.position.y + intro.welcome.position.y >= 10, "minimum landscape greeting safe margin")
	check(intro.title_group.get_rect().end.y < intro.hint.position.y - 16, "minimum landscape title clears skip hint")
	intro.finish()

	for reason in ["recovery", "notice"]:
		Intro.shown_this_session = false
		game.save_recovery_blocked = reason == "recovery"
		game.startup_notice = "Preserved startup notice" if reason == "notice" else ""
		var blocked = Intro.new(); blocked.start(game)
		check(not blocked.active and blocked.cover == null and blocked.hud_colors.is_empty(), reason + " keeps startup unobscured")
		check(not Intro.shown_this_session, reason + " bypass does not consume once flag")
	game.save_recovery_blocked = false; game.startup_notice = ""
	game.settings_controls.persist_enabled=false
	game.settings_controls.set_audio_volume("BGM",37.0)
	game.settings_controls.set_audio_volume("SFX",23.0)
	game.settings_controls.set_audio_enabled("BGM",false)
	game.set_music_transport_paused(true)
	game.paused=true
	preferences=audio_preferences();audio=game.audio_players.duplicate()
	intro = fresh_intro()
	for i in range(17): intro._process(.5)
	check_restored(intro, "paused muted completion")
	check(game.paused and not game.music_enabled and game.audio_players == audio, "paused/muted preference retained")
	check(audio_preferences()==preferences, "intro preserves explicit mute, both volumes, selection and transport pause")
	var result = {"checks": checks, "failures": failures, "mode": "headless logic only", "base": "0dd4db11caf54e2166dd70b499664788d5d89de2", "save_dir": OS.get_user_data_dir(), "native_render_verified": false, "minimum_landscape_viewport": [minimum_landscape_size.x, minimum_landscape_size.y]}
	print("INTRO_LIFECYCLE_RESULT ", JSON.stringify(result))
	if not result_path.is_empty():
		var output = FileAccess.open(result_path, FileAccess.WRITE)
		output.store_string(JSON.stringify(result, "\t")); output.close()
	if game.music_tween != null: game.music_tween.kill()
	for player in game.audio_players.values():
		player.stop(); player.stream = null
	await create_timer(.3).timeout
	view.queue_free()
	await process_frame; await process_frame
	quit(0 if failures.is_empty() else 1)
