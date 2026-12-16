extends SceneTree
## Run against a disposable game with compiled #567 resources. No save IO.
const Candidate = preload("res://scripts/rendering/asset_cafe.gd")
const Starter = preload("res://scripts/gameplay/cafe_starter_preset.gd")

class Host extends Node:
	var model = {"built_walls":[], "wall_attachments":[]}
	var editing = false
	var wall_detail = false

class EquipmentProbe extends RefCounted:
	var calls = []
	func _equipment(key, at, placement = Transform2D.IDENTITY):
		calls.append([key, at, placement])
		return true

func _equipment_order() -> bool:
	var writer = EquipmentProbe.new()
	var tool = Candidate.Tablet.new()
	var at = Vector2(1.25, -1.75)
	var original = preload("res://scripts/rendering/waiter_tablet_art.gd").new()
	for back in [true, false]:
		var side = "back" if back else "front"
		for mirror in [-1, 1]:
			for tick in 61:
				var near = Vector2(5 * mirror, -20)
				var far = Vector2(-5 * mirror, -20)
				var action = "taking_order" if tick < 60 else "idle"
				for artist in [tool, original]:
					artist.update(true, "waiter", action, "none", "none", tick / 60.0, back, near, far)
				writer.calls.clear()
				tool.draw_strap(writer, at)
				tool.draw_case(writer, at)
				tool.draw_tablet(writer, at)
				var expected = [["strap-"+side, at, Transform2D.IDENTITY],
					["case-"+side+("-empty" if original.ordering else "-stowed"), at, Transform2D.IDENTITY]]
				if original.ordering:
					expected.append(["tablet-"+side, at, original.tablet_transform])
				if writer.calls != expected or tool.near_hand != original.near_hand or tool.far_hand != original.far_hand:
					return false
	return true

func _initialize():
	_run.call_deferred()

func _check_alpha(view) -> bool:
	var cell = view.frame_library.cells.get("rig/disc")
	if cell == null:return false
	return cell.covers(Vector2.ZERO) and not cell.covers(cell.bounds.position) and not cell.covers(cell.bounds.end)

func _run():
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
	passed = passed and _check_alpha(view) and _equipment_order()
	print("Checked ",view.layouts.size()," layouts, ",view.frame_library.cells.size()," atlas cells. Valid ",passed)
	view.free()
	host.free()
	quit(0 if passed else 2)
