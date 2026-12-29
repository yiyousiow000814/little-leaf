extends Node3D
## Cape buildings, positioned directly in the continuous terrain metre frame.
const PATH := "res://terrain/cape/"
var region := "cape"
var folder := PATH
const REACH := 475.
var anchors := {}
var streams := {}
var active := {}
var wanted := {}
var materials := []
var rooms
var plans := {}
var doors = preload("res://terrain/cape/doors.gd").new()
var pending := []
var tasks := {}

func _ready():
	var data = JSON.parse_string(FileAccess.get_file_as_string(folder+"index.json"))
	anchors = data.anchors
	streams = data.streams
	plans = data.doors
	add_child(doors)
	for kind in 4:
		var mat := StandardMaterial3D.new()
		mat.vertex_color_use_as_albedo = true
		mat.vertex_color_is_srgb = true
		mat.cull_mode = BaseMaterial3D.CULL_DISABLED
		mat.albedo_color = Color(.565, .565, .575)
		mat.roughness = .86
		if kind in [1,2]:
			mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
			mat.albedo_color = Color(.86, .96, 1., .32 if kind == 1 else .88)
			mat.roughness = .25
		if kind in [2,3]:
			mat.emission_enabled = true
			mat.emission = Color(.11,.15,.18) if kind == 2 else Color(1.,.69,.32)
			mat.emission_energy_multiplier = .12 if kind == 2 else .45
		materials.append(mat)
	if ResourceLoader.exists(PATH+"rooms.gd"):
		rooms = load(PATH+"rooms.gd").new()
		rooms.region = region
		add_child(rooms)
	set_process(false)

func focus(eye: Vector3):
	doors.focus(eye)
	wanted.clear()
	pending.clear()
	for key in streams:
		var b = streams[key][2]
		var d = eye.distance_to(eye.clamp(Vector3(b[0],b[1],b[2]),Vector3(b[3],b[4],b[5])))
		if d < REACH + (55. if active.has(key) else 0.):
			wanted[key] = d
			if not active.has(key) and not tasks.has(key):
				pending.append(key)
	if rooms:
		rooms.focus(eye)
	for key in active.keys():
		if not wanted.has(key):
			doors.detach(key)
			active[key].queue_free()
			active.erase(key)
	pending.sort_custom(func(a,b): return wanted[a] > wanted[b])
	set_process(not tasks.is_empty() or not pending.is_empty())

static func block(fp):
	var size = fp.get_32()
	var packed = fp.get_32()
	var raw = fp.get_buffer(packed).decompress(size, FileAccess.COMPRESSION_DEFLATE)
	assert(raw.size() == size)
	return raw

static func decode(row, entrances, result, directory=PATH):
	var fp := FileAccess.open(directory+"shells.bin",FileAccess.READ)
	fp.seek(int(row[0]))
	result.append(read_mesh(fp,row[1]))
	for entrance in entrances:
		var leaves = []
		for piece in entrance[7]:
			leaves.append(read_mesh(fp,piece[3]))
		result.append(leaves)

static func read_mesh(fp, groups):
	var result = []
	for group in groups:
		var data = []
		data.resize(Mesh.ARRAY_MAX)
		data[Mesh.ARRAY_VERTEX] = block(fp).to_vector3_array()
		data[Mesh.ARRAY_NORMAL] = block(fp).to_vector3_array()
		data[Mesh.ARRAY_COLOR] = block(fp).to_color_array()
		assert(data[Mesh.ARRAY_VERTEX].size() == 3 * int(group[1]))
		result.append([int(group[0]),data])

	return result

func make_mesh(surfaces):
	var node := MeshInstance3D.new()
	var mesh := ArrayMesh.new()
	for surface in surfaces:
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,surface[1])
		mesh.surface_set_material(mesh.get_surface_count()-1,materials[surface[0]])
	node.mesh = mesh
	return node

func install(key, models):
	var node = make_mesh(models[0])
	node.name = region.capitalize()+"_" + key
	var parts := []
	for i in range(1,models.size()):
		var leaves := []
		for surfaces in models[i]:
			leaves.append(make_mesh(surfaces))
		parts.append(leaves)
	doors.attach(key,node,plans[key],parts)
	active[key] = node
	add_child(node)

func _process(_delta):
	var start := Time.get_ticks_usec()
	for key in tasks.keys():
		var task = tasks[key]
		if WorkerThreadPool.is_task_completed(task[0]):
			WorkerThreadPool.wait_for_task_completion(task[0])
			tasks.erase(key)
			if wanted.has(key):
				install(key,task[1])
			if Time.get_ticks_usec()-start >= 1750:
				break
	while tasks.size() < 5 and not pending.is_empty():
		var key = pending.pop_back()
		var result = []
		var id = WorkerThreadPool.add_task(decode.bind(streams[key],plans[key],result,folder))
		tasks[key] = [id,result]
	if tasks.is_empty():
		set_process(false)

func _exit_tree():
	for task in tasks.values():
		WorkerThreadPool.wait_for_task_completion(task[0])
	tasks.clear()
