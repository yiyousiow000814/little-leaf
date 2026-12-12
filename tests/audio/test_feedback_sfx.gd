extends SceneTree
const AudioDrain = preload("res://tests/fixtures/audio_mixer_drain.gd")
const Feedback = preload("res://scripts/audio/cafe_feedback_sfx.gd")
const Main = preload("res://scripts/main.gd")
const Model = preload("res://scripts/core/cafe_model.gd")
const Start = preload("res://scripts/minimal_start.gd")

class DisposableSettings extends "res://scripts/ui/cafe_settings.gd":
	# Exercise actual playback/controls without reading original preferences.
	func load_preferences(): _apply_buses()
	var cues: Array[String] = []
	var pending_capture: AudioEffectCapture
	var cue_frame := -1
	func play_sfx(kind = "click"):
		cues.append(kind)
		if pending_capture != null:
			# Sample once at dispatch. Pointer validation can span mixer blocks
			# and the later overlapping click must not move the time origin.
			cue_frame = pending_capture.get_frames_available()
			pending_capture = null
		super.play_sfx(kind)

class Owner extends Node:
	var audio_players = {}
	var music_enabled = true
	var save_writes_suppressed = true
	var pause_button: Button
	var paused = false
	var illustration
	var model
	var interaction
	var settings_controls
	var staff_states = []
	var editing = true
	var save_recovery_blocked = false
	var rotation_step = 0
	var selected_stored_id = -1
	var saves = 0
	var rebuilds = 0
	var asynchronous_save = true
	var pending_save = false
	var native_save_success = true
	var platform_autosave_dirty = false
	var platform_dirty_generation = 0
	func _save():
		saves += 1
		if asynchronous_save:
			pending_save = true
			return false
		return native_save_success
	func complete_save(): pending_save = false
	func _apply_edit_staff_positions(previous: Array, positions: Array) -> bool:
		return previous.is_empty() and positions.is_empty()
	func _cancel_selection():
		if interaction != null: interaction.cancel(false)
	func _rebuild_furniture(): rebuilds += 1
	func _update_ui(): pass

class PlacementPointer extends "res://scripts/gameplay/cafe_interaction.gd":
	# Replace only viewport projection. Release, EditPlan validation/commit and
	# feedback use the real caller; no successful transaction is stubbed.
	func _init(owner): super(owner)
	func refresh(screen: Vector2):
		last_pointer = screen
		if drag_active: _update_validity(screen)
	func _update_validity(_screen: Vector2):
		placement_receipt = edit_plan.prepare(game.model, drag_kind, drag_item_id, drag_rotation, drag_cell, _staff_positions())
		drag_valid = bool(placement_receipt.ok)

var checks = 0
var failures = []

func check(ok: bool, label: String):
	checks += 1
	if not ok:
		failures.append(label)
		printerr("FAIL ", label)


func arm(pointer, kind: String, id: int, cell: Vector2i):
	pointer.drag_kind = kind
	pointer.drag_item_id = id
	pointer.drag_cell = cell
	pointer.drag_rotation = 0
	pointer.drag_active = true
	pointer._left_down = true
	pointer._gesture = "drag"

