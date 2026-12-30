extends RefCounted
## The atlas records a stream offset, not a district material name. Recover
## the named sections from the same baked streams as town/district.gd.
const DIR := "res://town/sylvan/"
const WATER := ["ElfPool", "ElfCascade", "ElfGlimmer", "ElfWeir"]
const TREE := ["ElderBark", "ElderLeaves", "ElderGlow", "ElfTrail", "ElfFern", "Timber"]
var first: int
var ready := false
var offsets := {}  # Only touched by the places reader.
var pool_parts := []  # Published before the reader submits the first pool cell.
var pool: MeshInstance3D
var river: ShaderMaterial
var basin: Vector4
var users := 0

func reserve(materials: Array):
	first = materials.size()
	materials.resize(first + WATER.size() + TREE.size())

func index_for(source: String, offset: int) -> int:
	if not offsets.has(source):
		var names := {}
		offsets[source] = names
		var stem := source.get_file().get_basename().left(-2)
		if not stem in ["fixtures", "streets", "town_traffic", "yards"]:
			return -1
		var rows = JSON.parse_string(FileAccess.get_file_as_string(DIR + stem + ".json")).streams
		var stream := FileAccess.open("res://" + source, FileAccess.READ)
		for row in rows[int(source.get_basename().right(2))]:
			var slot := WATER.find(row[0])
			if slot >= 0:
				names[stream.get_position()] = first + slot
				if slot == 0:
					pool_parts.append([source, stream.get_position()])
			elif row[0] in TREE:
				names[stream.get_position()] = first + WATER.size() + TREE.find(row[0])
			# Positions, normals, vertex paint, indices.
			for i in 4:
				stream.get_32()
				var length := stream.get_32()
				stream.seek(stream.get_position() + length)
	return offsets[source].get(offset, -1)

func prepare(places):
	# Defer the elevation texture and shader setup until the first actual
	# upload, when the world has also finished installing its weather rig.
	if ready:
		return
	# The standalone stream verifier attaches places directly to the root.
	var sky = places.get_parent().get("sky")
	var info = JSON.parse_string(FileAccess.get_file_as_string(DIR + "earth.json"))
	var extent := Vector4(info.origin[0], info.origin[1], info.size[0], info.size[1])
	var fp := FileAccess.open(DIR + "ground.bin", FileAccess.READ)
	fp.get_32()
	var lots := fp.get_32()
	fp.seek(fp.get_position() + lots)
	var height := Image.create_from_data(int(extent.z) + 1, int(extent.w) + 1,
			false, Image.FORMAT_RF, places.block(fp))
	var elevation := ImageTexture.create_from_image(height)
	var grain := NoiseTexture2D.new()
	var noise := FastNoiseLite.new()
	noise.frequency = .21
	grain.noise = noise
	grain.seamless = true
	for i in WATER.size() + TREE.size():
		var m := ShaderMaterial.new()
		if i < WATER.size():
			m.shader = preload("res://town/elf_water.gdshader")
			m.set_shader_parameter("mode", i)
			m.set_shader_parameter("elevation", elevation)
			m.set_shader_parameter("extent", extent)
		else:
			m.shader = preload("res://town/elder.gdshader")
			m.set_shader_parameter("mode", i - WATER.size())
		m.set_shader_parameter("grain", grain)
		m.set_shader_parameter("daylight", 1.)
		if sky:
			sky.receivers.append(m)
		places.materials[first + i] = m
	if sky:
		sky.advance(0.)
	ready = true

func attach_pool(places, cell: Node3D):
	# Four contiguous sections (930 vertices) span three atlas cells. Show
	# them as a single mesh even when only one of those cells is resident.
	if not pool:
		prepare(places)
		var data := [PackedByteArray(), PackedByteArray(), PackedByteArray()]
		for part in pool_parts:
			var fp := FileAccess.open("res://" + part[0], FileAccess.READ)
			fp.seek(part[1])
			for channel in 3:
				data[channel].append_array(places.block(fp))
		var arr = places.surface(data[0], data[1], data[2], first)
		var mesh := ArrayMesh.new()
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr[0])
		pool = MeshInstance3D.new()
		pool.mesh = mesh
		pool.visible = false
		pool.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		pool.material_override = places.materials[first]
		places.add_child(pool)
		var layers = places.get_parent().get("mats")
		if layers:
			river = layers[1]
		# Allow one survey sample for the 6 m coarse interpolation apron.
		var box := mesh.get_aabb().grow(6.)
		var centre := box.get_center()
		basin = Vector4(centre.x, centre.z, box.size.x * .5, box.size.z * .5)
	cell.tree_entered.connect(_residency.bind(1))
	cell.tree_exiting.connect(_residency.bind(-1))

func _residency(delta: int):
	users += delta
	if not is_instance_valid(pool):
		return
	pool.visible = users > 0
	if river:
		river.set_shader_parameter("stepped_pool", basin if pool.visible else Vector4.ZERO)

const TREE_HOME_DELTA := Vector3(2.89,0.,-5.26)
const TREE_HOME_MESHES := [20684709,20691767,20715475,21893387]

# #740 records the facade origin. The actual aperture is offset on its
# curved wall, and must follow the same rigid move as the rooms and stairs.
static func house(offset:int, geometry:Array):
	if offset not in TREE_HOME_MESHES:return
	var xyz:PackedVector3Array=geometry[0].to_vector3_array()
	for i in xyz.size():xyz[i]+=TREE_HOME_DELTA
	geometry[0]=xyz.to_byte_array()

static func move_origin(row:Array):
	row[1]+=TREE_HOME_DELTA.x
	row[3]+=TREE_HOME_DELTA.z

static func room(plans:Array):
	for plan in plans:
		if plan[0]=="137":
			move_origin(plan)
			return
