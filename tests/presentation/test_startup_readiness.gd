extends SceneTree
const Main = preload("res://scripts/main.gd")
const Intro = preload("res://scripts/ui/cafe_intro.gd")
const Warmup = preload("res://scripts/core/cafe_startup_readiness.gd")
class TestMain extends Main:
	var autosaves = 0
	func _autosave():autosaves += 1
class RecoveryBridge extends RefCounted:
	var value = {"available":false,"choicesAvailable":false,"serverOwnership":false,"ownershipPaused":false,"accountChanged":false}
	var preserve_calls = 0
	func recoverySnapshot():return JSON.stringify(value)
	func preserveOwnerRuntime(_payload,_revision,_profile_id,_callback):preserve_calls += 1
	func preserveRuntime(_payload,_revision,_profile_id,_callback):preserve_calls += 1
class RecoveryController extends "res://scripts/persistence/cafe_web_save.gd":
	var bridge = RecoveryBridge.new()
	func _recovery_bridge():return bridge
	func _make_recovery_callback(handler:Callable):return handler
class TestWarmup extends Warmup:
	func _connect_draw():pass
class FakeAtlas extends RefCounted:
	var state = "warming"
	var cancellations = 0
	func is_ready():return state == "ready"
	func cancel_prepare(_reason):state = "failed_fallback";cancellations += 1
var checks = 0
var failures = []
var game
func check(ok,label):
	checks += 1
	if not ok:failures.append(label);printerr("FAIL ",label)
func _initialize():run.call_deferred()
func fresh_intro():
	game.cafe_intro.finish();Intro.shown_this_session = false
	game.cafe_intro = Intro.new();game.cafe_intro.start(game)
	return game.cafe_intro
func rims_match(music_panel,premium):
	# Family rows intentionally use their own selection faces, not gilded rims.
	for button in [music_panel.automatic_button,music_panel.play_button,music_panel.mute_button]:
		if music_panel.button_rims[button.get_instance_id()].visible!=premium:return false
	return music_panel.premium_palette==premium
func ripple_state(ripple):
	var wave = ripple._waves[0]
	return {"visible":wave.visible,"position":wave.position,"age":wave.material.get_shader_parameter("age"),"ages":ripple._ages.duplicate(),"cursor":ripple._cursor,"energy":ripple._music_energy,"reduced":ripple.reduced,"process":ripple.is_processing(),"input":ripple.is_processing_input()}
func check_brand_handoff(gate, intro):
	var original_size = root.size
	var logo = intro.title
	for viewport_size in [Vector2i(1360,880),Vector2i(390,844),Vector2i(844,390),Vector2i(320,568),Vector2i(568,320),original_size]:
		root.size = viewport_size
		gate._update_status()
		var view = root.get_visible_rect().size
		var loading_rect = logo.get_global_rect()
		var width = minf(minf(view.x * 783.0/853.0,620.0),view.y*.60*Intro.TITLE_ASPECT)
		var expected_size = Vector2(width,width/Intro.TITLE_ASPECT)
		var welcome_rect = Rect2(view*Vector2(.5,.428)-expected_size*.5,expected_size)
		check(loading_rect.is_equal_approx(welcome_rect),"loading matches the next welcome frame at "+str(view)+" "+str(loading_rect)+" vs "+str(welcome_rect))
		check(logo == intro.title and logo.texture == Intro.TITLE_TEXTURE and logo.texture_filter == CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS,"same artwork and sampling at "+str(view))
		check(gate.label.get_global_rect().position.y >= loading_rect.end.y and gate.label.get_global_rect().end.y <= view.y,"readiness label stays below the logo and on screen at "+str(view))
		check(intro.hud_alpha == 1.0 and intro.elapsed == 0.0,"resizing during warm-up preserves HUD preparation and title hold")
