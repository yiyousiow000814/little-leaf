extends SceneTree
## Headless production model and painter-input assembly observations.
## Run in a disposable staged project. The Python verifier supplies the expected
## geometry. This script records generated calls, rather than inferring pixels
## or physical solids from a screenshot.

const Walls = preload("res://scripts/gameplay/cafe_walls.gd")
const Openings = preload("res://scripts/gameplay/cafe_wall_openings.gd")
const Dining = preload("res://scripts/gameplay/cafe_dining_sets.gd")
const Furniture = preload("res://scripts/rendering/illustrated_furniture.gd")
const DiningPlacement = preload("res://scripts/gameplay/dining_placement.gd")

class DiningContext extends RefCounted:
	var dining_sets: Array = []
	var items := {}

	func get_item(id: int) -> Dictionary:
		return items[id]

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

	func _face_line(_start, _finish, _color, _width):
		pass

	func _face_ellipse(_center, _size, _color):
		pass

	func _solid(points) -> Array:
		var result: Array = []
		for p in points:
			result.append([p.x, p.y])
		return result

class DiningPlaneProbe extends "res://scripts/rendering/illustrated_cafe.gd":
	var faces: Array = []

	var dining_lines: Array = []
	var dining_tops: Array = []
	var dining_corners: Array = []
	var oak_feet: Array = []

	# Observe the authored seat plane and let the actual top polygon reach poly().
	func _oak_slab(high: Array, ease: float, thickness: float):
		rounded_poly(high, ease, null)
		super._oak_slab(high, ease, thickness)

	func _oak_post(p: Vector2, foot: Vector2, shoulder: Vector2, w: float, cap: float, h: float, z0: float = 0.0):
		oak_feet.append([foot.x, foot.y])
		super._oak_post(p, foot, shoulder, w, cap, h, z0)

	# Side fills and decorative seams do not supply the tabletop contour.
	func _retained_fill(_points: PackedVector2Array, _tint: Color):
		pass

	func art_polyline(_shape: PackedVector2Array, _tint: Color, _width: float):
		pass

	func poly(points: Array, _color):
		var coords = []
		for vertex in points:
			coords.append([vertex.x, vertex.y])
		dining_corners.append(coords)

	func outlined_ellipse(center: Vector2, radii: Vector2, _color, _edge, _width=1.0):
		dining_tops.append([center.x, center.y, radii.x, radii.y])

	func table_observation(variant, turn):
		var style = Dining.style_for_variant(variant)
		faces = []
		dining_lines = []
		dining_corners = []
		dining_tops = []
		oak_feet = []
		if style == "legacy_bench":
			_original_bench_table(Vector2.ZERO)
		elif not dining_art.table(self, Vector2.ZERO, turn, style):
			_table_body(Vector2.ZERO)
		var picks = []
		for vertex in preload("res://scripts/rendering/table_work_contact.gd").geometry(style, turn).top:
			picks.append([vertex.x, vertex.y])
		var observation = {"variant":variant, "style":style, "pick":picks, "planes":dining_corners,
			"rims":dining_tops, "supports":dining_lines, "rounded":faces}
		if style == "basic":
			# The chair also emits poly and line; snapshot the table before the seat.
			observation["planes"] = dining_corners.duplicate()
			observation["supports"] = dining_lines.duplicate()
			observation["oak_feet"] = oak_feet.duplicate()
		return observation

	func rounded_poly(points: Array, _r: float, _c):
		var face: Array = []
		for point in points:
			face.append([point.x, point.y])
		faces.append(face)

	func line(start: Vector2, end: Vector2, _c, width = 1.0):
		dining_lines.append([[start.x,start.y],[end.x,end.y],width])

	func ellipse(_p: Vector2, _size: Vector2, _c):
		pass

class StationBoxProbe extends "res://scripts/rendering/illustrated_furniture.gd":
	var boxes: Array = []

	func box(x: float, z: float, w: float, d: float, lo: float, hi: float, top, front, side, back = ""):
		var at_floor := point(x, z, 0.0)
		var at_top := point(x, z, hi)
		var at_bottom := point(x, z, lo)
		var corners: Array = []
		for sign_pair in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1)]:
			var vertex := point(x + sign_pair.x * w * .5, z + sign_pair.y * d * .5, hi)
			corners.append([vertex.x, vertex.y])
		boxes.append({
			"center_local": [x, z],
			"size_local": [w, d],
			"source_height": [lo, hi],
			"presentation_height": [at_floor.y - at_bottom.y, at_floor.y - at_top.y],
			"top_corners": corners,
		})
		super.box(x, z, w, d, lo, hi, top, front, side, back)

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
		"dining_planes": _dining_planes(),
		"station_boxes": _station_boxes(),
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

