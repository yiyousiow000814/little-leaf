extends RefCounted
## Wall openings in metres. The origin is at the exterior face on the lower edge.
## +Z points outside. The door pivots inwards through a positive Y rotation.

const HINGE := Vector3(-0.631, 0.0, -0.301)
const OPEN_ANGLE := 92.0
const PLANTING_CENTER := Vector3(0, -0.108, 0.315)
const PLANTING_SIZE := Vector2(1.19, 0.236)


# Bake one surface per material, keeping the glass material live for dusk.
# The moving leaf uses a separate mesh, with its vertices relative to the pin.
class Batch:
	var surfaces := {}
	var offset := Vector3.ZERO
	var basis := Basis.IDENTITY
	var origin := Vector3.ZERO

	func append(kind: String, primitive: PrimitiveMesh, center: Vector3, axes: Basis) -> void:
		if not surfaces.has(kind):
			var tool := SurfaceTool.new()
			tool.begin(Mesh.PRIMITIVE_TRIANGLES)
			surfaces[kind] = tool
		var transform := Transform3D(basis * axes, origin + basis * center - offset)
		surfaces[kind].append_from(primitive, 0, transform)

	func block(kind: String, x: float, y: float, z: float, w: float, h: float, d: float,
			axes := Basis.IDENTITY) -> void:
		var part := BoxMesh.new()
		part.size = Vector3(w, h, d)
		append(kind, part, Vector3(x, y, z), axes)

	func rod(kind: String, a: Vector3, b: Vector3, radius: float, segments := 12) -> void:
		var along := (b - a).normalized()
		var side := along.cross(Vector3.BACK if absf(along.z) < 0.95 else Vector3.UP).normalized()
		var part := CylinderMesh.new()
		part.top_radius = radius
		part.bottom_radius = radius
		part.height = a.distance_to(b)
		part.radial_segments = segments
		part.rings = 0
		append(kind, part, (a + b) * 0.5, Basis(side, along, side.cross(along)))

	func bead(kind: String, x: float, y: float, z: float, radius: float) -> void:
		var part := SphereMesh.new()
		part.radius = radius
		part.height = 2.0 * radius
		part.radial_segments = 12
		part.rings = 6
		append(kind, part, Vector3(x, y, z), Basis.IDENTITY)

	func bake() -> ArrayMesh:
		var mesh := ArrayMesh.new()
		for kind in surfaces:
			var tool: SurfaceTool = surfaces[kind]
			tool.commit(mesh)
			mesh.surface_set_name(mesh.get_surface_count() - 1, kind)
		return mesh


# Reuse geometry within a kit instance. Materials belong to each placement.
var _meshes := {}


func _mount(parent: Node3D, label: String, mats: Dictionary) -> void:
	var mesh: ArrayMesh = _meshes[label]
	var part := MeshInstance3D.new()
	part.name = label
	part.mesh = mesh
	for i in mesh.get_surface_count():
		part.set_surface_override_material(i, mats[mesh.surface_get_name(i)])
	parent.add_child(part)


func _anchor(parent: Node3D, at: Vector3, yaw: float, label: String) -> Node3D:
	var root := Node3D.new()
	root.name = label
	root.transform = Transform3D(Basis(Vector3.UP, yaw), at)
	parent.add_child(root, true)
	return root


func window(parent: Node3D, at: Vector3, yaw: float, mats: Dictionary) -> void:
	var root := _anchor(parent, at, yaw, "Casement")
	if not _meshes.has("Window"):
		var b := Batch.new()
		_casement(b)
		_shutters(b)
		_planter(b)
		_meshes["Window"] = b.bake()
	_mount(root, "Window", mats)


func door(parent: Node3D, at: Vector3, yaw: float, mats: Dictionary) -> Node3D:
	var root := _anchor(parent, at, yaw, "Entrance")
	if not _meshes.has("Jamb"):
		var frame := Batch.new()
		var leaf := Batch.new()
		leaf.offset = HINGE
		_door_frame(frame)
		_door_leaf(leaf)
		_hinges(frame, leaf)
		_meshes["Jamb"] = frame.bake()
		_meshes["Leaf"] = leaf.bake()
	_mount(root, "Jamb", mats)
	var pivot := _anchor(root, HINGE, 0.0, "Hinge")
	_mount(pivot, "Leaf", mats)
	return pivot