func check_entrance(intro):
	var badge = intro.sign_node
	var view = game.illustration
	view.update_projection()
	var anchor: Vector2 = badge.locate(view)
	check(anchor.is_finite() and badge.entrance.id==1, "opening selects the real starter entrance")
	var doors = game.model.wall_attachments
	var moved = doors.duplicate(true)
	moved[0].offset += 1.0
	game.model.wall_attachments = moved
	badge.revision = -1
	check(badge.locate(view).is_equal_approx(anchor+Vector2(-view.tile.x,view.tile.y)), "moved entrance moves the landing point")
	moved.clear()
	badge.revision = -1
	badge.project()
	check(not badge.visible and not badge.locate(view).is_finite(), "missing entrance leaves no floating crest")
	game.model.wall_attachments = doors
	badge.revision = -1
	var start = intro.elapsed
	for time in [4.5,5.87,6.21,6.22,6.45]:
		intro.elapsed = time
		intro._update_camera()
		badge.project()
		check(badge.position.is_equal_approx(anchor + intro.render_offset(root.get_visible_rect().size)), "door tracks camera at "+str(time))
		check(badge.stamped == (time>=6.22), "single leaf ownership at "+str(time))
	intro.elapsed = start
	intro._update_camera()
	intro.reduced_motion = true
	intro._update_camera()
	badge.project()
	check(badge.stamped and badge.position.is_equal_approx(anchor), "reduced motion shows the completed crest")
	intro.reduced_motion = false
	intro._update_camera()
	badge.project()

