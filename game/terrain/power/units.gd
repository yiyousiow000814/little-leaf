extends Node
## Services are attached after foundations and sky, before the first world focus.
var host
var seconds:=0.

func setup(world):
	host=world
	for unit in [preload("res://terrain/power/dam/main.gd"), preload("res://terrain/power/solar/main.gd"), preload("res://terrain/power/sea/main.gd"), preload("res://terrain/power/waste/main.gd"), preload("res://terrain/power/roofs/main.gd")]:
		var scene=unit.new()
		scene.name=unit.resource_path.get_base_dir().get_file()
		add_child(scene)
		scene.setup(world)

func _process(delta):
	seconds+=delta
	follow()

func follow():
	for scene in get_children():
		scene.tick(host.cam.global_position,seconds)
