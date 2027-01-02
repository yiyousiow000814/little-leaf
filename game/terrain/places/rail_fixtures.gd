extends RefCounted
## #740 3a768287. Centimetre map points are in X,Z. The Y coordinates are
## the local deck, terrain or corresponding lamp-library socket.

const CHERRY_DELTA := Vector3(0., -.10, 1.)
const CRANE_DELTA := Vector3(0., .085, -1.8)
const FOREST_POST := Vector3(5026.73, 103.2813, 7786.09)
const DEPOT_LAMP := Vector3(8296.51, 54.581, 8378.73)


static func align_lamps(rows: Dictionary) -> void:
	# The older urban post remains in town_traffic; its light and glass are
	# streamed separately. The depot post also has a WorldLamps collider.
	for row in rows.old:
		match int(row[10]):
			12757:
				# Clear the six new treads at the foot of station 222.
				for j in [1, 8]:
					row[j] += CRANE_DELTA.y
					row[j+1] += CRANE_DELTA.z
			12007:
				row[1] = 46.30
				row[2] = 13109.60
				row[8] = 49.7995
				row[9] = 13109.60
			13809:
				row[0] = DEPOT_LAMP.x
				row[1] = DEPOT_LAMP.y-.0575
				row[2] = DEPOT_LAMP.z
				row[7] = DEPOT_LAMP.x
				row[8] = DEPOT_LAMP.y+3.382
				row[9] = DEPOT_LAMP.z


static func rural(page: String, data: Dictionary) -> void:
	if page not in ["32_32","19_30"]:
		return
	preload("res://terrain/depots/feet.gd").equipment(data)
	# Daylight-only previews use this lamp instead of WorldLamps.
	var forest := page == "19_30"
	var old := Vector2(5025.75, 7785.74) if forest else Vector2(8296.05, 8377.77)
	var to := FOREST_POST if forest else DEPOT_LAMP
	for row in data.get("bollard" if forest else "lamp", []):
		if Vector2(row[0],row[2]).distance_to(old) < .005:
			row[0] = to.x
			row[1] = to.y
			row[2] = to.z
			break


static func post_contact(page: Node3D, frame: Transform3D, mesh: Mesh) -> void:
	if frame.origin.distance_to(FOREST_POST) > .005:
		return
	var shape := CollisionShape3D.new()
	shape.shape = mesh.create_trimesh_shape()
	shape.shape.backface_collision = true
	var body := StaticBody3D.new()
	body.collision_layer = 8
	body.collision_mask = 0
	body.transform = frame
	body.add_child(shape)
	page.add_child(body)


static func crane(offset: int, raw: Array) -> void:
	var glass := offset == 5845
	if not glass and offset != 2014867:
		return
	var vertices: PackedVector3Array = raw[0].to_vector3_array()
	if vertices.size() != (144 if glass else 3550) * 3:
		push_error("Recheck Crane platform lamp spans")
		return
	for i in range(24 * 3, 36 * 3) if glass else range(516 * 3, 774 * 3):
		vertices[i] += CRANE_DELTA
	raw[0] = vertices.to_byte_array()


static func cherry(offset: int, raw: Array) -> void:
	var glass := offset == 5720
	if not glass and offset != 1503031:
		return
	var vertices: PackedVector3Array = raw[0].to_vector3_array()
	if vertices.size() != (216 if glass else 3352) * 3:
		push_error("Recheck cherry platform lamp spans")
		return
	for i in range(168 * 3, 192 * 3) if glass else range(1764 * 3, 2016 * 3):
		vertices[i] += CHERRY_DELTA
	raw[0] = vertices.to_byte_array()


static func maple(raw: Array) -> void:
	# Fence 2221. Move the sixth-to-last post 14 cm along the grade,
	# bringing the three adjacent rails with it. Cut the unused five bays
	# from all channels before the renderer and collision share this mesh.
	var vertices: PackedVector3Array = raw[0].to_vector3_array()
	if vertices.size() != 3036 * 3:
		push_error("Recheck maple yard fence 2221 spans")
		return
	var delta := Vector3(.13172, .00453, -.04358)
	for i in range(396 * 3, 408 * 3):
		vertices[i] += delta
	for i in range(1632 * 3, 1668 * 3):
		if vertices[i].x < 25214.:
			vertices[i] += delta
	raw[0] = vertices.to_byte_array()
	for c in 3:
		var stride := 48 if c == 2 else 36
		var layer: PackedByteArray = raw[c]
		raw[c] = layer.slice(0,408*stride) + layer.slice(468*stride,1668*stride) + layer.slice(1848*stride)