# Build independently located, previously owned members. Bench is an old
# entitlement, never a request to buy another one. Reverse the item order to
# exercise ID ownership rather than relying on adjacent array indices.
func _connection(variant: String, turn: int) -> Dictionary:
	var model = DiningContext.new()
	var delta: Vector2i = [Vector2i.DOWN, Vector2i.LEFT, Vector2i.UP, Vector2i.RIGHT][turn]
	var table = {"id": 43, "kind": "table", "x": 2, "z": 3, "rot": turn}
	var seat = {"id": 17, "kind": "bench" if variant == "legacy_bench" else "chair",
		"x": 2 + delta.x, "z": 3 + delta.y, "rot": turn}
	var link = {"id": 43, "table_id": 43, "seat_id": 17, "rot": turn, "variant": variant,
		"paid_cost": Dining.VARIANTS[variant].price}
	var parts = [seat, table]
	var guest = {"table_id": 43, "chair_id": 17}
	model.items = {43: table, 17: seat}
	model.dining_sets = Dining.migrate(parts, [guest], [link])
	var moved = []
	for member in [17, 43]:
		moved.append(Dining.parts(model, 3, 6, (turn + 1) % 4, member))
	var stale = link.duplicate()
	stale.rot = (turn + 1) % 4
	var wrong_kind = seat.duplicate()
	wrong_kind.kind = "chair" if seat.kind == "bench" else "bench"
	var checks = {
		"connected": Dining.validate([link], parts, [guest]).ok,
		"stale_turn": Dining.validate([stale], parts, []).ok,
		"wrong_kind": Dining.validate([link], [table, wrong_kind], []).ok,
		"missing": Dining.validate([link], [table], []).ok,
		"wrong_guest": Dining.validate([link], parts, [{"table_id": 43, "chair_id": 18}]).ok,
	}
	for offset in [Vector2i.ZERO, delta * 2, Vector2i(1, 1)]:
		var displaced = seat.duplicate()
		displaced.x = 2 + offset.x
		displaced.z = 3 + offset.y
		checks["offset_%d_%d" % [offset.x, offset.y]] = Dining.validate([link], [table, displaced], []).ok
	return {"links": model.dining_sets, "moved": moved, "checks": checks}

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
				"connection": _connection(variant, turn),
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

func _dining_planes() -> Array:
	var artist = DiningPlaneProbe.new()
	artist.furniture_art.cache_enabled = false
	var model = DiningContext.new()
	var furniture = Furniture.new()
	var rows: Array = []
	for kind in Dining.PRODUCTS:
		var variant = Dining.variant_for_product(kind)
		for turn in range(4):
			var parts = Dining.parts(model, 6, 4, turn, -1, variant)
			var heading = Vector2(parts[1].x - parts[0].x, parts[1].z - parts[0].z)
			var service = DiningPlacement.layout(heading)
			var observed = artist.table_observation(variant, turn)
			artist.faces = []
			if parts[1].kind == "bench":
				furniture._draw_bench_part_legacy(artist, Vector2.ZERO, turn, false)
			else:
				artist._chair(Vector2.ZERO, turn, false, Dining.style_for_variant(variant))
			var plane = {
				"kind": kind, "turn": turn,
				"observed_table": observed,
				"dining_front": _pair(service.front),
				"dock_target_tiles": _pair(DiningPlacement.target_dock(-heading, true)),
				"plate": _pair(service.plate), "cup": _pair(service.cup),
				"service_plane_origin": _pair(DiningPlacement.plane(Vector2.ZERO)),
				"seat_top_polygon": artist.faces.back() if not artist.faces.is_empty() else [],
				"seat_basis": "furniture" if parts[1].kind == "bench" else "chair",
			}
			if kind == "table_set":
				plane["seat_center_shift"] = _pair(artist.Oak.oak(heading * artist.OAK_FRONT_RECESS * .5))
			else:
				plane["vase"] = _pair(service.vase)
			rows.append(plane)
	artist.free()
	return rows

func _station_boxes() -> Array:
	var artist = StoveProbe.new()
	var furniture = StationBoxProbe.new()
	var rows: Array = []
	for kind in ["counter", "sink", "stove_base", "beverage_base", "register"]:
		for turn in range(4):
			furniture.boxes = []
			if kind == "register":
				# The dispatch resets kitchen_height before applying checkout height.
				furniture.draw_item(artist, kind, Vector2.ZERO, turn, 0)
			else:
				furniture.draw_static_part(artist, kind, Vector2.ZERO, turn)
			rows.append({"kind": kind, "turn": turn, "boxes": furniture.boxes})
	artist.free()
	return rows

func _pair(point: Vector2) -> Array:
	return [point.x, point.y]
