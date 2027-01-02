extends RefCounted
## The surveyed side spurs already meet the original perimeter decks.
## At these huts only 0.8 m of deck remains in front of the entrance.
## Widen it with a 1.60 m timber return, measured from the existing door.
## [signed return inset at the deck edge or beyond the annex,
##  depth to the existing pier axis, optional inner deck edge].
const RETURNS = {
	2051: [4.478, 3.287],
	2053: [6.885, 8.208, 4.909],
	2054: [3.865, 2.268],
	2056: [4.680, 4.697],
	2057: [6.905, 5.446, 4.921],
	2058: [3.948, 3.382],
	2059: [4.436, 2.595, 3.948],
	2060: [6.895, 6.086, 4.918],
	2061: [4.680, 5.541],
	2062: [6.279, 5.505],
	2064: [6.855, 6.502, 4.897],
	2066: [-3.696, 3.532],
	2068: [6.945, 5.802, 4.95],
	2070: [4.676, 3.089],
	2071: [3.250, 4.171],
	2073: [4.697, 5.561],
}
const WIDTH := 1.60
const LANDING := .61
const TIMBER = [Color("99816b"),Color("9c8874"),Color("95816d"),Color("a28c73")]
const BEAM = Color("856846")
const TIE = Color("655244")
var active: Node3D
var cube: Array
var tool: SurfaceTool

func focus(parent: Node3D, eye: Vector3):
	var inside := Rect2(6910,15220,310,180).grow(parent.scenery_scale * (420. if not active else 465.)).has_point(Vector2(eye.x,eye.z))
	if inside and not active:
		active = mount(parent,"breeze")
	elif not inside and active:
		active.queue_free()
		active = null

func mount(parent: Node3D, slug: String):
	assert(slug=="breeze")
	var root := Node3D.new()
	root.name = "TidalGangways"
	parent.add_child(root)
	var fp = FileAccess.open("res://terrain/places/entries/breeze.bin",FileAccess.READ)
	var gates = JSON.parse_string(fp.get_buffer(fp.get_32()).get_string_from_utf8())[0]
	var wood := StandardMaterial3D.new()
	wood.vertex_color_use_as_albedo = true
	wood.vertex_color_is_srgb = true
	wood.albedo_color = Color(.565,.565,.575)
	wood.roughness = .82
	var unit := BoxMesh.new()
	unit.size = Vector3.ONE
	cube = unit.get_mesh_arrays()
	for row in gates:
		var id = int(row[0])
		if not RETURNS.has(id):
			continue
		var d = RETURNS[id]
		var node := MeshInstance3D.new()
		node.name = "Pier_"+str(id)
		node.transform = Transform3D(Basis(Vector3.UP,-atan2(row[5],row[4])),Vector3(row[1],row[2],row[3]))
		var body := StaticBody3D.new()
		body.collision_layer = 8
		body.collision_mask = 0
		body.set_meta("source","pier")
		node.add_child(body)
		tool = SurfaceTool.new()
		tool.begin(Mesh.PRIMITIVE_TRIANGLES)
		var side := signf(d[0])
		# Front boards run to the outer corner. Side boards meet the
		# surveyed cross pier directly, leaving its original walking lane.
		run(body,Vector3(-.8*side,0,LANDING+WIDTH*.5),Vector3.RIGHT*side,absf(d[0])+WIDTH+.8,id)
		run(body,Vector3(d[0]+side*.8,0,LANDING),Vector3.FORWARD,LANDING+d[1],id+6)
		if d.size()==3:
			# Fill the elbow beside the side wing, preserving the water jar.
			run(body,Vector3((d[0]+d[2])*.5,0,LANDING),Vector3.FORWARD,LANDING+minf(6.35,d[1]),id+7,d[0]-d[2])
		node.mesh = tool.commit()
		node.material_override = wood
		root.add_child(node)
	assert(root.get_child_count()==RETURNS.size())
	cube.clear()
	tool = null
	return root

func run(body: StaticBody3D, start: Vector3, along: Vector3, span: float, seed: int, width: float = WIDTH):
	var center := start+along*span*.5
	var across := along.cross(Vector3.UP)
	var long := along.abs()
	var wide := across.abs()
	# One continuous collision surface per run. Plank joints must not
	# catch the foot ray even when it falls exactly between two boards.
	var collision := CollisionShape3D.new()
	var slab := BoxShape3D.new()
	slab.size = long*span + wide*width + Vector3.UP*.084
	collision.shape = slab
	collision.position = center-Vector3.UP*.042
	body.add_child(collision)
	var n := ceili(span/.243)
	var pitch := span/n
	for i in n:
		var p := start+along*pitch*(i+.5)
		box(p-Vector3.UP*.042,long*(pitch-.003)+wide*width+Vector3.UP*.084,TIMBER[(seed+i*17+i/3)%4])
	var bays := ceili(span/2.45)
	for side in [-1.,1.]:
		var offset := across*minf(.657,width*.37)*float(side)
		box(center+offset-Vector3.UP*.167,long*span+wide*.118+Vector3.UP*.175,BEAM)
		for j in bays+1:
			var foot := start+offset+along*lerpf(.15,span-.15,float(j)/bays)
			box(foot-Vector3.UP*6.11,Vector3(.155,11.8,.155),BEAM)
			box(foot-Vector3.UP*.328,Vector3(.179,.08,.179),TIE)

func box(at: Vector3, size: Vector3, color: Color):
	tool.set_color(color)
	for i in cube[Mesh.ARRAY_INDEX]:
		tool.set_normal(cube[Mesh.ARRAY_NORMAL][i])
		tool.add_vertex(at+cube[Mesh.ARRAY_VERTEX][i]*size)