func run():
	root.size = Vector2i(1360,880)
	Intro.shown_this_session = false
	game = TestMain.new();game.process_mode = Node.PROCESS_MODE_DISABLED;root.add_child(game)
	var music = game.audio_players.duplicate()
	var elapsed = game.animation_time
	var intro = game.cafe_intro
	var music_panel = game.compact_ui.music_panel
	var controls = game.settings_controls
	var selected = controls.music_track
	var old_dirty = controls.preferences_dirty
	controls.preferences_dirty = true
	var settings_before = FileAccess.get_file_as_bytes(controls.config_path) if FileAccess.file_exists(controls.config_path) else PackedByteArray()
	var ripple = music_panel.air_ripple
	var ripple_before = ripple_state(ripple)
	var touches = [0]
	ripple.touched.connect(func(_point):touches[0] += 1)
	var gate = TestWarmup.new();gate.start(game)
	var first = FakeAtlas.new();first.state = "ready"
	var second = FakeAtlas.new();var third = FakeAtlas.new()
	gate.atlases = [first,second,third];gate._update_status()
	check(intro.preparing and intro.active and intro.hud_alpha == 1.0,"opaque preparation owns active intro and warms real HUD")
	check(gate.cover.color.a == 1.0 and gate.layer < intro.layer and gate.layer > game.ui.layer,"warm HUD stays behind fully opaque cover")
	check(music_panel.preparing_render and music_panel.panel.visible and music_panel.poll_timer.is_stopped() and is_zero_approx(music_panel.record_mark.reveal),"Default music materials draw under the cover without starting playback polling")
	check(rims_match(music_panel,false),"Default covered pose uses the actual ordinary control palette")
	check(ripple.active_count()==1 and ripple._waves[0].is_visible_in_tree() and ripple._waves[0].get_global_rect().intersects(ripple.get_global_rect()) and not ripple.is_processing() and not ripple.is_processing_input() and touches[0]==0,"Covered static ripple is drawable without touch signals, wave processing or audio sampling")
	check(gate.ready_count == 1 and gate.terminal_count == 1 and "1/3" in gate.label.text,"readiness count reflects actual ready atlases")
	intro._process(5.0)
	check(intro.elapsed == 0.0 and intro.motion_delta(.5) == 0.0 and intro.motion_delta(5.0) == 0.0,"preparation never advances intro or simulation clocks")
	var key = InputEventKey.new();key.keycode = KEY_ENTER;key.pressed = true
	check(intro.handle_input(key) and intro.active,"loading key is consumed without entry or skip")
	gate._after_draw()
	check(is_equal_approx(music_panel.board_material.reveal,0.12) and music_panel.board_material._corner_canvas.visible and music_panel.board_material._corner_canvas.modulate.a>0,"Intermediate covered frame includes the fading corner material hidden at settled endpoints")
	check(rims_match(music_panel,true) and music_panel.button_rims[music_panel.play_button.get_instance_id()].is_visible_in_tree(),"Intermediate covered Premium pose draws the real gilded control shader")
	gate._after_draw()
	check(music_panel.record_mark.reveal==1.0 and music_panel.board_material.reveal==1.0,"Next covered frame draws existing Premium materials before first user selection")
	ripple.finish_render_preparation()
	check(ripple_state(ripple)==ripple_before,"Static preparation restores every ripple field before ordinary panel dismissal")
	ripple.prepare_render()
	gate._after_draw()
	check(not music_panel.preparing_render and not music_panel.panel.visible and music_panel.poll_timer.is_stopped(),"Completed material preparation restores the hidden, idle Music panel")
	# The existing hide handler clears waves and stops idle processing. Test its
	# hidden-state result separately from the exact restoration above.
	var hidden_ripple = ripple_before.duplicate(true);hidden_ripple.process = false
	if ripple_state(ripple)!=hidden_ripple:print("MUSIC_PREPARATION_RIPPLE_STATE ",JSON.stringify({"expected_hidden":hidden_ripple,"after":ripple_state(ripple)}))
	check(ripple_state(ripple)==hidden_ripple and ripple.active_count()==0 and touches[0]==0,"Ordinary dismissal leaves the restored ripple pool hidden and idle without synthesizing a touch")
	check(controls.music_track==selected and controls.preferences_dirty and (FileAccess.get_file_as_bytes(controls.config_path) if FileAccess.file_exists(controls.config_path) else PackedByteArray())==settings_before,"Render preparation preserves the selected recording and does not flush pending preferences")
	controls.preferences_dirty = old_dirty
	check(not gate.finishing,"draws alone cannot release incomplete preparation")
	check_brand_handoff(gate, intro)
	var last_loading_rect = intro.title.get_global_rect()
	var loading_logo = intro.title
	var phase = intro.cloud_time
	intro._process(.04)
	check(intro.cloud_time > phase and intro.elapsed == 0.0,"sky drifts during preparation while service and camera wait")
	var last_cloud = intro.cloud_center(Vector2(.16,.18),root.get_visible_rect().size)
	check(intro.welcome.modulate.a == 0 and intro.loading_caption.visible,"loading shows the real progress caption before the greeting")
	for early_frame in range(8):gate._after_draw()
	second.state = "ready";third.state = "ready";gate._update_status();gate._after_draw()
	check(not gate.finishing and gate.terminal_draws == 1 and intro.preparing,"earlier warming draws cannot replace four final-resource draws")
	gate._after_draw();gate._after_draw()
	check(not gate.finishing and intro.preparing,"resource admission and upload stay behind the opaque cover")
	gate._after_draw();await process_frame
	check(intro.title == loading_logo and last_cloud.is_equal_approx(intro.cloud_center(Vector2(.16,.18),root.get_visible_rect().size)),"same logo and cloud phase survive the handoff")
	check(last_loading_rect.is_equal_approx(intro.title.get_global_rect()),"first visible welcome keeps the final loading rectangle")
	check(game.startup_preparation_report.terminal_draws == 4,"release records four draws after final atlas became terminal")
	check(game.startup_preparation_report.music_preparation_draws==3,"Readiness records Default, intermediate corner and full Premium draws")
	check(not intro.preparing and intro.active and intro.elapsed == 0.0 and intro.hud_alpha == 0.0,"ready warm-up restores original welcome start and hidden HUD")
	check(intro.handle_input(key) and intro.active,"held loading key cannot skip newly visible welcome")
	key.pressed = false;check(intro.handle_input(key),"loading key release remains owned")
	intro._process(5.0)
	check(intro.active and intro.elapsed == 0.0,"first visible intro frame discards loading stall delta")
	intro._process(.1)
	check(is_equal_approx(intro.elapsed,.1),"ordinary timeline resumes after preparation")
	check(game.animation_time == elapsed and game.audio_players == music,"preparation leaves model animation and audio identity unchanged")
	check(not intro.entry_requested,"loading input cannot pre-request a later entrance")
	intro._process(.7)
	check(intro.descent > 0 and intro.loading_caption.modulate.a > 0 and intro.welcome.modulate.a > 0,"camera, loading and greeting overlap at 0.8 seconds")
	check(intro.title.get_global_rect().is_equal_approx(last_loading_rect) and intro.motion_delta(.1) == 0,"early camera motion leaves logo and service clock untouched")
	key.pressed = true
	var camera_before_press = intro.descent
	check(intro.handle_input(key) and intro.active and intro.entry_requested and intro.descent == camera_before_press,"first independent gesture does not jump the camera during overlap")
	intro._process(.15)
	check(is_equal_approx(intro.elapsed,1.0),"gesture shortens the remaining title hold")
	intro._process(.25)
	check(intro.loading_caption.modulate.a == 0 and intro.welcome.modulate.a == 1,"loading retires fully after overlap")
	key.pressed = false;check(intro.handle_input(key),"post-preparation entrance release is consumed")
	check_entrance(intro)
	for saved_id in ["service","service-1nd"]:
		controls.music_track = saved_id
		var dirty_before = controls.preferences_dirty
		var wave_before = ripple_state(ripple)
		check(music_panel.prepare_render(false) and rims_match(music_panel,false),"Covered Default palette is independent of saved selection "+saved_id)
		music_panel.prepare_render(true,0.12)
		check(rims_match(music_panel,true) and ripple.active_count()==1,"Covered Premium includes controls and ripple for "+saved_id)
		music_panel.prepare_render(true);music_panel.finish_render_preparation()
		var premium = saved_id=="service-1nd"
		check(rims_match(music_panel,premium) and music_panel.record_mark._premium==premium and music_panel.board_material._premium==premium,"Preparation restores the actual saved Default/Premium presentation for "+saved_id)
		check(not music_panel.panel.visible and music_panel.poll_timer.is_stopped() and ripple_state(ripple)==wave_before,"Preparation leaves no visible ripple or active polling for "+saved_id)
		check(controls.music_track==saved_id and controls.preferences_dirty==dirty_before and game.audio_players==music and (FileAccess.get_file_as_bytes(controls.config_path) if FileAccess.file_exists(controls.config_path) else PackedByteArray())==settings_before,"Preparation preserves selection, pending preferences, original bytes and audio identities for "+saved_id)
	controls.music_track = selected

	intro = fresh_intro();gate = TestWarmup.new();gate.start(game)
	first = FakeAtlas.new();first.state = "ready";second = FakeAtlas.new();third = FakeAtlas.new()
	gate.atlases = [first,second,third]
	gate.started_ms = Time.get_ticks_msec()-gate.MAX_WAIT_MS
	gate._process(0)
	check(gate.timed_out and first.cancellations == 0 and second.cancellations == 1 and third.cancellations == 1,"timeout cancels only pending bakes")
	check(gate.ready_count == 1 and gate.terminal_count == 3,"failed fallback is terminal without claiming it ready")
	intro.finish()
	check(intro.active and intro.finish_after_preparation,"interruption remains covered until preparation is terminal")
	gate._after_draw();gate._after_draw();gate._after_draw();gate._after_draw();await process_frame
	check(not intro.active and not intro.preparing and intro.hud_alpha == 1.0,"interrupted preparation releases to restored restaurant HUD")
	intro.sign_node.project()
	check(intro.sign_node.stamped and intro.sign_node.visible, "skipping from preparation leaves the permanent emblem")

	for reason in ["owner","account"]:
		for boundary in ["poll","deferred_finish"]:
			game.web_save = null;game.paused = false;game.save_recovery_blocked = false;game.save_writes_suppressed = false
			game.compact_ui.help_panel.hide()
			intro = fresh_intro();gate = TestWarmup.new();gate.start(game)
			first = FakeAtlas.new();second = FakeAtlas.new();third = FakeAtlas.new();gate.atlases = [first,second,third]
			var controller = RecoveryController.new(game);controller.pending = true;controller._inflight_payload = "synthetic pending bytes"
			game.web_save = controller
			var model_before = game.model;var animation_before = game.animation_time;var save_before = game.save_timer;var autosaves_before = game.autosaves
			if boundary == "deferred_finish":
				first.state = "ready";second.state = "ready";third.state = "ready";gate._update_status();gate._after_draw();gate._after_draw();gate._after_draw();gate._after_draw()
				check(gate.finishing,"terminal draw schedules deferred reveal before injected loss")
			if reason == "account":controller.bridge.value.accountChanged = true
			else:
				controller.bridge.value.serverOwnership = true;controller.bridge.value.ownershipPaused = true;controller.bridge.value.status = "other-device"
			if boundary == "poll":
				gate._process(0)
				check(game.paused and game.save_recovery_blocked and game.save_writes_suppressed,"poll immediately preserves recovery fences for "+reason)
				check(first.cancellations == 1 and second.cancellations == 1 and third.cancellations == 1,"recovery cancels pending preparation instead of hiding its UI until timeout")
			game._process(.25)
			check(game.model == model_before and game.animation_time == animation_before and game.save_timer == save_before and game.autosaves == autosaves_before,"preparation never advances model/save clocks across "+reason+" "+boundary)
			if boundary == "poll":gate._after_draw();gate._after_draw();gate._after_draw();gate._after_draw()
			await process_frame
			check(game.paused and game.save_recovery_blocked and game.save_writes_suppressed,"final reveal retains authority fences for "+reason+" "+boundary)
			check(not intro.active and not intro.preparing and intro.hud_alpha == 1.0 and game.compact_ui.help_panel.visible,"recovery UI is revealed without a welcome/descent overlay")
			check(controller.pending and controller._inflight_payload == "synthetic pending bytes" and game.model == model_before,"pending bytes and original model survive recovery reveal")
			check(game.autosaves == autosaves_before,"recovery reveal cannot autosave stale state")
	game.web_save = null;game.paused = false;game.save_recovery_blocked = false;game.save_writes_suppressed = false
	game.compact_ui.help_panel.hide()
	intro = fresh_intro();gate = TestWarmup.new();gate.start(game)
	first = FakeAtlas.new();second = FakeAtlas.new();third = FakeAtlas.new();gate.atlases = [first,second,third]
	var owner_controller = RecoveryController.new(game);game.web_save = owner_controller
	owner_controller.bridge.value.serverOwnership = true;owner_controller.bridge.value.ownershipPaused = true;owner_controller.bridge.value.status = "other-device"
	gate._process(0);gate._process(0)
	check(owner_controller.recovery_busy and owner_controller.bridge.preserve_calls == 1,"repeated preparation polls start one protected synthetic snapshot")
	gate._after_draw();gate._after_draw();gate._after_draw();gate._after_draw();await process_frame
	check(owner_controller.bridge.preserve_calls == 1 and owner_controller.recovery_busy and game.save_recovery_blocked,"final reveal check cannot duplicate an in-flight recovery transaction")
	game.web_save = null

	for script in [preload("res://scripts/rendering/furniture_static_atlas.gd"),preload("res://scripts/rendering/moving_art_atlas.gd"),preload("res://scripts/rendering/character_head_atlas.gd")]:
		var atlas = script.new();atlas.state = "warming"
		var target = atlas._viewport(self,atlas.size) if script == preload("res://scripts/rendering/furniture_static_atlas.gd") else atlas._viewport(self)
		atlas.cancel_prepare("Synthetic timeout")
		check(atlas.state == "failed_fallback" and atlas._bake_viewports.is_empty() and target.is_queued_for_deletion(),"cancel releases pending render target")
		atlas._build(self)
		check(atlas.texture == null,"cancelled deferred bake cannot restart or upload later")
		# Resume each real coroutine suspension after cancellation. No renderer
		# readback occurs because the cancellation guards must return first.
		for suspension in range(3):
			var pending = script.new();pending.state = "warming"
			pending._build(self)
			if suspension >= 1:RenderingServer.frame_post_draw.emit()
			if suspension >= 2:await process_frame
			check(not pending._bake_viewports.is_empty(),"suspended bake owns a tracked render target")
			pending.cancel_prepare("Synthetic suspended timeout")
			RenderingServer.frame_post_draw.emit();await process_frame
			check(pending.state == "failed_fallback" and pending.texture == null and pending._bake_viewports.is_empty(),"cancelled async bake cannot upload or replace resources after resume")
	await process_frame
	print("STARTUP_READINESS_RESULT ",JSON.stringify({"checks":checks,"failures":failures}))
	game.queue_free();await process_frame
	quit(0 if failures.is_empty() else 1)
