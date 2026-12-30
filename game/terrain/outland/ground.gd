extends Node3D
## Local traffic-free approach geometry. Collision uses these very same meshes.
const Cape = preload("res://terrain/cape/main.gd")
const Harbour = preload("res://terrain/outland/harbour.gd")
const BASE := "res://terrain/outland/"
var active := {}
var rows := {}
var lifts := {}
var flights := {}
var todo := []
var mat := StandardMaterial3D.new()
var bank: FileAccess
var platforms: FileAccess
var platform_rows: Dictionary
var platform_origin: int

func _ready():
	var data = JSON.parse_string(FileAccess.get_file_as_string(BASE+"ground.json"))
	rows = data.streams
	flights = data.get("stone_flights", {})
	for entry in data.lifts:
		lifts[str(int(entry[0]))] = entry
	bank = FileAccess.open(BASE+"ground.bin",FileAccess.READ)
	platforms = FileAccess.open(BASE+"platforms.bin",FileAccess.READ)
	platform_rows = JSON.parse_string(platforms.get_buffer(platforms.get_32()).get_string_from_utf8())
	platform_origin = platforms.get_position()
	rows.merge(platform_rows,true)
	mat.vertex_color_use_as_albedo = true
	mat.vertex_color_is_srgb = true
	mat.albedo_color = Color(.565,.565,.575)
	mat.roughness = .89
	mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	set_process(false)

func stride_height(foot: Vector3) -> float:
	# The collision probe still lands on each stone. The eye follows a
	# continuous grade through the tread centres, level on each landing.
	for key in flights:
		if not active.has(key):
			continue
		for row in flights[key]:
			var d := Vector2(foot.x-row[0], foot.z-row[2])
			var axis := Vector2(row[3], row[4])
			if absf(d.cross(axis)) > row[8]*.5:
				continue
			var steps: float = row[5]
			var run: float = row[6]
			var rise: float = row[7]
			var along := d.dot(axis) + run*.5
			if along < 0. or along > 2.*steps*run + row[9]:
				continue
			var count := minf(steps, along/run) + maxf(0., (along-row[9])/run-steps)
			var grade: float = row[1] - count*rise
			# Do not track a flight overhead, underneath or beyond its edge.
			if absf(foot.y-grade) <= rise*.5+.021:
				return grade
	return foot.y

func focus(eye: Vector3):
	todo.clear()
	for key in rows:
		var b = rows[key][2]
		var d = eye.distance_to(eye.clamp(Vector3(b[0],b[1],b[2]),Vector3(b[3],b[4],b[5])))
		if d < 475. and not active.has(key):
			todo.append([d,key])
		elif d > 530. and active.has(key):
			active[key].queue_free()
			active.erase(key)
	todo.sort_custom(func(a,b):return a[0]>b[0])
	set_process(not todo.is_empty())

func _process(_delta):
	var start := Time.get_ticks_usec()
	while not todo.is_empty():
		load_site(todo.pop_back()[1])
		if Time.get_ticks_usec()-start>1450:
			return
	set_process(false)

func load_site(key):
	var row = rows[key]
	var station := platform_rows.has(key)
	var stream := platforms if station else bank
	stream.seek(int(row[0]) + (platform_origin if station else 0))
	var mesh := ArrayMesh.new()
	var finish: Material = mat
	var anchor := Vector3.ZERO
	if key=="13868":
		anchor = Vector3(row[2][0],row[2][1],row[2][2])
		var stone := ShaderMaterial.new()
		stone.shader = preload("res://terrain/terraces/coursed.gdshader")
		stone.set_shader_parameter("origin", anchor)
		stone.set_shader_parameter("encoded", true)
		stone.set_shader_parameter("tint", mat.albedo_color)
		finish = stone
	for surface in Cape.read_mesh(stream,row[1]):
		if key=="13445" or Harbour.DECKS.has(key):Harbour.new().finish(key,surface[1])
		if key=="13298":preload("res://terrain/outland/tower_stairs.gd").join_apron(surface[1])
		if key in ["1966","1972"]:
			preload("res://terrain/depots/apron.gd").fit(key,surface[1])
		if key=="13591":preload("res://terrain/outland/landing_rail.gd").finish(surface[1])
		# Keep neighbouring, nearly edge-on tread vertices in the same
		# metre frame as the camera before multiplying by the view basis.
		if anchor != Vector3.ZERO:
			var vertices: PackedVector3Array = surface[1][Mesh.ARRAY_VERTEX]
			for i in vertices.size():
				vertices[i] -= anchor
			surface[1][Mesh.ARRAY_VERTEX] = vertices
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,surface[1])
		mesh.surface_set_material(mesh.get_surface_count()-1,finish)
	var node := MeshInstance3D.new()
	node.position = anchor + preload("res://terrain/depots/main.gd").APRONS.get(key,Vector3.ZERO)
	node.mesh = mesh
	node.name = "Apron_"+key
	add_child(node)
	active[key] = node
	if lifts.has(key):
		var l = lifts[key]
		var platform := Platform.new()
		platform.position = Vector3(l[1],l[3],l[2])
		platform.rotation.y = -l[4]
		platform.travel = l[5]
		node.add_child(platform)

class Platform extends Node3D:
	var travel: float
	var rest: float
	var t := 0.
	var target := 0.
	var pause := 0.
	var riding := false

	func _ready():
		rest = position.y
		var floor_mesh := BoxMesh.new()
		floor_mesh.size = Vector3(1.2,.092,1.5)
		var steel := StandardMaterial3D.new()
		steel.albedo_color = Color("897c63")
		floor_mesh.material = steel
		var face := MeshInstance3D.new()
		face.mesh = floor_mesh
		face.position.y = -.046
		add_child(face)
		var body := AnimatableBody3D.new()
		body.collision_layer = 8
		body.collision_mask = 0
		body.sync_to_physics = false
		var col := CollisionShape3D.new()
		var box := BoxShape3D.new()
		box.size = floor_mesh.size
		col.shape = box
		col.position.y = -.046
		body.add_child(col)
		add_child(body)

	func _physics_process(delta):
		var world = get_parent().get_parent().get_parent()
		if not world.get("walk") or not world.walk.enabled:
			return
		var w = world.walk
		var foot: Vector3 = to_local(w.foot)
		var over := absf(foot.x)<.6 and absf(foot.z)<.75 and absf(foot.y)<.27
		if t==target:
			if not over:
				riding = false
				pause = 0.
				if absf(foot.x)<.72 and absf(foot.z)<1.6 and absf(foot.y-(1.-2.*t)*travel)<.25:
					target = 1.-t
			elif not riding:
				pause += delta
				if pause>.6:
					target = 1.-t
					riding = true
		var last := position.y
		t = move_toward(t,target,delta*.75/absf(travel))
		position.y = rest + t*travel
		if riding and over:
			w.foot.y += position.y-last
