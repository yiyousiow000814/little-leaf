extends RefCounted
# All inputs are absolute survey coordinates in metres. Frame rotation is in
# radians, with the front of a house pointing along (-sin(a), cos(a)).
# The compiler records vertex spans, including spans within shared meshes.
var _moves := {}
var _groups := {}
var _collision := {}
var _lights := {}
var _market := []

class Move:
	var origin: Vector3
	var target: Vector3
	var rotation: Basis
	var angle: float
	var delta: float
	var entry: Dictionary

	func _init(home: Dictionary, pose: Dictionary):
		entry = pose
		origin = Vector3(home.door[0], home.base, home.door[1])
		target = Vector3(pose.door[0], pose.base, pose.door[1])
		angle = pose.angle
		delta = angle - atan2(-home.vector[0], home.vector[1])
		rotation = Basis(Vector3.UP, -delta)

	func point(v: Vector3) -> Vector3:
		return target + rotation * (v - origin)

	# Exported metadata uses [east, south, elevation] even though .bin uses XYZ.
	func coordinates(v: Array) -> Array:
		var xyz = point(Vector3(v[0], v[2], v[1]))
		return [xyz.x, xyz.z, xyz.y]

	func vertices(points: PackedVector3Array, start: int, count: int, normal: bool) -> PackedVector3Array:
		# Subtract the entry before rotating to avoid large-coordinate cancellation.
		if start == 0 and count == points.size():
			if normal:
				return Transform3D(rotation, Vector3.ZERO) * points
			var local = Transform3D(Basis.IDENTITY, -origin) * points
			return Transform3D(rotation, target) * local
		for i in range(start, start + count):
			points[i] = rotation * points[i] if normal else point(points[i])
		return points

	func update_home(home: Dictionary):
		home.door = entry.door.duplicate()
		home.base = entry.base
		home.vector = [-sin(angle), cos(angle)]
		# Keep original and dx as provenance; apply the same rigid transform to
		# the raw footprint parts, which may be offset from the actual sill.
		var source = home.source
		if source.has("door"):
			var door = coordinates([source.door[0], source.door[1], 0.])
			source.door = [door[0], door[1]]
		for part in source.parts:
			var pos = coordinates([part.x, part.y, 0.])
			part.x = pos[0]
			part.y = pos[1]
			part.angle += delta

	func update_record(record: Array):
		record[0] = coordinates(record[0])
		record[1] += delta

	func update_door(door: Dictionary):
		for key in ["hinge", "center", "focus"]:
			if door.has(key):
				door[key] = coordinates(door[key])
		door.yaw += delta
		for roller in door.get("rollers", []):
			roller[1] = coordinates(roller[1])

func _error(message: String) -> bool:
	push_error("Shell relocation: " + message)
	return false

func _valid_pose(pose) -> bool:
	if not pose is Dictionary or not pose.get("door") is Array or pose.door.size() != 2:
		return false
	for v in [pose.door[0], pose.door[1], pose.get("base"), pose.get("angle")]:
		if not (v is float or v is int) or not is_finite(v):
			return false
	return true

func prepare(survey: Dictionary, overrides: Dictionary, args: PackedStringArray) -> bool:
	for arg in args:
		if not arg.begins_with("--relocations="):
			continue
		var path = arg.trim_prefix("--relocations=")
		if not overrides.is_empty() or not FileAccess.file_exists(path):
			return _error("Conflicting or missing placement file " + path)
		var data = JSON.parse_string(FileAccess.get_file_as_string(path))
		if not data is Dictionary:
			return _error("Expected a dictionary of building IDs in " + path)
		overrides = data
	var homes = {}
	for home in survey.homes:
		homes[str(int(home.id))] = home
	for key in overrides:
		var id = str(key)
		if not homes.has(id) or _moves.has(id) or not _valid_pose(overrides[key]):
			return _error("Unknown or repeated ID, or invalid door/base/angle for " + id)
		_moves[id] = Move.new(homes[id], overrides[key])
	var registered = {}
	for stream in ["island", "shops", "homes"]:
		var path = "res://shell/%s_owners.json" % stream
		if not FileAccess.file_exists(path):
			return _error("Missing " + path)
		var data = JSON.parse_string(FileAccess.get_file_as_string(path))
		if not data is Dictionary or data.get("version") != 1 or not data.get("owners") is Dictionary:
			return _error("Unsupported ownership in " + path)
		_collision[stream] = []
		_lights[stream] = []
		for id in data.owners:
			var owner = data.owners[id]
			if stream == "shops" and id == "12108":
				_market = owner.lights
			if not _moves.has(id):
				continue
			var move = _moves[id]
			if not owner.groups.is_empty():
				if not registered.has(id):
					registered[id] = []
				registered[id].append(stream)
			_collision[stream].append([move, owner.collision])
			_lights[stream].append([move, owner.lights])
			for key in owner.groups:
				if not _groups.has(key):
					_groups[key] = []
				_groups[key].append([move, owner.groups[key]])
	for id in _moves:
		var streams = registered.get(id, [])
		if streams.is_empty() or (homes[id].theme == "home" and not (streams.has("island") and streams.has("homes"))):
			return _error("Incomplete building ownership for " + id)
	for id in _moves:
		_moves[id].update_home(homes[id])
	return true

func world_point(id: int, point: Vector3) -> Vector3:
	var move = _moves.get(str(id))
	return point if move == null else move.point(point)

func _owner(key: String):
	return _moves.get(key.get_slice("_", 0).trim_prefix("Home").trim_prefix("Shop"))

func update_metadata(stream: String, data: Dictionary):
	if _moves.is_empty():
		return
	for field in ["sites", "parts", "doors", "hens"]:
		var records = data.get(field, {})
		for key in records:
			var move = _owner(key)
			if move == null:
				continue
			var record = records[key]
			match field:
				"doors":
					move.update_door(record)
				"hens":
					record.start = move.coordinates(record.start)
					record.end = move.coordinates(record.end)
				_:
					move.update_record(record)
	for pair in _lights[stream]:
		var span = pair[1]
		for i in range(int(span[0]), int(span[0] + span[1])):
			var lamp = data.lights[i]
			lamp[0] = pair[0].coordinates(lamp[0])

func market_lamp(index: int) -> bool:
	if _market.is_empty():
		return false
	return index >= _market[0] and index < _market[0] + _market[1]

func collision(stream: String, points: PackedVector3Array) -> PackedVector3Array:
	for pair in _collision.get(stream, []):
		var span = pair[1]
		points = pair[0].vertices(points, int(span[0]), int(span[1]), false)
	return points

func geometry(key: String, points: PackedVector3Array, normal: bool) -> PackedVector3Array:
	for pair in _groups.get(key, []):
		var span = pair[1]
		points = pair[0].vertices(points, int(span[0]), int(span[1]), normal)
	return points
