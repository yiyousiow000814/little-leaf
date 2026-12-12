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

func _equipment_order(view) -> bool:
	var writer = EquipmentProbe.new()
	var tool = view.directional_character.waiter_tablet
	var at = Vector2(1.25, -1.75)
	for back in [true, false]:
		var side = "back" if back else "front"
		for mirror in [-1, 1]:
			for tick in 61:
				var near = Vector2(5 * mirror, -20)
				var far = Vector2(-5 * mirror, -20)
				var action = "taking_order" if tick < 60 else "idle"
				var original = preload("res://scripts/rendering/waiter_tablet_art.gd").new()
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
	var node = preload("res://scripts/rendering/cafe_shape_2d.gd").new()
	root.add_child(node)
	var image = Image.create_empty(8, 8, false, Image.FORMAT_RGBA8)
	image.fill_rect(Rect2i(2, 2, 4, 4), Color.WHITE)
	var texture = ImageTexture.create_from_image(image)
	var basis = Transform2D(0.35, Vector2(17.5, 23.5)).scaled_local(Vector2(-2, 2))
	node.configure(&"draw_texture_rect", [texture, Rect2(0, 0, 8, 8), false], basis)
	node.material = view.premult
	var picker = view.character_pick_geometry
	var images = {texture:image}
	var center = node.get_global_transform_with_canvas() * Vector2(4,4)
	var edge = node.get_global_transform_with_canvas() * Vector2(0.5,0.5)
	var ok = picker._node_hit(node, center, 1.0, images) == picker.UNKNOWN
	node.painted_revision = node.paint_revision
	ok = ok and picker._node_hit(node, center, 1.0, images) == picker.HIT
	ok = ok and picker._node_hit(node, edge, 1.0, images) == picker.CLEAR
	ok = ok and picker._node_hit(node, center, 0.1, images) == picker.CLEAR
	node.material = CanvasItemMaterial.new()
	ok = ok and picker._node_hit(node, center, 1.0, images) == picker.UNKNOWN
	node.free()
	return ok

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
	if not view.sprite_bytes.is_empty():
		passed = passed and _check_alpha(view) and _equipment_order(view)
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