# A three-step weather cap and a thin drip bead, common to both openings.
func _cap(b: Batch, y: float, span: float) -> void:
	b.block("trim", 0, y, 0.039, span, 0.097, 0.092)
	b.block("wood", 0, y + 0.057, 0.055, span + 0.045, 0.022, 0.119)
	b.block("trim", 0, y + 0.091, 0.083, span + 0.106, 0.053, 0.184, Basis(Vector3.RIGHT, 0.095))
	b.rod("trim", Vector3(-span * 0.5, y + 0.061, 0.154),
			Vector3(span * 0.5, y + 0.061, 0.154), 0.012)


func _casement(b: Batch) -> void:
	# A deep lined reveal surrounds a pair of recessed six-light sashes.
	b.block("wood", 0, 0.036, -0.13, 1.55, 0.072, 0.26)
	b.block("trim", 0, 1.436, -0.13, 1.55, 0.068, 0.26)
	b.block("trim", 0, 1.466, -0.277, 1.678, 0.103, 0.042)
	b.block("wood", 0, 0.037, -0.279, 1.674, 0.074, 0.12)
	b.block("stone", 0, 0.007, 0.093, 1.783, 0.087, 0.20)
	b.block("trim", 0, 0.053, 0.092, 1.746, 0.027, 0.202, Basis(Vector3.RIGHT, 0.065))
	_cap(b, 1.465, 1.688)
	for s in [-1.0, 1.0]:
		b.block("trim", s * 0.744, 0.737, -0.13, 0.062, 1.33, 0.26)
		b.block("trim", s * 0.775, 0.738, -0.278, 0.113, 1.35, 0.044)
		b.block("trim", s * 0.775, 0.736, 0.034, 0.118, 1.361, 0.077)
		b.block("wood", s * 0.712, 0.736, 0.027, 0.024, 1.364, 0.071)
		b.rod("trim", Vector3(s * 0.739, 0.059, 0.071), Vector3(s * 0.739, 1.415, 0.071), 0.011)
		var mid: float = s * 0.356
		for dx in [-0.323, 0.323]:
			b.block("trim", mid + dx, 0.737, -0.098, 0.062, 1.319, 0.087)
		for y in [0.114, 1.36]:
			b.block("trim", mid, y, -0.098, 0.584, 0.075, 0.087)
		b.block("trim", mid, 0.737, -0.097, 0.029, 1.171, 0.057)
		for y in [0.545, 0.953]:
			b.block("trim", mid, y, -0.097, 0.584, 0.033, 0.061)
		for dx in [-0.153, 0.153]:
			for cell in [Vector2(0.34, 0.378), Vector2(0.749, 0.376), Vector2(1.146, 0.353)]:
				b.block("glass", mid + dx, cell.x, -0.098, 0.28, cell.y, 0.016)
		b.block("metal", s * 0.031, 0.723, -0.15, 0.047, 0.121, 0.019)
		b.bead("brass", s * 0.031, 0.724, -0.17, 0.022)
	b.block("brass", 0, 0.724, -0.177, 0.097, 0.019, 0.014)


func _shutters(b: Batch) -> void:
	for s in [-1.0, 1.0]:
		# The inner stile sits close to the wall. The free edge lifts off it.
		b.origin = Vector3(1.111 * s, 0.739, 0.106)
		b.basis = Basis(Vector3.UP, -0.112 * s)
		for dx in [-0.228, 0.228]:
			b.block("paint", dx, 0, 0, 0.063, 1.309, 0.075)
		for y in [-0.608, 0.0, 0.608]:
			b.block("paint", 0, y, 0, 0.396, 0.093, 0.073)
		for half in [-1, 1]:
			for i in 6:
				var blade: float = half * (0.095 + i * 0.084)
				b.block("paint", 0, blade, 0, 0.398, 0.097, 0.021, Basis(Vector3.RIGHT, -0.56))
		for y in [-0.608, 0.608]:
			b.block("metal", -0.137 * s, y, 0.043, 0.274, 0.03, 0.012)
			for dx in [-0.226, -0.097, -0.021]:
				b.bead("brass", dx * s, y, 0.05, 0.009)
			b.rod("metal", Vector3(-0.268 * s, y - 0.044, 0.034),
					Vector3(-0.268 * s, y + 0.044, 0.034), 0.015)
		b.basis = Basis.IDENTITY
		b.origin = Vector3.ZERO
		for y in [0.131, 1.347]:
			b.block("metal", s * 0.814, y, 0.081, 0.078, 0.042, 0.016)
			b.bead("brass", s * 0.793, y, 0.089, 0.009)


