extends SceneTree
## Headless production model and painter-input assembly observations.
## Run in a disposable staged project. The Python verifier supplies the expected
## geometry. This script records generated calls, rather than inferring pixels
## or physical solids from a screenshot.

const Walls = preload("res://scripts/gameplay/cafe_walls.gd")
const Openings = preload("res://scripts/gameplay/cafe_wall_openings.gd")
const Dining = preload("res://scripts/gameplay/cafe_dining_sets.gd")
const Furniture = preload("res://scripts/rendering/illustrated_furniture.gd")

class DiningContext extends RefCounted:
	var dining_sets: Array = []

class StoveProbe extends Node2D:
	var faces: Array = []
	var lines: Array = []
	var polygons: Array = []
	var rims: Array = []

	func line(a: Vector2, b: Vector2, _color, _width: float = 1.0):
		lines.append([[a.x, a.y], [b.x, b.y]])

	func rounded_poly(points, _rounding, _color):
		faces.append(_solid(points))

	func poly(points, _color):
		polygons.append(_solid(points))

	func outlined_ellipse(center: Vector2, size: Vector2, _color, _edge, _width):
		rims.append({"center": [center.x, center.y], "radii": [size.x, size.y]})

	func ellipse(_center, _size, _color):
		pass

	func _solid(points) -> Array:
		var result: Array = []
		for p in points:
			result.append([p.x, p.y])
		return result

func _initialize():
	_capture.call_deferred()

func _capture():
	var revision = OS.get_environment("GEOMETRY_QA_SOURCE_REVISION")
	if revision.length() != 40 or not revision.is_valid_hex_number(false):
		printerr("Assembly capture requires GEOMETRY_QA_SOURCE_REVISION (full Git SHA).")
		quit(2)
		return
	var hosted: Array = []
	for axis in ["x", "z"]:
		for case in ["door", "window", "gap", "half", "perpendicular", "beyond_span", "unused_host", "overlap"]:
			hosted.append(_hosted(axis, case))
	var report = {
		"capture_kind": "godot-production-assembly-api-v1",
		"source_revision": revision,
		"godot": Engine.get_version_info().string,
		"hosted": hosted,
		"dining": _dining(),
		"stove": _stove(),
	}
	print("GEOMETRY_ASSEMBLY_OBSERVATIONS ", JSON.stringify(report, "", true, true))
	quit(0)

func _hosted(axis: String, case: String) -> Dictionary:
	var advance = 2 if case == "gap" else 1
	var second_axis = ("z" if axis == "x" else "x") if case == "perpendicular" else axis
	var second_x = 2 + advance if axis == "x" else 2
	var second_z = 3 if axis == "x" else 3 + advance
	var walls: Array = [
		Walls.installed("first", Walls.make(axis, 2, 3), 0, 0),
		Walls.installed("second", Walls.make(second_axis, second_x, second_z, "half" if case == "half" else "full"), 0, 0),
	]
	var kind = "window" if case == "window" else "door"
	var width = .70 if kind == "window" else 1.0
	var offset = 1.0
	if case == "beyond_span":
		offset = .35
	if case == "unused_host":
		offset = .3
		width = .35
	var opening_data = {"id": 200, "kind": kind, "wall_ids": ["first", "second"], "offset": offset, "width": width}
	var attachments: Array = [opening_data]
	if case == "overlap":
		attachments.append({"id": 201, "kind": "window", "wall_ids": ["first"], "offset": .55, "width": .70})
	var hosts: Array = []
	for wall in walls:
		var unit = Openings.wall_host(wall)
		hosts.append({"a": _pair(unit.a), "b": _pair(unit.b)})
	var opening = Openings.aperture(opening_data, walls)
	var perpendicular = Openings.wall_host(Walls.make("z", 2, 3))
	var result = {
		"axis": axis,
		"case": case,
		"members": hosts,
		"corner": {"a": _pair(perpendicular.a), "b": _pair(perpendicular.b)},
		"has_host": not opening.is_empty(),
		"support_accepted": Openings.installed_support_error(walls, attachments).is_empty(),
		"opening": {},
		"panels": [],
	}
	if not opening.is_empty():
		result.opening = {
			"a": _pair(opening.a), "b": _pair(opening.b), "bottom": opening.bottom, "top": opening.top,
			"host_a": _pair(opening.host.a), "host_b": _pair(opening.host.b),
			"wall_ids": opening.host.wall_ids,
		}
		result.panels = Openings.solid_panels(opening.host, walls, attachments)
	return result

func _dining() -> Array:
	# Production geometric assembly generation in an empty, save-free context.
	var model = DiningContext.new()
	var cases: Array = []
	for kind in ["table_set", "table_set_cottage", "table_set_retro", "table_set_refined", "table_set_legacy_bench"]:
		var variant = Dining.variant_for_product(kind)
		for turn in range(4):
			var parts = Dining.parts(model, 6, 4, turn, -1, variant)
			var metadata = {
				"id": parts[0].id, "table_id": parts[0].id, "seat_id": parts[1].id,
				"rot": turn, "variant": variant, "paid_cost": Dining.VARIANTS[variant].price,
			}
			cases.append({
				"kind": kind,
				"turn": turn,
				"parts": parts,
				"accepted": Dining.validate([metadata], parts, []).ok,
			})
	return cases

func _stove() -> Array:
	var art = Furniture.new()
	var artist = StoveProbe.new()
	var cases: Array = []
	for turn in range(4):
		artist.faces = []
		artist.lines = []
		artist.polygons = []
		artist.rims = []
		art.a = artist
		art.kitchen_height = true
		art.origin = Vector2.ZERO
		art.turn = turn
		art._stove_base()
		var base_lines = artist.lines.duplicate()
		artist.polygons = []
		art.draw_stove_vessel(artist, Vector2.ZERO, turn)
		cases.append({
			"turn": turn,
			"base_faces": artist.faces,
			"base_lines": base_lines,
			"vessel_polygons": artist.polygons,
			"vessel_rims": artist.rims,
			"food_anchor": _pair(Furniture.stove_food_surface(turn)),
		})
	artist.free()
	return cases

func _pair(point: Vector2) -> Array:
	return [point.x, point.y]
