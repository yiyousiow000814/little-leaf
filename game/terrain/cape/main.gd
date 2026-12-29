extends Node3D
## Cape buildings, positioned directly in the continuous terrain metre frame.
const PATH := "res://terrain/cape/"
const REACH := 475.
var anchors := {}
var streams := {}
var active := {}
var wanted := {}
var materials := []
var rooms
var pending := []
var tasks := {}

func _ready():
	var data = JSON.parse_string(FileAccess.get_file_as_string(PATH+"index.json"))
	anchors = data.anchors
	streams = data.streams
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
		add_child(rooms)
	set_process(false)

func focus(eye: Vector3):
	if rooms:
		rooms.focus(eye)
	wanted.clear()
	pending.clear()
	for key in streams:
		var b = streams[key][2]
		var d = eye.distance_to(eye.clamp(Vector3(b[0],b[1],b[2]),Vector3(b[3],b[4],b[5])))
		if d < REACH + (55. if active.has(key) else 0.):
			wanted[key] = d
			if not active.has(key) and not tasks.has(key):
				pending.append(key)
	for key in active.keys():
		if not wanted.has(key):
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

static func decode(row, result):
	var fp := FileAccess.open(PATH+"shells.bin",FileAccess.READ)
	fp.seek(int(row[0]))
	for group in row[1]:
		var data = []
		data.resize(Mesh.ARRAY_MAX)
		data[Mesh.ARRAY_VERTEX] = block(fp).to_vector3_array()
		data[Mesh.ARRAY_NORMAL] = block(fp).to_vector3_array()
		data[Mesh.ARRAY_COLOR] = block(fp).to_color_array()
		assert(data[Mesh.ARRAY_VERTEX].size() == 3 * int(group[1]))
		result.append([int(group[0]),data])

func install(key, surfaces):
	var node := MeshInstance3D.new()
	node.name = "Cape_" + key
	var mesh := ArrayMesh.new()
	for surface in surfaces:
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,surface[1])
		mesh.surface_set_material(mesh.get_surface_count()-1,materials[surface[0]])
	node.mesh = mesh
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
		var id = WorkerThreadPool.add_task(decode.bind(streams[key],result))
		tasks[key] = [id,result]
	if tasks.is_empty():
		set_process(false)

func _exit_tree():
	for task in tasks.values():
		WorkerThreadPool.wait_for_task_completion(task[0])
	tasks.clear()
