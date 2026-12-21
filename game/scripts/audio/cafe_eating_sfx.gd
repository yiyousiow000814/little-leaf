extends RefCounted

# The supplied eating recording, with the previously prepared -7 dB gain.
const Feedback = preload("res://scripts/audio/cafe_feedback_sfx.gd")
const EATING = preload("res://assets/audio/sfx/eating_volume_v01.wav")

var game
var player: AudioStreamPlayer

func _init(owner_game):
	game = owner_game

func setup_audio():
	player = AudioStreamPlayer.new()
	player.name = "EatingSfx"
	player.bus = "SFX"
	player.stream = EATING
	game.add_child(player)

func stop():
	if is_instance_valid(player) and player.playing: player.stop()

func tick():
	var gain := _diner_gain() if _can_play() else 0.0
	if gain <= 0.0:
		stop()
		return
	# The WAV loops at 2.906 s, before the long quiet tail. Share one voice.
	player.volume_db = linear_to_db(gain)
	if not player.playing: player.play()

func _can_play() -> bool:
	var settings = game.settings_controls
	if settings == null or not settings.sfx_enabled or settings.sfx_volume <= 0.0: return false
	if game.paused or game.editing or game.loading or game.save_recovery_blocked or game.browser_suspended: return false
	if game.cafe_intro != null and game.cafe_intro.active: return false
	if game.compact_ui != null and game.compact_ui.viewport_too_small: return false
	if AudioServer.is_bus_mute(AudioServer.get_bus_index("Master")): return false
	return Feedback.zoom_gain(game.illustration) > 0.0

func _diner_gain() -> float:
	var strongest := 0.0
	for guest in game.model.customers:
		if str(guest.phase) != "eating" or not bool(guest.get("seated", false)): continue
		if not guest.get("mobility", {}).is_empty(): continue
		if bool(guest.get("withdrawn", false)) or bool(guest.get("meal_abandoned", false)): continue
		var record: Dictionary = game.service_guests.get(int(guest.id), {})
		if record.is_empty() or not is_same(record.guest, guest): continue
		if str(record.get("plate_owner", "")) != "table": continue
		var gain := Feedback.gain(game.illustration, Vector2(guest.x,guest.z), 40.0)
		strongest = maxf(strongest,gain)
		if strongest >= 1.0:break
	return strongest
