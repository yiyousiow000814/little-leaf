extends "res://terrain/stream_quality.gd"
## Cape buildings, positioned directly in the continuous terrain metre frame.
const PATH := "res://terrain/cape/"
var region := "cape"
var folder := PATH
var anchors := {}
var streams := {}
var active := {}
var wanted := {}
var materials := []
var rooms
var plans := {}
var rebates := {}
var doors = preload("res://terrain/cape/doors.gd").new()
var pending := []
var tasks := {}

func _ready():
	var data = JSON.parse_string(FileAccess.get_file_as_string(folder+"index.json"))
	anchors = data.anchors
	streams = data.streams
	plans = data.doors
	rebates = JSON.parse_string(FileAccess.get_file_as_string(folder+"rebates.json"))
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

func _stream(eye: Vector3):
	doors.focus(eye)
	wanted.clear()
	pending.clear()
	for key in streams:
		var b = streams[key][2]
		var d = eye.distance_to(eye.clamp(Vector3(b[0],b[1],b[2]),Vector3(b[3],b[4],b[5])))
		if d < scenery_scale * (475. + (55. if active.has(key) else 0.)):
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

# Keep the timber slightly proud of the stone return. The blade already
# clears the original opening by 12 mm per side and 21 mm at the head.
static func rebate(vertices: PackedVector3Array, record: Array):
	if record.is_empty():return
	if vertices.size()!=int(record[0]):
		push_error("Rebuild the entrance index with tools/country/shell_rebates.py")
		return
	for i in range(1,record.size()):
		if record[i] is Array:
			# Fit the threshold half way between the plinth and 4 mm floor.
			# Its apron used to fight the plinth across the entire bay.
			for start in record[i]:
				for j in range(int(start),int(start)+36):
					vertices[j].y+=.002
			continue
		var k=int(record[i])
		var axis=(vertices[k+36]-vertices[k]).normalized()
		var top=vertices[k+6].y
		for j in 108:
			var p=vertices[k+j]
			if j<72:p+=axis*(.005 if j<36 else -.005)
			if absf(p.y-top)<.001:p.y-=.007
			vertices[k+j]=p

static func decode(row, entrances, result, directory=PATH, record=null):
	var fp := FileAccess.open(directory+"shells.bin",FileAccess.READ)
	fp.seek(int(row[0]))
	var shell = read_mesh(fp,row[1])
	if record==null:
		var index=JSON.parse_string(FileAccess.get_file_as_string(directory+"rebates.json"))
		record=index.get(str(int(row[0])),[])
	if not record.is_empty():rebate(shell[0][1][Mesh.ARRAY_VERTEX],record)
	result.append(shell)
	for entrance in entrances:
		var leaves = []
		for piece in entrance[7]:
			var part=read_mesh(fp,piece[3])
			# Seat both cut edges inside the wooden rails. Glass ending
			# exactly on a lit shelf can expose its bright end face.
			if entrance[6]=="glass" and part.size()==2 and part[1][0]==1 and part[1][1][Mesh.ARRAY_VERTEX].size()==36:
				# Raise the lock stile clear of the inset rails. Keep the
				# handle spindle through the lock stile, clear of the glazing.
				var frame:PackedVector3Array=part[0][1][Mesh.ARRAY_VERTEX]
				if frame.size()==423 and is_equal_approx(absf(frame[36].z),.0375) and is_equal_approx(absf(frame[0].x),.1095):
					for i in range(36,72):frame[i].z*=.085/.075
					for i in range(270,351):frame[i].x-=.069*piece[2]
					part[0][1][Mesh.ARRAY_VERTEX]=frame
				var pane:PackedVector3Array=part[1][1][Mesh.ARRAY_VERTEX]
				for i in pane.size():
					pane[i].y+=-.008 if pane[i].y<entrance[5]*.5 else .012
				part[1][1][Mesh.ARRAY_VERTEX]=pane
			leaves.append(part)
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
		var id = WorkerThreadPool.add_task(decode.bind(streams[key],plans[key],result,folder,rebates.get(str(int(streams[key][0])),[])))
		tasks[key] = [id,result]
	if tasks.is_empty():
		set_process(false)

func _exit_tree():
	for task in tasks.values():
		WorkerThreadPool.wait_for_task_completion(task[0])
	tasks.clear()
