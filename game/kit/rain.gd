extends Node3D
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
var _field: MultiMeshInstance3D
var _seconds := 0.0


## The full local X/Z extents include the eaves. Registering a node again
## updates its dimensions. A zero dimension removes the cover.
func shelter(node: Node3D, size: Vector2, height: float) -> void:
	if size.x <= 0.0 or size.y <= 0.0 or height <= 0.0:
		_covers.erase(node)
	else:
		_covers[node] = Vector3(size.x * 0.5, height, size.y * 0.5)


func set_weather(cam: Camera3D, rain: float, daylight: float, delta: float) -> void:
	var strength := clampf(rain, 0.0, 1.0)
	if strength <= 0.0 or not is_instance_valid(cam):
		if _field:
			_field.visible = false
		return
	if not _field:
		_build_field()
	_field.visible = true
	_seconds += maxf(0.0, delta)
	_field.global_position = Vector3(cam.global_position.x, ground_y, cam.global_position.z)
	_field.multimesh.visible_instance_count = ceili(DROP_COUNT * pow(strength, 0.74))
	_material.set_shader_parameter("elapsed", _seconds)
	_material.set_shader_parameter("strength", strength)
	_material.set_shader_parameter("daylight", clampf(daylight, 0.0, 1.0))
	_material.set_shader_parameter("ground_y", ground_y)
	_material.set_shader_parameter("has_shore", is_finite(shore_z))
	if is_finite(shore_z):
		_material.set_shader_parameter("shore_z", shore_z)
	_sync_roofs()


func _build_field() -> void:
	# Two quads share a seed. The streak becomes a spray at impact while
	# the horizontal second quad draws its expanding ring.
	var shape := SurfaceTool.new()
	shape.begin(Mesh.PRIMITIVE_TRIANGLES)
	for layer in 2:
		for uv in [Vector2.ZERO, Vector2.RIGHT, Vector2.ONE, Vector2.ZERO, Vector2.ONE, Vector2.DOWN]:
			shape.set_uv(uv)
			shape.add_vertex(Vector3(uv.x - 0.5, uv.y - 0.5, layer))
	var field := MultiMesh.new()
	field.transform_format = MultiMesh.TRANSFORM_3D
	field.use_custom_data = true
	field.mesh = shape.commit()
	field.instance_count = DROP_COUNT
	var rng := RandomNumberGenerator.new()
	rng.seed = 71451
	for i in DROP_COUNT:
		field.set_instance_transform(i, Transform3D.IDENTITY)
		field.set_instance_custom_data(i, Color(rng.randf(), rng.randf(), rng.randf(), rng.randf()))
	_material.shader = SHOWER
	_material.set_shader_parameter("field_width", FIELD_WIDTH)
	_field = MultiMeshInstance3D.new()
	_field.name = "Showers"
	_field.multimesh = field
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
		if Vector2(offset.x,offset.z).length() < FIELD_WIDTH*.6 + scale_xz*Vector2(extents.x,extents.y).length():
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
