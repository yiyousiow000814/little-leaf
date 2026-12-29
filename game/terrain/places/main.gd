extends Node3D
## Static world exteriors. All coordinates are in the terrain's metre frame.
## Each stream belongs to its district. atlas.bin holds offsets and far LODs.
const ATLAS := "res://terrain/places/atlas.bin"
const REACH := [160., 425., 115., 365.]
const SKYLINE := 1700.
const GRACE := 45.
const TREES = preload("res://town/reg_grove.gd")
const CROPS = preload("res://wheat/crops.gd")
var entries = preload("res://terrain/places/entries.gd").new()
var cars_fix = preload("res://terrain/places/cars_fix.gd").new()
var street_fix = preload("res://terrain/places/street_fix.gd").new()
var pier = preload("res://terrain/places/pier.gd").new()
var stoops = preload("res://terrain/places/stoops.gd").new()
var tree_models = TREES.new()
var crops = CROPS.new()
var paths: Array
var districts := {}
var cells := []
var active := {}
var wanted := {}
var materials := []
var reader := Thread.new()
var lock := Mutex.new()
var wake := Semaphore.new()
var work := []
var results := []
var uploading := []
var busy := -2147483648
var finished := false

func _ready():
	entries.load_bank("res://terrain/places/yard_fix.bin")
	var fp = FileAccess.open("res://terrain/places/index.bin", FileAccess.READ)
	var index = JSON.parse_string(block(fp).get_string_from_utf8())
	paths = index[0]
	for name_key in index[1]:
		var district = index[1][name_key]
		var origin = district[0]
		var size = district[1]
		var region = Rect2(origin[0], origin[1], size[0], size[1])
		var start = cells.size()
		for row in district[4]:
			var box = AABB(Vector3(row[0], row[1], row[2]), Vector3(row[3], row[4], row[5]))
			cells.append([box, int(row[6]), int(row[7]), int(row[8]), int(row[9]), int(row[10])])
		districts[name_key] = [region.grow(SKYLINE + 180.), start, cells.size()]
	for glass in [false, true]:
		var mat = StandardMaterial3D.new()
		mat.vertex_color_use_as_albedo = true
		mat.vertex_color_is_srgb = true
		mat.cull_mode = BaseMaterial3D.CULL_DISABLED
		# The world sun is brighter than the local district environments.
		mat.albedo_color = Color(.565, .565, .575)
		mat.roughness = .24 if glass else .87
		if glass:
			mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
			mat.albedo_color = Color(.86, .96, 1., .39)
		materials.append(mat)
	var skyline = ShaderMaterial.new()
	skyline.shader = preload("res://terrain/places/distant.gdshader")
	materials.append(skyline)
	add_child(crops)
	reader.start(_worker)

func _exit_tree():
	if reader.is_started():
		lock.lock()
		finished = true
		lock.unlock()
		wake.post()
		reader.wait_to_finish()
	if not uploading.is_empty():
		uploading[2].free()

static func block(fp):
	var size = fp.get_32()
	var packed = fp.get_32()
	var raw = fp.get_buffer(packed).decompress(size, FileAccess.COMPRESSION_DEFLATE)
	assert(raw.size() == size)
	return raw

# A far building cell is keyed by the negative complement of its near cell.
# Keep the previous representation until its replacement is ready.
func focus(eye: Vector3):
	pier.focus(self,eye)
	stoops.focus(self,districts,eye)
	var targets := {}
	var point = Vector2(eye.x, eye.z)
	for region in districts.values():
		if not region[0].has_point(point):
			continue
		for i in range(region[1], region[2]):
			var cell = cells[i]
			var box: AABB = cell[0]
			var kind = cell[1]
			var distance = eye.distance_to(eye.clamp(box.position, box.end))
			var key = i
			var score = distance - 68. if kind == 1 and distance < 68. else distance
			if distance > REACH[kind] + (GRACE if active.has(i) else 0.):
				if not cell[3] or distance > SKYLINE or kind != 0:
					continue
				key = ~i
				score = 18. + distance * .024
			elif kind == 0 and cell[3] and not active.has(i) and not active.has(~i):
				# Put the silhouette on screen while the full geometry streams in.
				targets[~i] = -1. + distance * .005
			targets[key] = score
	wanted = targets
	for key in active.keys():
		if not targets.has(key) and not targets.has(~key):
			active[key].queue_free()
			active.erase(key)
	var todo := []
	for key in targets:
		if not active.has(key):
			todo.append(key)
	todo.sort_custom(func(a,b): return targets[a] > targets[b])
	lock.lock()
	work.clear()
	var existing = {busy: true}
	if not uploading.is_empty():
		existing[uploading[0]] = true
	for output in results:
		existing[output[0]] = true
	for key in todo:
		if not existing.has(key):
			work.append(key)
	lock.unlock()
	wake.post()

