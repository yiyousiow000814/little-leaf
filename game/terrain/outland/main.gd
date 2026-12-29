extends "res://terrain/cape/main.gd"
## Same moving-door and room stream, separate surveyed locations and models.
# These IDs already have an exterior, furniture and a live doorway in
# the regional stream. Preserve the district version in the connected world.
const REGIONAL := ["13612","13617","9865","5813"]

func use_regional_homes():
	for key in REGIONAL:
		streams.erase(key)
		rooms.yards.erase(key+"_yard")
	rooms.rooms.index = rooms.rooms.index.filter(func(row):return not row[0] in REGIONAL)

var stores: Dictionary = {}

func _ready():
	super()
	var store := ShaderMaterial.new()
	store.shader = preload("res://terrain/outland/store.gdshader")
	materials.append(store)
	var meadow=get_node_or_null("../meadows")
	for key in streams:
		if int(streams[key][1][-1][0])!=4:continue
		var row = anchors[key]
		var bounds = streams[key][2]
		var radius:float = snappedf((bounds[3]-bounds[0])*.5-.35,.05)
		var center := Vector3(row[0]+sin(row[5])*radius,row[1],row[2]-cos(row[5])*radius)
		stores[key]=[center,radius]
		var roads=get_node_or_null("../crossings")
		if roads:roads.reserve_store(Vector2(row[0],row[2]),Vector2(center.x,center.z))
		if meadow:meadow.reserve_store(Vector2(center.x,center.z),radius)

func install(key, models):
	if key in ["1933","1951"]:preload("res://terrain/outland/platform_well.gd").shell(key,models,anchors)
	if key=="16633":preload("res://terrain/outland/station_jamb.gd").shell(models)
	if key=="20057":seat_tracks(models,anchors[key][5])
	super(key,models)
	if not stores.has(key):return
	for i in models[0].size():
		if models[0][i][0] != 4:continue
		var center:Vector3=stores[key][0]
		var radius:float=stores[key][1]
		var mat:ShaderMaterial = materials[4].duplicate()
		mat.set_shader_parameter("anchor",center)
		mat.set_shader_parameter("radius",radius)
		active[key].mesh.surface_set_material(i,mat)

func _init():
	region = "outland"
	folder = "res://terrain/outland/"


# Twin lift doors. The guide tube axes sit exactly on the jamb plane,
# leaving half of each dark cylinder through the sunlit return. Let them
# into the jamb, preserving the overlap with the moving door panels.
static func seat_tracks(models: Array, yaw: float):
	var arrays: Array = models[0][0][1]
	var vertices: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	if vertices.size()!=8439:return
	var right:=Vector3(cos(yaw),0,sin(yaw))
	# Four 10-section guides with seven-sided tubes, 3 m apart and
	# a 4.3 m door pitch. Skip if a later bake changes that layout.
	for i in [1,2,3]:
		var delta:=vertices[5919+630*i]-vertices[5919]
		if (delta-right*[0.,3.,4.3,7.3][i]).length()>.003:return
	for rail in 4:
		var shift:=right*(.012 if rail%2 else -.012)
		var start:=vertices.size()-2520+rail*630
		for j in range(start,start+630):vertices[j]+=shift
	arrays[Mesh.ARRAY_VERTEX]=vertices
