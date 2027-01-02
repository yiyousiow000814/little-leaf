extends "res://terrain/cape/main.gd"
## Same moving-door and room stream, separate surveyed locations and models.
# These IDs already have an exterior, furniture and a live doorway in
# the regional stream. Preserve the district version in the connected world.
const REGIONAL := ["13566","13567","13612","13617","9865","5813"]

func use_regional_homes():
	var replaced := REGIONAL + ["1966", "1972", "1975"]
	for key in replaced:
		streams.erase(key)
		rooms.yards.erase(key+"_yard")
	rooms.rooms.index = rooms.rooms.index.filter(func(row):return not row[0] in replaced)

var stores: Dictionary = {}

const Cut = preload("res://terrain/outland/southcut.gd")
var road_cut: Cut

func _stream(eye: Vector3):
	super(eye)
	var distance:=eye.distance_to(Cut.SITE)
	if not road_cut and distance<680.*horizon_scale:
		road_cut=Cut.new()
		add_child(road_cut)
	if road_cut:
		if distance>820.*horizon_scale:
			road_cut.queue_free()
			road_cut=null
		else:
			road_cut.focus(distance)


func _ready():
	super()
	preload("res://terrain/outland/station_jamb.gd").pivots(plans)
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

const Beacon = preload("res://terrain/outland/beacon.gd")

# The original workshop baked the post into the opaque surface and gave
# its globe a separate emissive surface. Remove both before collision is built.
static func remove_workshop_lamp(shell: Array):
	if shell.size()!=3 or shell[0][0]!=0 or shell[2][0]!=3:
		push_error("B19: recheck workshop 20058 surfaces")
		return
	var arrays: Array=shell[0][1]
	var pole: PackedVector3Array=arrays[Mesh.ARRAY_VERTEX]
	var bulb: PackedVector3Array=shell[2][1][Mesh.ARRAY_VERTEX]
	const FIRST=2156*3
	const END=FIRST+21*3
	if pole.size()!=4477*3 or bulb.size()!=96*3:
		push_error("B19: recheck workshop 20058 triangle offsets")
		return
	for vertex in pole.slice(FIRST,END)+bulb:
		if Vector2(vertex.x-6973.63,vertex.z-1248.43).length()>.30 or vertex.y<30.29 or vertex.y>33.55:
			push_error("B19: workshop 20058 lamp has moved")
			return
	for field in [Mesh.ARRAY_VERTEX, Mesh.ARRAY_NORMAL, Mesh.ARRAY_COLOR]:
		arrays[field]=arrays[field].slice(0,FIRST)+arrays[field].slice(END)
	shell.remove_at(2)

func install(key, models):
	if key=="20058":remove_workshop_lamp(models[0])
	preload("res://terrain/trainbridges/rescue.gd").canopy(key,models)
	preload("res://terrain/outland/tower_stairs.gd").fit(key,models,anchors)
	var globe:=Beacon.extract(key,models[0],anchors[key])
	if key in ["1933","1943","1951"]:preload("res://terrain/outland/platform_well.gd").shell(key,models,anchors)
	preload("res://terrain/outland/station_jamb.gd").shell(key,models,anchors)
	if key=="13677":close_canopy(models)
	if key=="20057":seat_tracks(models,anchors[key][5])
	super(key,models)
	if not globe.is_empty():
		var lamp:=Beacon.new()
		lamp.setup(key,globe,materials[3],rooms)
		active[key].add_child(lamp)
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

# 13677. The porch canopy was two separate quadrilaterals. In a low
# view the 50 mm space between them shows the support ends and sky.
static func close_canopy(models: Array):
	var data: Array = models[0][0][1]
	var v: PackedVector3Array = data[Mesh.ARRAY_VERTEX]
	if v.size()!=15282:return
	var n: PackedVector3Array = data[Mesh.ARRAY_NORMAL]
	var c: PackedColorArray = data[Mesh.ARRAY_COLOR]
	var upper := [1248,1250,1249,1252]
	var lower := [1256,1254,1258,1255]
	if absf(v[1248].distance_to(v[1250])-1.90)>.003:return
	for i in 4:
		if (v[upper[i]]-v[lower[i]]-Vector3.UP*.05).length()>.001:return
	# Follow the pitch of the canopy, closing the three exposed edges
	# in the same timber as the soffit. The rear is inside the wall.
	for i in [0,1,3]:
		var j: int = (i+1)%4
		var normal := (v[upper[j]]-v[upper[i]]).cross(Vector3.UP).normalized()
		for k in [lower[i],upper[i],upper[j],lower[i],upper[j],lower[j]]:
			v.append(v[k])
			n.append(normal)
			c.append(c[1254])
	data[Mesh.ARRAY_VERTEX]=v
	data[Mesh.ARRAY_NORMAL]=n
	data[Mesh.ARRAY_COLOR]=c