func _planter(b: Batch) -> void:
	# Open rim with a soil surface. Flowers are supplied by the caller.
	b.block("wood", 0, -0.199, PLANTING_CENTER.z, 1.208, 0.182, 0.249)
	b.block("wood", 0, -0.188, 0.181, 1.21, 0.166, 0.031)
	b.block("wood", 0, -0.292, 0.315, 1.265, 0.036, 0.294)
	for i in 9:
		b.block("wood", (i - 4) * 0.138, -0.187, 0.449, 0.135, 0.182, 0.032)
	for z in [0.172, 0.458]:
		b.block("paint", 0, -0.095, z, 1.30, 0.042, 0.044)
		b.block("paint", 0, -0.262, z, 1.29, 0.043, 0.037)
	for s in [-1.0, 1.0]:
		b.block("wood", s * 0.62, -0.189, 0.315, 0.04, 0.17, 0.261)
		b.block("paint", s * 0.627, -0.094, 0.315, 0.046, 0.043, 0.247)
		b.block("paint", s * 0.635, -0.262, 0.315, 0.02, 0.043, 0.25)
		for y in [-0.095, -0.262]:
			b.bead("brass", 0.582 * s, y, 0.478, 0.008)
		var x: float = s * 0.421
		b.block("wood", x, -0.257, 0.051, 0.092, 0.431, 0.117)
		b.block("wood", x, -0.337, 0.232, 0.105, 0.057, 0.44)
		b.rod("wood", Vector3(x, -0.449, 0.075), Vector3(x, -0.332, 0.377), 0.029, 8)

func _door_frame(b: Batch) -> void:
	b.block("stone", 0, 0.008, -0.09, 1.396, 0.036, 0.414)
	b.block("metal", 0, 0.029, -0.151, 1.255, 0.006, 0.04)
	b.block("wood", 0, 2.344, -0.13, 1.4, 0.072, 0.26)
	b.block("trim", 0, 2.293, -0.143, 1.266, 0.031, 0.047)
	b.block("trim", 0, 2.354, -0.275, 1.524, 0.102, 0.033)
	_cap(b, 2.369, 1.526)
	for s in [-1.0, 1.0]:
		b.block("wood", s * 0.6665, 1.164, -0.13, 0.067, 2.288, 0.26)
		# The stop sits forward of the closed door and stays clear of its arc.
		b.block("trim", s * 0.617, 1.152, -0.143, 0.032, 2.25, 0.047)
		b.block("trim", s * 0.705, 1.173, -0.275, 0.12, 2.296, 0.034)
		b.block("trim", s * 0.693, 1.163, 0.031, 0.134, 2.321, 0.076)
		b.rod("trim", Vector3(s * 0.646, 0.270, 0.069), Vector3(s * 0.646, 2.24, 0.069), 0.014)
		b.block("stone", s * 0.701, 0.133, 0.047, 0.176, 0.268, 0.118)
		b.block("trim", s * 0.701, 0.273, 0.056, 0.182, 0.039, 0.125)
		b.block("trim", s * 0.693, 2.285, 0.054, 0.172, 0.118, 0.11)
		b.block("paint", s * 0.693, 2.286, 0.113, 0.061, 0.061, 0.011, Basis(Vector3.BACK, PI / 4.0))
		b.bead("brass", s * 0.693, 2.286, 0.122, 0.016)
	# Keeper let into the lock jamb.
	b.block("metal", 0.631, 1.055, -0.213, 0.005, 0.148, 0.075)


