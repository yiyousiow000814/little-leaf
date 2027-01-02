extends Node3D
## The two lit strips are streamed independently. Keep camera, clock and
## precipitation tied to the connected world, including manual camera tours.
var world
var elapsed := 0.

func setup(host:Node3D):
	world=host
	for install in [preload("res://terrain/night/quay.gd"),preload("res://terrain/night/star.gd"),preload("res://terrain/night/star_arcade.gd")]:
		var area=install.new()
		area.name=install.resource_path.get_file().get_basename()
		add_child(area)
		area.setup(world)

func _process(delta):
	elapsed+=delta
	for area in get_children():
		area.tick(world.cam.global_position,elapsed)
