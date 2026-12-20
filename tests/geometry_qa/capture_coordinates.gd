extends SceneTree
## Raw production coordinate API observations. Stage with tools/build/project_layout.py
## (tests=True), then run --script res://tests/geometry_qa/capture_coordinates.gd.
## The offline validator supplies the expected values and validates the marker.

const CafeModel = preload("res://scripts/core/cafe_model.gd")
const Furniture = preload("res://scripts/rendering/illustrated_furniture.gd")
const Kitchen = preload("res://scripts/rendering/kitchen_worktop_geometry.gd")
const Checkout = preload("res://scripts/rendering/cafe_checkout_art.gd")
const Interaction = preload("res://scripts/gameplay/cafe_interaction.gd")

class CameraContext extends Node:
	var model = CafeModel.new()
	var editing = true
	var wall_detail = false
	var compact_ui = null
	var illustration
	var paused = false
	var staff_states = []
	var selected_kind = ""
	var hover_cell = Vector2i.ZERO

	# Delegate the game shell's floor query to the production illustration.
	func _floor_cell(screen: Vector2) -> Vector2i:
		return illustration.screen_to_cell(screen)

class CameraProbe extends "res://scripts/rendering/asset_cafe.gd":
	func _ready():
		pass

	func _draw():
		pass

	# Capture the production matrix calculation in isolation from canvas drawing.
	func art_draw_set_transform_matrix(_value: Transform2D):
		pass

func _initialize():
	_capture.call_deferred()

func _capture():
	var revision = OS.get_environment("GEOMETRY_QA_SOURCE_REVISION")
	if revision.length() != 40 or not revision.is_valid_hex_number(false):
		printerr("Coordinate capture requires GEOMETRY_QA_SOURCE_REVISION (full Git SHA).")
		quit(2)
		return
	var report = {
		"capture_kind": "godot-production-coordinate-api-v1",
		"source_revision": revision,
		"godot": Engine.get_version_info().string,
		"cameras": [
			_camera("landscape", Vector2i(1360, 880), Vector2(12, -7), 0.8, false),
			_camera("portrait", Vector2i(540, 900), Vector2(-19, 11), 1.25, false),
			_camera("wall_detail", Vector2i(1024, 768), Vector2(32, 14), 1.1, true),
		],
		"transition": _camera_transition(),
		"picking": _ground_picking(),
		"seating": _seating_anchors(),
		"furniture": _furniture(),
		"heights": _heights(),
	}
	print("GEOMETRY_COORDINATE_OBSERVATIONS ", JSON.stringify(report, "", true, true))
	quit(0)

func _camera_fixture(viewport_size: Vector2i, detail: bool) -> Dictionary:
	var viewport = SubViewport.new()
	viewport.size = viewport_size
	viewport.render_target_update_mode = SubViewport.UPDATE_DISABLED
	root.add_child(viewport)
	var context = CameraContext.new()
	context.wall_detail = detail
	context.model.items.clear()
	context.model.dining_sets.clear()
	viewport.add_child(context)
	var art = CameraProbe.new()
	art.game = context
	context.illustration = art
	context.add_child(art)
	return {"viewport": viewport, "context": context, "art": art}

