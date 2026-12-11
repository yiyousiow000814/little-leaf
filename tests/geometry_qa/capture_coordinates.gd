extends SceneTree
## Raw production coordinate API observations. Stage with tools/build/project_layout.py
## (tests=True), then run --script res://tests/geometry_qa/capture_coordinates.gd.
## The offline validator supplies the expected values and validates the marker.

const CafeModel = preload("res://scripts/core/cafe_model.gd")
const Furniture = preload("res://scripts/rendering/illustrated_furniture.gd")
const Kitchen = preload("res://scripts/rendering/kitchen_worktop_geometry.gd")
const Checkout = preload("res://scripts/rendering/cafe_checkout_art.gd")

class CameraContext extends Node:
	var model = CafeModel.new()
	var editing = true
	var wall_detail = false
	var compact_ui = null

class CameraProbe extends "res://scripts/rendering/illustrated_cafe.gd":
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
		"furniture": _furniture(),
		"heights": _heights(),
	}
	print("GEOMETRY_COORDINATE_OBSERVATIONS ", JSON.stringify(report, "", true, true))
	quit(0)

func _camera(id: String, viewport_size: Vector2i, pan: Vector2, zoom_request: float, detail: bool) -> Dictionary:
	var viewport = SubViewport.new()
	viewport.size = viewport_size
	viewport.render_target_update_mode = SubViewport.UPDATE_DISABLED
	root.add_child(viewport)
	var context = CameraContext.new()
	context.wall_detail = detail
	context.model.items.clear()
	viewport.add_child(context)
	var art = CameraProbe.new()
	art.game = context
	context.add_child(art)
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
	for point in world_points:
		projected.append(_pair(art.iso(point.x, point.y, point.z)))
	for pixel in ground_pixels:
		inverse.append(_pair(art.screen_to_world(pixel)))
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
		"visual_anchor": _pair(visual),
		"character_transform": character_points,
	}
	viewport.free()
	return report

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
