extends Node3D
var _climate_quality := preload("res://quality/access.gd").current()
## Camera-following rain. Register the centre of each sheltered footprint at
## floor height, then call set_weather each frame. All dimensions are in metres.

const SHOWER := preload("res://kit/rain.gdshader")
const DROP_COUNT := 12288
const FIELD_WIDTH := 48.0
## Global Y of the level splash plane. A finite shore_z ends it on the -Z side.
@export var ground_y := 0.0
var shore_z := -INF

var _covers := {}
var _roof_map: Image
var _roof_texture: ImageTexture
var _material := ShaderMaterial.new()
var _density := -1.
var _field: MultiMeshInstance3D
var _seconds := 0.0
var _streams := {}
var _runoff := 0.0
var storm_drift := Vector2.ZERO
var storm_drips := 0.
var _drips := ShaderMaterial.new()
var _terrain: Texture2D
var _bounds: Rect2
var _quads: ArrayMesh
var _drip_quads: ArrayMesh


## Linear data in world metres. R is dry ground elevation, G is water depth.
## Passing null releases the height field and restores the level ground plane.
func set_terrain(tex: Texture2D, bounds: Rect2) -> void:
	_terrain = tex if bounds.size.x > 0.0 and bounds.size.y > 0.0 else null
	_bounds = bounds
	for mat: ShaderMaterial in [_material, _drips]:
		if mat.shader:
			_bind_terrain(mat)


func _bind_terrain(mat: ShaderMaterial) -> void:
	mat.set_shader_parameter("has_terrain", _terrain != null)
	mat.set_shader_parameter("terrain", _terrain)
	if _terrain:
		mat.set_shader_parameter("bounds", Vector4(_bounds.position.x, _bounds.position.y,
				_bounds.size.x, _bounds.size.y))


## Register the two edges parallel to the house's local X axis. Heights are
## measured from its pivot. Re-register to resize, or pass zero width to remove.
func eaves(house: Node3D, y: float, half_width: float, half_depth: float) -> void:
	if _streams.has(house):
		_streams[house].queue_free()
		_streams.erase(house)
	if half_width <= 0.0 or half_depth <= 0.0:
		return
	if not _drips.shader:
		_drips.shader = SHOWER
		_drips.set_shader_parameter("runoff", true)
		_bind_terrain(_drips)
	var rng := RandomNumberGenerator.new()
	rng.seed = 6392 + _streams.size() * 113
	var drops := MultiMesh.new()
	drops.transform_format = MultiMesh.TRANSFORM_3D
	drops.use_custom_data = true
	drops.mesh = _drop_shape(true)
	var index := 0
	var count := maxi(1, roundi(half_width * 3.2))
	drops.instance_count = count * 4
	for face in [-1.0, 1.0]:
		# Keep the entrance free of drip lines, even at peak runoff.
		var gap := minf(1.04, half_width * .55) if face > 0. else 0.0
		for sign_x in [-1.0, 1.0]:
			for i in count:
				var fraction := (i + rng.randf_range(.16, .84)) / count
				var x: float = sign_x * lerpf(gap, half_width, fraction)
				var emitter := Vector3(x, y, face * (half_depth + .014))
				drops.set_instance_transform(index, Transform3D(Basis.IDENTITY, emitter))
				drops.set_instance_custom_data(index, Color(rng.randf(), rng.randf(), rng.randf(), face * .5 + .5))
				index += 1
	var line := MultiMeshInstance3D.new()
	line.name = "RoofRunoff"
	line.multimesh = drops
	_climate_quality.scatter(line, "weather")
	line.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	line.material_override = _drips
	line.custom_aabb = AABB(Vector3(-half_width, minf(y, 0.0), -half_depth),
			Vector3(2.0 * half_width, absf(y), 2.0 * half_depth)).grow(.48)
	line.visible = false
	line.top_level = true
	add_child(line, true)
	_streams[house] = line


func _weather_uniforms(mat: ShaderMaterial, amount: float, daylight: float) -> void:
	mat.set_shader_parameter("elapsed", _seconds)
	mat.set_shader_parameter("storm_drift",storm_drift)
	mat.set_shader_parameter("strength", amount)
	mat.set_shader_parameter("daylight", clampf(daylight, 0.0, 1.0))
	mat.set_shader_parameter("ground_y", ground_y)
	mat.set_shader_parameter("has_shore", is_finite(shore_z))
	if is_finite(shore_z):
		mat.set_shader_parameter("shore_z", shore_z)


func _sync_eaves(cam: Camera3D, strength: float, daylight: float, dt: float) -> void:
	if _streams.is_empty():
		_runoff = 0.0
		return
	# A roof saturates quickly but sheds its stored water over several seconds.
	var rate := 2.6 if strength > _runoff else .56
	_runoff = lerpf(_runoff, strength, 1.0 - exp(-dt * rate))
	_weather_uniforms(_drips, _runoff, daylight)
	for house in _streams.keys():
		var line: MultiMeshInstance3D = _streams[house]
		if not is_instance_valid(house) or not house.is_inside_tree():
			line.queue_free()
			_streams.erase(house)
			continue
		line.visible = _runoff > .012 and is_instance_valid(cam) and house.is_visible_in_tree()
		if line.visible:
			line.global_transform = house.global_transform
			# Include the full fall, even when the source eave is off camera.
			var local_y := line.to_local(Vector3(line.global_position.x, ground_y, line.global_position.z)).y
			if local_y - .45 < line.custom_aabb.position.y:
				line.custom_aabb = line.custom_aabb.expand(Vector3(0, local_y - .5, 0))