func placement_callers(owner, settings):
	owner.model = Model.new()
	Start.apply(owner.model)
	owner.model.changed.connect(func():
		owner.platform_autosave_dirty = true
		owner.platform_dirty_generation += 1)
	owner.model.begin_decoration_session()
	owner.settings_controls = settings
	var pointer = PlacementPointer.new(owner)
	owner.interaction = pointer
	settings.cues.clear()
	var id = owner.model._next_item_id
	var coins = owner.model.coins
	arm(pointer, "plant", -1, Vector2i(8, 6))
	pointer._release_left(Vector2.ZERO)
	check(not owner.model.get_item(id).is_empty() and owner.model.coins == coins - owner.model.price_of("plant"), "real release commits a purchase once")
	check(owner.platform_autosave_dirty and owner.saves == 0, "accepted purchase marks progress dirty without an operation save")
	check(settings.cues == ["place"] and is_cue_playing(owner, Feedback.PLACE), "accepted purchase starts supplied placement feedback before save completes")
	var revision = owner.model.revision
	pointer._release_left(Vector2.ZERO)
	check(owner.model.revision == revision and owner.saves == 0 and settings.cues == ["place"], "duplicate release cannot purchase, save or cue again")
	owner.complete_save()
	check(not owner.pending_save and settings.cues == ["place"], "late save completion does not replay placement feedback")
	stop_voice_players(owner)
	arm(pointer, "plant", id, Vector2i(8, 7))
	pointer._release_left(Vector2.ZERO)
	var moved = owner.model.get_item(id)
	check(Vector2i(moved.x, moved.z) == Vector2i(8, 7) and owner.model.coins == coins - owner.model.price_of("plant"), "real move commits without another purchase")
	check(owner.platform_autosave_dirty and owner.saves == 0 and settings.cues == ["place", "place"] and is_cue_playing(owner), "accepted move cues once while persistence waits for its slot")
	stop_voice_players(owner)
	var before = JSON.stringify([owner.model.items, owner.model.coins, owner.model.revision])
	arm(pointer, "plant", id, Vector2i(8, 7))
	pointer._release_left(Vector2.ZERO)
	check(JSON.stringify([owner.model.items, owner.model.coins, owner.model.revision]) == before and owner.saves == 0 and settings.cues.size() == 2 and not is_cue_playing(owner), "same-cell same-rotation move is silent and unsaved")
	arm(pointer, "plant", -1, Vector2i(8, 7))
	pointer._release_left(Vector2.ZERO)
	check(JSON.stringify([owner.model.items, owner.model.coins, owner.model.revision]) == before and owner.saves == 0 and settings.cues.size() == 2 and not is_cue_playing(owner), "invalid overlapping purchase is silent and unsaved")
	arm(pointer, "plant", -1, Vector2i(8, 6))
	pointer.cancel(false)
	pointer._release_left(Vector2.ZERO)
	check(JSON.stringify([owner.model.items, owner.model.coins, owner.model.revision]) == before and owner.saves == 0 and settings.cues.size() == 2 and not is_cue_playing(owner), "cancelled preview cannot commit or cue on release")
	owner.save_recovery_blocked = true
	arm(pointer, "plant", -1, Vector2i(8, 6))
	pointer._release_left(Vector2.ZERO)
	check(JSON.stringify([owner.model.items, owner.model.coins, owner.model.revision]) == before and owner.saves == 0 and settings.cues.size() == 2 and not is_cue_playing(owner), "recovery-blocked release stays silent and unsaved")
	owner.save_recovery_blocked = false
	owner.complete_save()
	owner.asynchronous_save = false
	arm(pointer, "plant", -1, Vector2i(8, 6))
	pointer._release_left(Vector2.ZERO)
	check(owner.saves == 0 and settings.cues.size() == 3 and is_cue_playing(owner), "accepted placement cues without requesting an immediate native save")
	stop_voice_players(owner)
	owner.native_save_success = false
	arm(pointer, "plant", -1, Vector2i(9, 6))
	pointer._release_left(Vector2.ZERO)
	check(owner.saves == 0 and settings.cues.size() == 4 and is_cue_playing(owner) and not owner.model.get_item(owner.model._next_item_id - 1).is_empty(), "accepted layout feedback does not depend on persistence readiness")
	stop_voice_players(owner)
	pointer.cancel(false)
	owner.interaction = null

func _initialize(): run.call_deferred()

