extends Node3D
## Local traffic-free approach geometry. Collision uses these very same meshes.
const Cape = preload("res://terrain/cape/main.gd")
const BASE := "res://terrain/outland/"
var active := {}
var rows := {}
var lifts := {}
var todo := []
var mat := StandardMaterial3D.new()
var bank: FileAccess

func _ready():
	var data = JSON.parse_string(FileAccess.get_file_as_string(BASE+"ground.json"))
	rows = data.streams
	for entry in data.lifts:
		lifts[str(int(entry[0]))] = entry
	bank = FileAccess.open(BASE+"ground.bin",FileAccess.READ)
	mat.vertex_color_use_as_albedo = true
	mat.vertex_color_is_srgb = true
	mat.albedo_color = Color(.565,.565,.575)
	mat.roughness = .89
	mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	set_process(false)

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
	bank.seek(int(row[0]))
	var mesh := ArrayMesh.new()
	var finish: Material = mat
	if key=="13868":
		var stone := ShaderMaterial.new()
		stone.shader = preload("res://terrain/terraces/coursed.gdshader")
		stone.set_shader_parameter("origin", Vector3(row[2][0],row[2][1],row[2][2]))
		stone.set_shader_parameter("encoded", true)
		stone.set_shader_parameter("tint", mat.albedo_color)
		finish = stone
	for surface in Cape.read_mesh(bank,row[1]):
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,surface[1])
		mesh.surface_set_material(mesh.get_surface_count()-1,finish)
	var node := MeshInstance3D.new()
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