func _door_leaf(b: Batch) -> void:
	var mid := -0.214
	# Through stiles and rails, with matching inset details on both faces.
	for s in [-1.0, 1.0]:
		b.block("paint", s * 0.551, 1.169, mid, 0.138, 2.256, 0.078)
	b.block("paint", 0, 0.14, mid, 0.964, 0.198, 0.078)
	b.block("paint", 0, 1.116, mid, 0.964, 0.186, 0.078)
	b.block("paint", 0, 2.209, mid, 0.964, 0.176, 0.078)
	b.block("paint", 0, 0.631, mid, 0.082, 0.784, 0.078)
	for s in [-1.0, 1.0]:
		var x: float = s * 0.2615
		b.block("wood", x, 0.631, mid, 0.441, 0.784, 0.036)
		for i in 4:
			b.block("paint", x + (i - 1.5) * 0.109, 0.631, mid, 0.106, 0.758, 0.045)
		for face in [-1.0, 1.0]:
			var z: float = mid + 0.029 * face
			for dx in [-0.206, 0.206]:
				b.block("wood", x + dx, 0.631, z, 0.029, 0.781, 0.014)
			for y in [0.256, 1.006]:
				b.block("wood", x, y, z, 0.386, 0.03, 0.014)
	# Lights sit between actual dividing bars. There is no opaque backing.
	for x in [-0.161, 0.161]:
		b.block("wood", x, 1.665, mid, 0.037, 0.912, 0.058)
	b.block("wood", 0, 1.811, mid, 0.964, 0.046, 0.06)
	for x in [-0.329, 0.0, 0.329]:
		b.block("glass", x, 1.499, mid, 0.303, 0.58, 0.016)
		b.block("glass", x, 1.978, mid, 0.303, 0.288, 0.016)
	for face in [-1.0, 1.0]:
		var z: float = mid + 0.036 * face
		for y in [1.221, 2.109]:
			b.block("trim", 0, y, z, 0.972, 0.026, 0.02)
		for x in [-0.47, 0.47]:
			b.block("trim", x, 1.665, z, 0.025, 0.864, 0.02)
	# Rain deflector, with a rolled leading edge.
	b.block("wood", 0, 0.183, -0.145, 1.156, 0.044, 0.074, Basis(Vector3.RIGHT, 0.23))
	b.rod("brass", Vector3(-0.574, 0.175, -0.11), Vector3(0.574, 0.175, -0.11), 0.009)
	_handle(b)


func _handle(b: Batch) -> void:
	for face in [-1.0, 1.0]:
		var z: float = -0.214 + 0.04 * face
		var out := Vector3(0, 0, face)
		var center := Vector3(0.543, 1.077, z)
		b.block("metal", 0.543, 1.039, z, 0.074, 0.173, 0.012)
		for y in [0.9525, 1.1255]:
			b.rod("metal", Vector3(0.543, y, z), Vector3(0.543, y, z) + out * 0.006, 0.037, 20)
			b.bead("brass", 0.543, y + (0.018 if y > 1 else -0.018), z + face * 0.006, 0.006)
		b.rod("brass", center + out * 0.006, center + out * 0.017, 0.033, 20)
		b.rod("brass", center + out * 0.015, center + out * 0.063, 0.016)
		b.bead("brass", center.x, center.y, z + 0.076 * face, 0.038)
		var lock := Vector3(0.543, 0.999, z)
		b.rod("brass", lock + out * 0.005, lock + out * 0.011, 0.021, 16)
		b.block("metal", 0.543, 0.999, z + 0.011 * face, 0.004, 0.025, 0.003)


func _hinges(frame: Batch, leaf: Batch) -> void:
	# Alternating knuckles surround a common stationary pin on the room side.
	for y in [0.268, 1.154, 2.048]:
		frame.block("metal", -0.681, y, -0.296, 0.072, 0.149, 0.008)
		leaf.block("metal", -0.569, y, -0.257, 0.101, 0.149, 0.008)
		for i in 5:
			var center: Vector3 = HINGE + Vector3.UP * (y + (i - 2) * 0.03)
			var section := frame if i % 2 == 0 else leaf
			section.rod("metal", center - Vector3.UP * 0.0145,
					center + Vector3.UP * 0.0145, 0.0135)
			if i % 2 == 0:
				frame.block("metal", -0.651, center.y, -0.301, 0.034, 0.025, 0.009)
			else:
				leaf.block("metal", -0.62, center.y, -0.279, 0.011, 0.025, 0.044)
		frame.rod("brass", HINGE + Vector3.UP * (y - 0.083), HINGE + Vector3.UP * (y + 0.083), 0.007)
		for s in [-1.0, 1.0]:
			frame.bead("brass", HINGE.x, y + s * 0.082, HINGE.z, 0.012)
			frame.bead("brass", -0.682, y + s * 0.047, -0.3, 0.006)
			leaf.bead("brass", -0.546, y + s * 0.047, -0.261, 0.006)
