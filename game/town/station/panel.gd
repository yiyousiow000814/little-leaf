extends StaticBody3D

# The pivot and rest angle are those in #740 facade.py, in shop coordinates.
# The mesh itself already includes the rest rotation. Only rotate the difference.
const DATA = preload("res://town/station/panel_data.gd").PANELS
var centre: float
var swing: float
var fraction := 0.0
var hold := 0.0

static func attach(shop: Node3D, id: String) -> StaticBody3D:
	var row: Array = DATA[id]
	var panel = load("res://town/station/panel.gd").new()
	panel.name = "Panel"
	panel.collision_layer = 16
	panel.collision_mask = 0
	panel.centre = float(row[0])
	var side := int(row[1])
	panel.swing = deg_to_rad(-side * (90 - int(row[2])))
	panel.position = Vector3(row[0] + side * .519, 0, -.105)
	shop.add_child(panel)
	panel._separate(shop.get_node(id + "_front"), row[3])
	if row.size() > 4:
		panel._separate(shop.get_node(id + "_glass"), row[4])
	var body := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(1.038, 2.15, .045)
	body.shape = box
	var rest := Basis(Vector3.UP, deg_to_rad(-side * int(row[2])))
	body.transform = Transform3D(rest, rest * Vector3(-side * .519, 1.115, .02))
	panel.add_child(body)
	return panel

func approach(world_position: Vector3, delta: float) -> void:
	var p: Vector3 = get_parent().to_local(world_position)
	# Leave room for the whole swing on the inside, including approach from a side.
	var width := 1.22 if p.z < 0.0 else .93
	if p.y > -.95 and p.y < 2.60 and absf(p.x - centre) < width and p.z > -3.1 and p.z < 2.3:
		hold = .48
	else:
		hold = maxf(0., hold - delta)
	var duration := .50 if hold > 0. else .82
	if absf(swing) < .4:
		duration *= .62
	var next := move_toward(fraction, 1. if hold > 0. else 0., delta / duration)
	if next != fraction:
		fraction = next
		rotation.y = swing * smoothstep(0., 1., fraction)

# Split the packed Godot 4.6 surface without decoding/recompressing any UVs,
# normals, AO or colours. Keep fixed vertices untouched and remove only indices.
func _separate(node: MeshInstance3D, info: Array) -> void:
	var src: Dictionary = node.mesh.get("_surfaces")[0]
	var count: int = src.vertex_count
	var a: int = info[2]
	var b: int = info[3]
	var lods: Array = src.get("lods", [])
	assert(info[0] == count and info[1] == src.index_count and info.size() == 5 + lods.size() / 2)
	var fixed := src.duplicate()
	var leaf := src.duplicate()
	var v: PackedByteArray = src.vertex_data
	# XYZ and tangent angle occupy 8 bytes, packed normals follow the positions.
	assert(v.size() == 12 * count and src.attribute_data.size() == 12 * count)
	leaf.vertex_count = b - a
	leaf.vertex_data = v.slice(a * 8, b * 8) + v.slice(count * 8 + a * 4, count * 8 + b * 4)
	leaf.attribute_data = src.attribute_data.slice(a * 12, b * 12)
	var fixed_lods := []
	var moving_lods := []
	var stride := 4 if count > 65536 else 2
	for level in range(1 + lods.size() / 2):
		var span: Array = info[level + 4]
		var src_idx: PackedByteArray = src.index_data if level == 0 else lods[level * 2 - 1]
		if span.is_empty():
			fixed_lods.append_array([lods[level * 2 - 2], src_idx])
			continue
		var lo: int = span[0]
		var hi: int = span[1]
		var fixed_idx := src_idx.slice(0, lo * stride) + src_idx.slice(hi * stride)
		var moving_idx := PackedByteArray()
		moving_idx.resize((hi - lo) * 2)
		for i in range(lo, hi):
			var k := src_idx.decode_u32(i * 4) if stride == 4 else src_idx.decode_u16(i * 2)
			moving_idx.encode_u16((i - lo) * 2, k - a)
		if level == 0:
			fixed.index_data = fixed_idx
			fixed.index_count = src.index_count - (hi - lo)
			leaf.index_data = moving_idx
			leaf.index_count = hi - lo
		else:
			fixed_lods.append_array([lods[level * 2 - 2], fixed_idx])
			moving_lods.append_array([lods[level * 2 - 2], moving_idx])
	if not lods.is_empty():
		fixed.lods = fixed_lods
		leaf.lods = moving_lods
	var frame := ArrayMesh.new()
	frame.set("_surfaces", [fixed])
	node.mesh = frame
	var moving := MeshInstance3D.new()
	var mesh := ArrayMesh.new()
	mesh.set("_surfaces", [leaf])
	moving.mesh = mesh
	moving.name = str(node.name) + "_swing"
	moving.material_override = node.material_override
	moving.position = -position
	# Compression uses the authored AABB. Tighten only culling, not decoding.
	moving.custom_aabb = AABB(Vector3(centre - .54, .03, -1.17), Vector3(1.08, 2.18, 1.18))
	moving.add_to_group("world_entry_leaf")
	add_child(moving)