## The full local X/Z extents include the eaves. Registering a node again
## updates its dimensions. A zero dimension removes the cover.
func shelter(node: Node3D, size: Vector2, height: float) -> void:
	if size.x <= 0.0 or size.y <= 0.0 or height <= 0.0:
		_covers.erase(node)
	else:
		_covers[node] = Vector3(size.x * 0.5, height, size.y * 0.5)


func set_weather(cam: Camera3D, rain: float, daylight: float, delta: float) -> void:
	var strength := clampf(rain, 0.0, 1.0)
	var dt := maxf(0.0, delta)
	_seconds += dt
	_sync_eaves(cam, maxf(strength,storm_drips), daylight, dt)
	if strength <= 0.0 or not is_instance_valid(cam):
		if _field:
			_field.visible = false
		return
	if not _field:
		_build_field()
	_field.visible = true
	_field.global_position = Vector3(cam.global_position.x, ground_y, cam.global_position.z)
	var density := pow(strength, 0.74)
	if density != _density:
		_density = density
		_field.set_meta("quality_density", density)
		_climate_quality.scatter(_field, "weather")
	_weather_uniforms(_material, strength, daylight)
	_sync_roofs()


func _drop_shape(runoff := false) -> ArrayMesh:
	var cached := _drip_quads if runoff else _quads
	if cached:
		return cached
	# Two quads share a seed. The streak becomes a spray at impact while
	# the horizontal second quad draws its expanding ring.
	var shape := SurfaceTool.new()
	shape.begin(Mesh.PRIMITIVE_TRIANGLES)
	# Roof runoff adds a short feeder thread anchored at the eave.
	for layer in (3 if runoff else 2):
		for uv in [Vector2.ZERO, Vector2.RIGHT, Vector2.ONE, Vector2.ZERO, Vector2.ONE, Vector2.DOWN]:
			shape.set_uv(uv)
			shape.add_vertex(Vector3(uv.x - 0.5, uv.y - 0.5, layer))
	cached = shape.commit()
	if runoff:
		_drip_quads = cached
	else:
		_quads = cached
	return cached


func _build_field() -> void:
	var field := MultiMesh.new()
	field.transform_format = MultiMesh.TRANSFORM_3D
	field.use_custom_data = true
	field.mesh = _drop_shape()
	field.instance_count = DROP_COUNT
	var rng := RandomNumberGenerator.new()
	rng.seed = 71451
	for i in DROP_COUNT:
		field.set_instance_transform(i, Transform3D.IDENTITY)
		field.set_instance_custom_data(i, Color(rng.randf(), rng.randf(), rng.randf(), rng.randf()))
	_material.shader = SHOWER
	_bind_terrain(_material)
	_material.set_shader_parameter("field_width", FIELD_WIDTH)
	_field = MultiMeshInstance3D.new()
	_field.name = "Showers"
	_field.multimesh = field
	_field.set_meta("quality_random", true)
	_field.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_field.material_override = _material
	_field.custom_aabb = AABB(Vector3(-28, -3, -28), Vector3(56, 35, 56))
	add_child(_field)
	_field.top_level = true


func _sync_roofs() -> void:
	for node in _covers.keys():
		if not is_instance_valid(node) or not node.is_inside_tree():
			_covers.erase(node)
	# Only upload roofs close enough to intersect a camera-relative drop.
	var nearby := []
	for node:Node3D in _covers:
		var extents:Vector3 = _covers[node]
		var offset := node.global_position - _field.global_position
		var scale_xz := maxf(node.global_basis.x.length(),node.global_basis.z.length())
		if Vector2(offset.x,offset.z).length() < FIELD_WIDTH*.6 + scale_xz*Vector2(extents.x,extents.z).length():
			nearby.append(node)
	var rows := maxi(1, nearby.size())
	var resize := not _roof_map or _roof_map.get_height() != rows
	if resize:
		_roof_map = Image.create(2, rows, false, Image.FORMAT_RGBAF)
	var changed := resize
	var row := 0
	for node: Node3D in nearby:
		var t := node.global_transform
		var span: Vector3 = _covers[node]
		var x := Vector2(t.basis.x.x, t.basis.x.z).normalized()
		var rect := Color(t.origin.x, t.origin.z, span.x * t.basis.x.length(), span.z * t.basis.z.length())
		var axis := Color(x.x, x.y, t.origin.y, t.origin.y + span.y * t.basis.y.length())
		if resize or rect != _roof_map.get_pixel(0, row) or axis != _roof_map.get_pixel(1, row):
			_roof_map.set_pixel(0, row, rect)
			_roof_map.set_pixel(1, row, axis)
			changed = true
		row += 1
	if resize:
		_roof_texture = ImageTexture.create_from_image(_roof_map)
		_material.set_shader_parameter("roofs", _roof_texture)
	elif changed:
		_roof_texture.update(_roof_map)
	_material.set_shader_parameter("cover_count", nearby.size())
