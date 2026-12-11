extends SceneTree

const Illustration = preload("res://scripts/rendering/illustrated_cafe.gd")

func _initialize() -> void:
	_launch.call_deferred()

func _launch() -> void:
	if not "--fresh-review" in OS.get_cmdline_user_args():
		push_error("Launch the café art preview with --fresh-review to suppress saves.")
		quit(2)
		return
	var arguments := OS.get_cmdline_user_args()
	var path := "res://assets/art_review/painted_cafe.tres"
	if "--chibi" in arguments:path = "res://assets/art_review/human-anime.tres"
	elif "--vector-review" in arguments:path = "res://assets/art_review/human-vector.tres"
	elif "--native-pixel-review" in arguments:path = "res://assets/art_review/human-native-pixel.tres"
	elif "--human-illustrated" in arguments:path = "res://assets/art_review/human-illustrated.tres"
	elif "--human-pixel" in arguments:path = "res://assets/art_review/human-pixel.tres"
	Illustration.review_kit = load(path)
	if change_scene_to_file("res://main.tscn") != OK:
		quit(1)