func _camera(id: String, viewport_size: Vector2i, pan: Vector2, zoom_request: float, detail: bool) -> Dictionary:
	var fixture = _camera_fixture(viewport_size, detail)
	var context = fixture.context
	var art = fixture.art
	art.pan_offset = pan
	art.zoom = zoom_request
	art.update_projection(false)
	var world_points = [
		Vector3.ZERO, Vector3(1, 0, 0), Vector3(0, 1, 0), Vector3(1, 1, 0),
		Vector3(0, 0, 23), Vector3(-2.75, 4.125, 19),
	]
	var ground_pixels = [Vector2(38, 64), Vector2(-16, 725), Vector2(732.5, 341.25)]
	var projected = []
	var inverse = []
	var cells = []
	for point in world_points:
		projected.append(_pair(art.iso(point.x, point.y, point.z)))
	for pixel in ground_pixels:
		inverse.append(_pair(art.screen_to_world(pixel)))
		cells.append(_cell(art.screen_to_cell(pixel)))
	var logical_position = Vector2(2.5, 3.5)
	art.stance_offsets["staff_qa"] = Vector2(0.375, -0.125)
	var visual = art._render_position("staff_qa", logical_position)
	var anchor = art.iso(visual.x, visual.y)
	var unit_scale = art.ui_scale * art.zoom * (1.55 if detail else 1.0)
	var character_points = []
	for face in [1.0, -1.0]:
		art.art_transform(anchor, 0.0, Vector2(face, 1) * unit_scale)
		character_points.append([
			_pair(art._art_transform * Vector2.ZERO),
			_pair(art._art_transform * Vector2(8, -10)),
		])
	var play_rect = art.camera_play_rect()
	var report = {
		"case": id,
		"viewport": [int(art.get_viewport_rect().size.x), int(art.get_viewport_rect().size.y)],
		"map_size": [context.model.visible_land_width(), context.model.visible_land_depth()],
		"play_rect": [_pair(play_rect.position), _pair(play_rect.size)],
		"wall_detail": context.wall_detail,
		"ui_scale": art.ui_scale,
		"zoom": art.zoom,
		"origin": _pair(art.origin),
		"tile": _pair(art.tile),
		"projection": projected,
		"ground_inverse": inverse,
		"ground_cells": cells,
		"visual_anchor": _pair(visual),
		"character_transform": character_points,
	}
	fixture.viewport.free()
	return report

func _camera_transition() -> Dictionary:
	var fixture = _camera_fixture(Vector2i(1360, 880), false)
	var art = fixture.art
	var viewport = fixture.viewport
	art.pan_offset = Vector2(12, -7)
	art.zoom = 0.8
	var resize_anchors = []
	var resize_zooms = []
	for size in [Vector2i(1360, 880), Vector2i(1100, 760), Vector2i(540, 900), Vector2i(1360, 880)]:
		viewport.size = size
		# Anchor preservation is tested separately from the viewport pan clamp.
		art.update_projection(false)
		var inspection_center = Vector2(size.x * .5, (size.y + 104) * .5)
		resize_anchors.append(_pair(art.screen_to_world(inspection_center)))
		resize_zooms.append(art.zoom)
	viewport.free()

	fixture = _camera_fixture(Vector2i(1360, 880), false)
	art = fixture.art
	art.pan_offset = Vector2(12, -7)
	art.zoom = 0.8
	art.update_projection()
	var interaction = Interaction.new(fixture.context)
	var pointer = Vector2(695, 470)
	var midpoint_delta = Vector2(29, -13)
	var zoom_anchors = [_pair(art.screen_to_world(pointer))]
	var zoom_levels = [art.zoom]
	interaction._zoom_factor_at(pointer, 1.2, midpoint_delta)
	zoom_anchors.append(_pair(art.screen_to_world(pointer + midpoint_delta)))
	zoom_levels.append(art.zoom)
	interaction._zoom_factor_at(pointer + midpoint_delta, 1.0 / 1.2, -midpoint_delta)
	zoom_anchors.append(_pair(art.screen_to_world(pointer)))
	zoom_levels.append(art.zoom)
	var zoom_final_origin = _pair(art.origin)
	var zoom_final_hover = _cell(fixture.context.hover_cell)
	fixture.viewport.free()
	return {"resize_anchors": resize_anchors, "resize_zooms": resize_zooms,
		"zoom_anchors": zoom_anchors, "zoom_levels": zoom_levels,
		"zoom_final_origin": zoom_final_origin, "zoom_final_hover": zoom_final_hover}

