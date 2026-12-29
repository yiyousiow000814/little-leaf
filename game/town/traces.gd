extends RefCounted

# Tiny household details share geometry. The only transforms here are local to
# the house, so placement survives a change to the street plan.
const DIR = "res://town/traces/"
var bank: FileAccess
var spans: Dictionary
var plans: Dictionary
var mounts: Dictionary
var cache: Dictionary
var material: StandardMaterial3D
var area = ""

func _mesh(kind: String) -> ArrayMesh:
	if cache.has(kind):
		return cache[kind]
	var span = spans[kind]
	bank.seek(int(span[0]))
	var raw = bank.get_buffer(int(span[1])).decompress(int(span[2]), FileAccess.COMPRESSION_DEFLATE)
	var arrays = []
	arrays.resize(Mesh.ARRAY_MAX)
	var n = int(span[3])
	arrays[Mesh.ARRAY_VERTEX] = raw.slice(0,12*n).to_vector3_array()
	arrays[Mesh.ARRAY_NORMAL] = raw.slice(12*n,24*n).to_vector3_array()
	arrays[Mesh.ARRAY_COLOR] = raw.slice(24*n).to_color_array()
	var part = ArrayMesh.new()
	part.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
	part.surface_set_material(0,material)
	cache[kind] = part
	return part

func _load_district(district: String):
	if bank == null:
		bank = FileAccess.open(DIR+"marks.bin", FileAccess.READ)
		if FileAccess.file_exists(DIR+"mounts.bin"):
			var weights := FileAccess.open(DIR+"mounts.bin", FileAccess.READ)
			var size := weights.get_32()
			var packed := weights.get_buffer(weights.get_length()-4)
			mounts = JSON.parse_string(packed.decompress(size,FileAccess.COMPRESSION_DEFLATE).get_string_from_utf8())
		spans = JSON.parse_string(FileAccess.get_file_as_string(DIR+"marks.json"))
		material = StandardMaterial3D.new()
		material.vertex_color_use_as_albedo = true
		material.vertex_color_is_srgb = true
		material.roughness = .79
		material.cull_mode = BaseMaterial3D.CULL_DISABLED
	if area != district:
		plans = JSON.parse_string(FileAccess.get_file_as_string(DIR+district+".json"))
		# #740 cd169154f. The station twelve no longer instantiate the
		# optional story illustrations, including their moving grip marks.
		# Do this upstream of both paths, without editing the furnished rooms.
		if district == "leaf":
			for key in preload("res://terrain/rooms/decor/station.gd").STREET:
				plans.erase(key)
		area = district

# A flour trace needs to turn with the same leaf and inherit its actual
# hinge correction. The first field here identifies an interior door, not X.
func on_leaves(leaves: Array, district: String, id: String):
	if leaves.is_empty() or not FileAccess.file_exists(DIR+district+".json"):
		return
	_load_district(district)
	for row in plans.get(id, []):
		if not row[0].begins_with("Z/grip"):
			continue
		var n := int(row[1])
		if n < 0 or n >= leaves.size():
			continue
		var leaf: Node3D = leaves[n]
		var part := MeshInstance3D.new()
		part.mesh = _mesh(row[0])
		part.position = Vector3(row[3],row[2],0)
		# The thinnest specks are 0.35 mm high. Allow clearance for
		# world-space precision when an open leaf is far from the origin.
		if row[0] in ["Z/grip_flour","Z/grip_honey","Z/grip_blue"]:
			part.position.y += .00057
		preload("res://quality/access.gd").current().distance(part,"scenery",0.,8.)
		part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		leaf.add_child(part)

func place(parent: Node3D, district: String, id: String):
	_load_district(district)
	var items: Array = plans.get(id, [])
	var shifts: Array = mounts.get(district,{}).get(id,[])
	for i in items.size():
		var row: Array = items[i]
		if row[0].begins_with("Z/grip"):
			continue
		var part = MeshInstance3D.new()
		part.mesh = _mesh(row[0])
		part.position = Vector3(row[1],row[2],row[3])
		part.rotation.y = row[4]
		for fix in shifts:
			if int(fix[0]) == i and fix[1] == row[0]:
				part.position += Vector3.UP*float(fix[3])-part.basis.z*float(fix[2])
				if fix.size() == 6:
					part.position += Vector3(fix[4],0.,fix[5])
				break
		preload("res://quality/access.gd").current().distance(part,"scenery",0.,16.)
		# Full-size additions need a contact shadow. Keep small, nearly
		# flush wear marks out of the shadow map to avoid dark outlines.
		var extent: Vector3 = part.mesh.get_aabb().size
		if extent.y < .18 or minf(extent.x,extent.z) < .095:
			part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		parent.add_child(part)