func run():
	check(Main.FeedbackSfx == Feedback, "actual Main compiles with supplied feedback")
	var owner = Owner.new()
	root.add_child(owner)
	var music = AudioStreamPlayer.new()
	owner.add_child(music)
	owner.audio_players.service = music
	var settings = DisposableSettings.new(owner)
	settings.persist_enabled = false
	settings.setup_audio()
	var voice = settings.sfx_player
	var voices := voice_players(owner)
	var click = settings.effects.click
	var children = owner.get_child_count()
	Feedback.install(settings)
	check(settings.effects.coin == Feedback.CASH, "cash catalog uses prepared recording")
	check(settings.effects.place == Feedback.PLACE, "placement catalog uses prepared recording")
	check(settings.effects.click == click, "UI click unchanged")
	check(owner.get_child_count() == children and settings.sfx_player == voice, "no added voice or player")
	check(voice_players(owner).size() == 4 and voice_players(owner).all(func(p): return p.max_polyphony == 1), "four scene-owned SFX voices share the existing bus")
	check(music.bus == "BGM" and owner.audio_players.service == music, "music player and routing unchanged")
	Feedback.install(settings)
	check(owner.get_child_count() == children, "catalog installation idempotent")
	check(Feedback.CASH is AudioStreamMP3 and not Feedback.CASH.loop and Feedback.PLACE.loop_mode == AudioStreamWAV.LOOP_DISABLED, "finite selected MP3 cash and WAV placement")
	var cash_hash = HashingContext.new();cash_hash.start(HashingContext.HASH_SHA256);cash_hash.update(Feedback.CASH.data)
	check(cash_hash.finish().hex_encode() == "95c0a024f0b1b82cd20f64a89e176943c1152074c45f0df47edd3c3b6370d862" and Feedback.CASH.get_length() > 0.0, "selected SfxCash compressed source bytes retained")
	check(absf(Feedback.PLACE.get_length() - 4608.0 / 11025.0) < 0.0001, "placement duration retained")
	for kind in ["coin", "place"]:
		settings.play_sfx(kind)
		check(is_cue_playing(owner, settings.effects[kind]), "actual imported feedback starts: " + kind)
		stop_voice_players(owner)
	settings.set_audio_enabled("SFX", false)
	settings.play_sfx("coin")
	check(not is_cue_playing(owner) and AudioServer.is_bus_mute(AudioServer.get_bus_index("SFX")), "disabled SFX suppresses cash")
	settings.set_audio_enabled("SFX", true)
	settings.set_audio_volume("SFX", 0.0)
	settings.play_sfx("place")
	check(not is_cue_playing(owner) and AudioServer.is_bus_mute(AudioServer.get_bus_index("SFX")), "zero volume suppresses placement")
	settings.set_audio_volume("SFX", 55.0)
	check(absf(AudioServer.get_bus_volume_db(AudioServer.get_bus_index("SFX")) - linear_to_db(0.55)) < 0.001, "existing default SFX55 bus gain retained")
	settings.play_sfx("place")
	check(is_cue_playing(owner), "re-enabled feedback starts normally")
	stop_voice_players(owner)
	placement_callers(owner, settings)
	owner.save_recovery_blocked=false
	await verify_overlap(owner,settings)
	owner.queue_free()
	await process_frame
	await process_frame
	var audio_drain = await AudioDrain.wait_for_mixer_cycles(self)
	check(audio_drain.ok, "audio teardown observes two mixer cycles within 1s")
	print("AUDIO_TEARDOWN_RESULT ", JSON.stringify(audio_drain))
	check(not is_instance_valid(voice) and not voices.any(func(p): return is_instance_valid(p)), "scene exit releases every SFX voice")
	print("FEEDBACK_SFX_RESULT ", JSON.stringify({"checks": checks, "failures": failures}))
	quit(0 if failures.is_empty() else 1)

func voice_players(owner) -> Array[AudioStreamPlayer]:
	var out: Array[AudioStreamPlayer] = []
	for node in owner.get_children():
		if node is AudioStreamPlayer and node.bus == "SFX": out.append(node)
	return out

func is_cue_playing(owner, stream: AudioStream = null) -> bool:
	for player in voice_players(owner):
		if player.playing and (stream == null or player.stream == stream): return true
	return false

func stop_voice_players(owner) -> void:
	for player in voice_players(owner): player.stop()

func placement_origin(capture: AudioEffectCapture, owner) -> int:
	# A mixer block may finish between the request and the real player start.
	# Measure decoder priming from the same WAV, never from the tail under test.
	var reference := Feedback.PLACE.instantiate_playback()
	reference.start()
	var initial := reference.get_playback_position()
	reference.stop()
	var rate := AudioServer.get_mix_rate()
	for player in voice_players(owner):
		if player.playing and player.stream == Feedback.PLACE:
			# Take one consistent snapshot after the ordinary transaction.
			AudioServer.lock()
			var captured := capture.get_frames_available()
			var position := player.get_playback_position()
			AudioServer.unlock()
			return captured - roundi((position - initial) * rate)
	return -1