func _ground_picking() -> Dictionary:
	var fixture = _camera_fixture(Vector2i(1360, 880), false)
	var art = fixture.art
	var context = fixture.context
	# These exact canvas literals place probes on both sides of and on edges.
	# No production forward projection constructs the pointers under test.
	art.origin = Vector2(320, 420)
	art.tile = Vector2(39, 19.5)
	context.model.items.assign([
		{"id": 11, "kind": "table", "x": 1, "z": 3, "rot": 1},
		{"id": 90, "kind": "rug", "x": 2, "z": 3},
		{"id": 12, "kind": "chair", "x": 2, "z": 3, "rot": 1},
		{"id": 20, "kind": "rug", "x": 0, "z": 0},
		{"id": 21, "kind": "rug", "x": 0, "z": 0},
	])
	context.model.dining_sets.append({"table_id": 11, "seat_id": 12, "variant": "oak_single"})
	var interaction = Interaction.new(context)
	var pointers = [Vector2(251.75, 522.375), Vector2(261.5, 527.25), Vector2(300.5, 546.75),
		Vector2(295.625, 427.3125), Vector2(305.375, 432.1875),
		Vector2(305.375, 524.8125), Vector2(300.5, 527.25),
		# Keep all edge probes, plus solid table, paired seat and front rug.
		Vector2(242, 490.5), Vector2(281, 519), Vector2(320, 439.5)]
	var cells = []
	var items = []
	for pointer in pointers:
		cells.append(_cell(art.screen_to_cell(pointer)))
		items.append(interaction.pick_furniture(pointer))
	var view_membership = []
	for pointer in [Vector2.ZERO, Vector2(1359, 879), Vector2(1360, 879), Vector2(1359, 880), Vector2(-1, 0)]:
		view_membership.append(interaction._point_in_view(pointer))
	context.editing = false
	var play_pick = interaction.pick_furniture(pointers[8]) # Actual paired seat in Decorate.
	fixture.viewport.free()
	return {"ground_cells": cells, "logical_items": items, "view_membership": view_membership, "play_pick": play_pick}

func _seating_anchors() -> Dictionary:
	var fixture = _camera_fixture(Vector2i(1360, 880), false)
	var art = fixture.art
	var context = fixture.context
	context.editing = false
	art.origin = Vector2(320, 420)
	art.tile = Vector2(39, 19.5)
	context.model.items.assign([
		{"id": 101, "kind": "chair", "x": 2, "z": 3},
		{"id": 102, "kind": "table", "x": 3, "z": 3},
	])
	var guest = {"id": 201, "chair_id": 101, "table_id": 102, "x": 2.5, "z": 3.5,
		"phase": "arriving", "seated": true, "dismounting": false, "dismount_progress": 0.0}
	context.model.customers.append(guest)
	var chair_offsets = []
	var visual_anchors = []
	var canvas_anchors = []
	var logical_positions = []
	var sequence = [["arriving", 0.0, false, 0.0], ["eating", .1, false, 0.0],
		["eating", .1, false, 0.0], ["eating", .2, false, 0.0], ["leaving", .1, true, .35],
		["leaving", .1, true, 1.0], ["leaving", .2, true, 1.0]]
	for step in sequence:
		guest.phase = step[0]
		guest.dismounting = step[2]
		guest.dismount_progress = step[3]
		art.update_motion(step[1])
		var logical = Vector2(guest.x, guest.z)
		var anchor = art._render_position("guest_201", logical)
		chair_offsets.append(_pair(art.meal_chair_offsets[101]))
		visual_anchors.append(_pair(anchor))
		canvas_anchors.append(_pair(art.iso(anchor.x, anchor.y)))
		logical_positions.append(_pair(logical))
	fixture.viewport.free()
	return {"chair_offsets": chair_offsets, "visual_anchors": visual_anchors,
		"canvas_anchors": canvas_anchors, "logical_positions": logical_positions}

func _furniture() -> Array:
	var art = Furniture.new()
	art.origin = Vector2(-8, 33)
	var local_points = [Vector3.ZERO, Vector3(1, 0, 0), Vector3(0, 1, 0),
		Vector3(0.31, -0.22, 16), Vector3(-0.28, 0.37, 42)]
	var report = []
	for turn in range(4):
		art.turn = turn
		for mode in ["plain", "kitchen", "checkout"]:
			art.kitchen_height = mode == "kitchen"
			art.checkout_height = mode == "checkout"
			var points = []
			for point in local_points:
				points.append(_pair(art.point(point.x, point.y, point.z)))
			report.append({"turn": turn, "mode": mode, "points": points})
	return report

func _heights() -> Dictionary:
	var kitchen = []
	var checkout = []
	for height in [-4.0, 0.0, 1.0, 1.001, 14.5, 20.0, 28.999, 29.0, 29.001, 43.0]:
		kitchen.append(Kitchen.height(height))
		checkout.append(Checkout.height(height))
	return {"kitchen": kitchen, "checkout": checkout}

func _pair(value: Vector2) -> Array:
	return [value.x, value.y]

func _cell(value: Vector2i) -> Array:
	return [value.x, value.y]
