extends SceneTree

const EXPECTED = {
	"cloverlight-phrasefix-r3": "res://fallback/native-audio/Cloverlight_R3_NativeLoop.ogg",
	"petal-promenade-clarinet-main-r3": "res://fallback/native-audio/Petal_R3_NativeLoop.ogg",
	"fiesta-en-flor-trumpet-throughout-r4": "res://fallback/native-audio/Fiesta_R4_NativeLoop.ogg",
	"sunshine-skip-176-new-theme": "res://fallback/native-audio/Sunshine_Skip_NativeLoop.ogg",
}

func _initialize() -> void:
	print("WINDOWS_PACK_DRIVER_ENTERED")
	call_deferred("_verify")

func _fail(reason: String) -> void:
	printerr("WINDOWS_PACK_DRIVER_FAILURE: ", reason)
	quit(1)

func _verify() -> void:
	if not OS.has_feature("windows") or not OS.has_feature("pc"):
		_fail("wrong runtime feature set")
		return
	var scene := ResourceLoader.load("res://main.tscn", "PackedScene") as PackedScene
	if scene == null:
		_fail("packaged main scene missing")
		return
	var game := scene.instantiate()
	root.add_child(game)
	var ready = game.get("music_catalog_ready")
	if ready != true:
		_fail("packaged music catalog not ready")
		return
	var found: Dictionary = {}
	for id in EXPECTED:
		var path: String = EXPECTED[id]
		if not ResourceLoader.exists(path, "AudioStream"):
			_fail("missing resource " + path)
			return
		var direct := ResourceLoader.load(path, "AudioStream", ResourceLoader.CACHE_MODE_IGNORE) as AudioStreamOggVorbis
		if direct == null:
			_fail("not a packaged Ogg " + path)
			return
		game.call("_retire_music_player", id)
		if not game.call("_ensure_music_player", id):
			_fail("resolver rejected " + id)
			return
		var players: Dictionary = game.get("audio_players")
		var player := players.get(id) as AudioStreamPlayer
		var chosen: AudioStreamOggVorbis = null
		if player != null:
			chosen = player.stream as AudioStreamOggVorbis
		if chosen == null or chosen.resource_path != path or not chosen.loop or chosen.loop_offset != 0.0:
			_fail("resolver selected missing/wrong/nonlooping Ogg: " + id)
			return
		found[id] = {"path": chosen.resource_path, "class": chosen.get_class(), "loop": chosen.loop, "offset": chosen.loop_offset}
		game.call("_retire_music_player", id)
	print("WINDOWS_PACK_AUDIO_PASS ", JSON.stringify(found))
	quit(0)