func take(capture: AudioEffectCapture, owner, settings, mode: String) -> Dictionary:
	stop_voice_players(owner)
	await create_timer(0.10).timeout
	capture.clear_buffer()
	var frames := PackedVector2Array()
	for i in range(3):
		await create_timer(0.01).timeout
	settings.cue_frame = -1
	settings.pending_capture = capture
	if mode == "click": settings.play_sfx("click")
	else:
		var pointer = PlacementPointer.new(owner)
		owner.interaction=pointer
		var id: int=owner.model._next_item_id
		arm(pointer,"plant",-1,Vector2i(10 if mode=="place" else 11,7))
		pointer._release_left(Vector2.ZERO)
		check(not owner.model.get_item(id).is_empty(), "Overlap take committed actual Decorate placement " + mode)
		owner.interaction=null
	var requested: int = settings.cue_frame
	settings.pending_capture = null
	check(requested >= 0, "Production cue dispatched " + mode)
	if requested < 0: return {}
	var lead := requested if mode == "click" else placement_origin(capture, owner)
	check(lead >= requested, "Playback origin follows the cue request " + mode)
	if lead < requested: return {}
	var started := Time.get_ticks_msec()
	var reported := false
	var both := false
	while Time.get_ticks_msec()-started < 530:
		if mode=="overlap" and not reported and Time.get_ticks_msec()-started>=100:
			settings.play_sfx("click")
			both=is_cue_playing(owner,settings.effects.place) and is_cue_playing(owner,settings.effects.click)
			reported=true
		await create_timer(.006).timeout
		var n := capture.get_frames_available()
		if n>0: frames.append_array(capture.get_buffer(n))
	var rate := AudioServer.get_mix_rate()
	var first := -1
	for i in range(lead,frames.size()):
		if frames[i].length_squared()>0.00001:
			first=i
			break
	var from := lead+int(.205*rate)
	var to := lead+int(.435*rate)
	check(first>=0,"Mixer records cue onset "+mode)
	check(frames.size()>=to, "Mixer supplied the complete tail window " + mode)
	var receipt := {"cue_frame":requested,"origin_frame":lead,"first_signal_frame":first,"frames":frames.size(),
		"discarded":capture.get_discarded_frames(),"rate":rate,"both":both}
	if first<0 or frames.size()<to:
		print("SFX_INCOMPLETE ",mode," ",JSON.stringify(receipt))
		return {}
	var sum := 0.0
	for i in range(from,to):sum+=frames[i].length_squared()
	var rms := sqrt(sum/maxi(1,2*(to-from)))
	receipt.tail_db = linear_to_db(maxf(1.0e-8,rms))
	return receipt

func verify_overlap(owner,settings) -> void:
	var bus := AudioServer.get_bus_index("SFX")
	var capture := AudioEffectCapture.new()
	capture.buffer_length=2.0
	var slot := AudioServer.get_bus_effect_count(bus)
	AudioServer.add_bus_effect(bus,capture)
	var click := await take(capture,owner,settings,"click")
	var place := await take(capture,owner,settings,"place")
	var mixed := await take(capture,owner,settings,"overlap")
	print("SFX_OVERLAP ", JSON.stringify({"click":click,"place":place,"overlap":mixed}))
	if not (click.is_empty() or place.is_empty() or mixed.is_empty()):
		check(place.tail_db>click.tail_db+20,"Positive control distinguishes the actual placement tail")
		check(mixed.discarded==0 and place.discarded==0 and click.discarded==0,"Audio capture did not drop frames")
		check(mixed.both,"Both decoder voices stay playing during the overlap")
		check(absf(place.tail_db-mixed.tail_db)<1.0,"Mixer confirms the placement tail is retained")
	stop_voice_players(owner)
	for i in range(16):settings.play_sfx("click")
	check(voice_players(owner).filter(func(p):return p.playing).size()==1,"Rapid clicks occupy one voice at most")
	for i in range(8):settings.play_sfx("place")
	check(voice_players(owner).filter(func(p):return p.playing).size()==4,"Fixed four slots allow repeated transaction cues and evict only click")
	check(not is_cue_playing(owner,settings.effects.click),"Crowded transaction cues take priority over incidental click")
	settings.play_sfx("click")
	check(not is_cue_playing(owner,settings.effects.click),"Incidental click cannot interrupt transaction cues")
	stop_voice_players(owner)
	AudioServer.remove_bus_effect(bus,slot)
