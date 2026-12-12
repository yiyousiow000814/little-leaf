extends SceneTree
## Run against a disposable game with compiled #567 resources. No save IO.
const Candidate = preload("res://scripts/rendering/asset_cafe.gd")
const Starter = preload("res://scripts/gameplay/cafe_starter_preset.gd")

class Host extends Node:
	var model = {"built_walls":[], "wall_attachments":[]}
	var editing = false
	var wall_detail = false

func _initialize():
	var digest = FileAccess.get_sha256(Candidate.BUNDLE)
	if Candidate.create("") != null or Candidate.create("0".repeat(64)) != null:
		quit(2)
		return
	var view = Candidate.create(digest)
	if not view or not view.ribbons or view.layouts.size() != 19:
		quit(2)
		return
	var host = Host.new()
	view.game = host
	var passed = true
	for layout in view.layouts:
		host.model.built_walls = layout.walls.duplicate(true)
		host.model.wall_attachments = layout.attachments.duplicate(true)
		view._select_layout()
		passed = passed and view.selected and view.active_layout.name == layout.name
		var previous = view.switches
		view._select_layout()
		passed = passed and previous == view.switches
		host.model.built_walls[0].x += 1
		view._select_layout()
		passed = passed and not view.selected
		host.model.built_walls.clear()
		view._select_layout()
		passed = passed and not view.selected
	var starter = Starter.structure()
	host.model.built_walls = starter.walls
	host.model.wall_attachments = starter.attachments
	view._select_layout()
	passed = passed and view.selected
	host.editing = true
	view._select_layout()
	passed = passed and not view.selected
	host.editing = false
	host.model.wall_attachments[0].offset += 0.1
	view._select_layout()
	passed = passed and not view.selected
	host.model.wall_attachments[0].offset = 0.5
	view._select_layout()
	passed = passed and view.selected
	for sweep in 2:
		for key in view.sprite_bytes:
			if view._sprite(key).is_empty():
				passed = false
	passed = passed and view.sprite_builds == view.sprite_bytes.size() and view.decoded_bytes <= 120000000
	print("Decodes ",view.sprite_builds," bytes ",view.decoded_bytes)
	print("Checked ",view.layouts.size()," layouts, ",view.sprite_bytes.size()," sprites. Valid ",passed)
	view.free()
	host.free()
	quit(0 if passed else 2)