# This worker owns the file handles and decodes into packed arrays.
# It never changes the running scene, camera, environment or lighting.
func _worker():
	var atlas = FileAccess.open(ATLAS, FileAccess.READ)
	var files = {}
	while true:
		lock.lock()
		if finished:
			lock.unlock()
			break
		if work.is_empty() or results.size() >= 10:
			lock.unlock()
			wake.wait()
			continue
		var key = work.pop_back()
		busy = key
		lock.unlock()
		var cell = cells[key if key >= 0 else ~key]
		atlas.seek(cell[2])
		var batch
		if cell[1] == 3:
			batch = JSON.parse_string(block(atlas).get_string_from_utf8())
		elif key < 0:
			batch = [surface(block(atlas), block(atlas), block(atlas), 2)]
		else:
			atlas.seek(cell[2] + cell[3])
			var records = atlas.get_buffer(16 * cell[4]).to_int32_array()
			batch = detailed(records, files)
		lock.lock()
		results.append([key, batch])
		busy = -2147483648
		lock.unlock()

func surface(v, n, c, mat):
	var data = []
	data.resize(Mesh.ARRAY_MAX)
	data[Mesh.ARRAY_VERTEX] = v.to_vector3_array()
	data[Mesh.ARRAY_NORMAL] = n.to_vector3_array()
	data[Mesh.ARRAY_COLOR] = c.to_color_array()
	return [data, mat]

func can_pass(world_foot: Vector3) -> bool:
	return entries.can_pass(world_foot)

func detailed(rows, files):
	var moving := {}
	var meshes := []
	for mat in 2:
		var v = PackedByteArray()
		var n = PackedByteArray()
		var c = PackedByteArray()
		for i in range(0, rows.size(), 4):
			if rows[i+2] != mat:
				continue
			var file_id = rows[i]
			if not files.has(file_id):
				if files.size() >= 32:
					files.clear()
				var path = paths[file_id]
				var stream = FileAccess.open("res://" + path[0], FileAccess.READ)
				if not stream or stream.get_length() != int(path[1]):
					push_error("Rebuild tools/country/places.py after changing " + path[0])
					return []
				files[file_id] = stream
			var fp = files[file_id]
			fp.seek(rows[i+1])
			var geometry = entries.patch(paths[file_id][0],rows[i+1],[block(fp),block(fp),block(fp)],moving,mat)
			geometry = street_fix.patch(paths[file_id][0],rows[i+1],geometry)
			geometry = cars_fix.patch(paths[file_id][0],rows[i+1],geometry)
			v.append_array(geometry[0])
			n.append_array(geometry[1])
			c.append_array(geometry[2])
			if v.size() >= 36 * 52000:
				for start in range(0, v.size(), 36 * 52000):
					var end = mini(v.size(), start + 36 * 52000)
					meshes.append(surface(v.slice(start, end), n.slice(start, end),
						c.slice(start / 3 * 4, end / 3 * 4), mat))
				v.clear()
				n.clear()
				c.clear()
		if not v.is_empty():
			meshes.append(surface(v, n, c, mat))
	for active_entry in moving.values():
		var mesh = ArrayMesh.new()
		for material_index in active_entry[1]:
			var chunks = active_entry[1][material_index]
			var arr = surface(chunks[0],chunks[1],chunks[2],material_index)
			mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arr[0])
			mesh.surface_set_material(mesh.get_surface_count()-1,materials[material_index])
		meshes.append([active_entry[0],mesh,-1])
	return meshes

func grove(parent, groups):
	for species in groups:
		var data = groups[species]
		var forest = MultiMesh.new()
		forest.transform_format = MultiMesh.TRANSFORM_3D
		var kind = {"白桦":"birch", "橙黄秋叶树":"orange_t", "针叶树":"pine", "阔叶树":"round"}.get(species, species)
		var model = tree_models.model(crops, kind, 0, true)
		forest.mesh = model
		forest.instance_count = data.size()
		var height = maxf(.1, model.get_aabb().end.y)
		for j in data.size():
			var row = data[j]
			var basis = Basis(Vector3.UP, row[5]).scaled(Vector3(row[3], row[4]/height, row[3]))
			forest.set_instance_transform(j, Transform3D(basis, Vector3(row[0], row[1], row[2])))
		var node = MultiMeshInstance3D.new()
		node.multimesh = forest
		node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		parent.add_child(node)

func _process(_dt):
	var camera = get_viewport().get_camera_3d()
	if camera:entries.tick(camera.global_position,_dt)
	var start = Time.get_ticks_usec()
	while Time.get_ticks_usec() - start < 1750:
		if uploading.is_empty():
			lock.lock()
			if results.is_empty():
				lock.unlock()
				return
			var output = results.pop_front()
			var resume = results.size() == 9
			lock.unlock()
			if resume:
				wake.post()
			uploading = [output[0], output[1], Node3D.new()]
		var key = uploading[0]
		var parent = uploading[2]
		if not wanted.has(key) or (key < 0 and active.has(~key) and wanted.has(~key)):
			parent.free()
			uploading.clear()
			continue
		if key >= 0 and cells[key][1] == 3:
			grove(parent, uploading[1])
		elif not uploading[1].is_empty():
			var item = uploading[1].pop_back()
			if item.size()==3:
				entries.mount(parent,item)
				continue
			var node = MeshInstance3D.new()
			var mesh = ArrayMesh.new()
			mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, item[0])
			node.mesh = mesh
			node.material_override = materials[item[1]]
			if key < 0 or cells[key][1] == 1:
				node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			parent.add_child(node)
			if not uploading[1].is_empty():
				continue
		if active.has(~key):
			active[~key].queue_free()
			active.erase(~key)
		active[key] = parent
		add_child(parent)
		uploading.clear()
