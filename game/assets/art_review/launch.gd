extends SceneTree

const Illustration = preload("res://scripts/rendering/illustrated_cafe.gd")

func _initialize() -> void:
	_launch.call_deferred()

func _launch() -> void:
	if not "--fresh-review" in OS.get_cmdline_user_args():
		push_error("Launch the café art preview with --fresh-review to suppress saves.")
		quit(2)
		return
	Illustration.review_kit = load("res://assets/art_review/painted_cafe.tres")
	if change_scene_to_file("res://main.tscn") != OK:
		quit(1)
