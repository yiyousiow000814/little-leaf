extends Node3D
## Each storey shares the surveyed front-door frame. Stream only near the
## actual indoor volume, including elevation (different branches overlap).
const Library = preload("res://terrain/elder/furnish_library.gd")
var layout: Dictionary
var library: Library
var marks := preload("res://terrain/elder/furnish_marks.gd").new()
var live := {}
var shapes := {}
var zones := {}
var last := Vector3.INF

func _ready():
	layout = JSON.parse_string(FileAccess.get_file_as_string("res://terrain/elder/furnish.json"))
	for id in layout.homes:
		var info: Dictionary = layout.homes[id]
		var o: Array = info.origin
		var b: Array = info.box
		var frame := Transform3D(Basis(Vector3.UP,info.yaw),Vector3(o[0],o[1],o[2]))
		var bounds := AABB(Vector3(b[0],0,b[1]),Vector3(b[2],b[4],b[3]))
		zones[id] = [frame,bounds]

func focus(eye: Vector3):
	if last.distance_squared_to(eye)<.25:
		return
	last = eye
	for id in zones:
		var frame: Transform3D = zones[id][0]
		var bounds: AABB = zones[id][1]
		var nearby := bounds.grow(16. if live.has(id) else 12.).has_point(eye*frame)
		if nearby and not live.has(id):
			if not library:
				library = Library.new(layout.models)
			place(id,frame)
		elif not nearby and live.has(id):
			live[id].queue_free()
			live.erase(id)
	if live.is_empty():
		shapes.clear()
		library = null

func place(id: String, frame: Transform3D):
	var info: Dictionary = layout.homes[id]
	var house := StaticBody3D.new()
	house.name = "Furnish"+id
	house.collision_layer = 8
	house.collision_mask = 0
	house.transform = frame
	for row in info.items:
		var node := MeshInstance3D.new()
		node.mesh = library.model(row[0])
		node.position = Vector3(row[1],row[2],row[3])
		node.rotation.y = deg_to_rad(row[4])
		var dimensions := Vector3(row[5],1.,row[6])
		house.add_child(node)
		# Bake the two-axis scale into the triangle collider. A scaled
		# physics transform could silently apply a different footprint.
		var key := "%s/%s/%s"%[row[0],row[5],row[6]]
		if not shapes.has(key):
			var collider := ConcavePolygonShape3D.new()
			var faces := node.mesh.get_faces()
			if dimensions!=Vector3.ONE:
				faces = Transform3D(Basis.from_scale(dimensions),Vector3.ZERO)*faces
			collider.set_faces(faces)
			shapes[key] = collider
		var solid := CollisionShape3D.new()
		solid.transform = node.transform
		solid.shape = shapes[key]
		house.add_child(solid)
		node.scale = dimensions
		if row[0]=="穿着斗篷的枝人@林":
			# Both separate display heads have a short gap above the hoods.
			for sign in [-1.,1.]:
				var peg:=MeshInstance3D.new()
				var post:=CylinderMesh.new()
				post.top_radius=.043
				post.bottom_radius=.057
				post.height=.28
				post.radial_segments=10
				peg.mesh=post
				var wax:=StandardMaterial3D.new()
				wax.albedo_color=Color("865932")
				peg.material_override=wax
				peg.position=Vector3(.335*sign,1.58,-.11*sign)
				node.add_child(peg)
	for row in info.links:
		branch(house,row)
	for row in info.rugs:
		rug(house,row)
	if int(id) <= 1010:
		preload("res://terrain/elder/keepsakes.gd").new().place(house,id)
	else:
		marks.place(house,id)
	add_child(house)
	live[id] = house

func branch(house: Node3D, row: Array):
	var piece := MeshInstance3D.new()
	var tube := CylinderMesh.new()
	tube.radial_segments = 12 if row[5] else 24
	tube.rings = 1
	tube.top_radius = row[4]
	tube.bottom_radius = row[4] if row[5] else row[4]*1.04
	tube.cap_bottom = false
	tube.cap_top = false
	tube.height = row[3]-row[2]+.01
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color("768342" if row[5] else "806044")
	mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	tube.material = mat
	piece.mesh = tube
	piece.position = Vector3(row[0],(row[2]+row[3])*.5,row[1])
	house.add_child(piece)

func rug(house: Node3D, row: Array):
	var node := MeshInstance3D.new()
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var woven: bool = row[7]
	var tint := Color("d7b779") if woven else Color(row[6])
	# Narrow concentric braid on round straw mats, a lobed edge and
	# lighter ribs following the centre vein of the leaf mats.
	var count := 96
	var rings := 24
	for j in rings+2:
		var r := minf(float(j)/rings,1.)
		for k in count:
			var phi := TAU*k/count
			var x := cos(phi)
			var z := sin(phi)
			var grain := .03*cos(8.*phi+j)
			if not woven:
				x *= (.88+.12*z)*(.93+.07*cos(28.*phi))
				grain = .13 if k%6==0 or k%48==24 else .018*cos(7.*phi)
			elif j%2==0:
				grain += .08
			st.set_color(tint.lightened(grain) if j<rings else tint.darkened(.22))
			st.add_vertex(Vector3(.5*r*x*row[4],.012 if j<=rings else -.001,.5*r*z*row[5]))
	for j in rings+2:
		for k in count:
			var a := j*count+k
			var b := j*count+(k+1)%count
			if j>0:
				for i in [a-count,a,b]:
					st.add_index(i)
				if j>1:
					for i in [a-count,b,b-count]:
						st.add_index(i)
	st.generate_normals()
	var mat := StandardMaterial3D.new()
	mat.vertex_color_use_as_albedo = true
	mat.vertex_color_is_srgb = true
	mat.roughness = .96
	mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	st.set_material(mat)
	node.mesh = st.commit()
	node.rotation.y = deg_to_rad(row[3])
	node.position = Vector3(row[0],row[1],row[2])
	house.add_child(node)
