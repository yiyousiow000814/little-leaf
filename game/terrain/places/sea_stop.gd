extends Node3D
## Coastal waiting shelters. The canopy beam and bus plaque are part of
## the source traffic mesh. A bolted saddle closes the 270 mm air gap.
const SITES := preload("res://terrain/places/sea_sites.gd").SITES
const ENAMEL := Color("498182")
const BRASS := Color("e2af65")
const IVORY := Color("f4e3bf")
const TRIM := Color("315465")

func _ready() -> void:
	var mesh := _bracket()
	for row in SITES:
		var instance := MeshInstance3D.new()
		instance.mesh = mesh
		instance.position = Vector3(row[0], row[3], row[1])
		instance.rotation.y = -row[2]
		get_node("/root/Quality").distance(instance,"scenery",0.,82.,5.)
		add_child(instance)

func _part(st: SurfaceTool, primitive: PrimitiveMesh, at: Vector3, paint: Color, turn := Basis.IDENTITY) -> void:
	var a := primitive.get_mesh_arrays()
	for i in a[Mesh.ARRAY_INDEX]:
		st.set_color(paint)
		st.set_normal(turn * a[Mesh.ARRAY_NORMAL][i])
		st.add_vertex(at + turn * a[Mesh.ARRAY_VERTEX][i])

func _plate(st: SurfaceTool, at: Vector3, size: Vector3, paint: Color) -> void:
	var p := BoxMesh.new()
	p.size = size
	_part(st,p,at,paint)

func _pin(st: SurfaceTool, at: Vector3, radius: float, length: float, paint: Color, axis := Vector3.UP) -> void:
	var p := CylinderMesh.new()
	p.top_radius = radius
	p.bottom_radius = radius
	p.height = length
	p.radial_segments = 12
	p.rings = 0
	_part(st,p,at,paint,Basis(Quaternion(Vector3.UP,axis)))

func _bracket() -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	# The existing beam runs 25 mm left of the centre of the plaque.
	_plate(st,Vector3(-2.288,2.768,.38),Vector3(.112,.152,.127),ENAMEL)
	_pin(st,Vector3(-2.288,2.761,.38),.019,.128,BRASS,Vector3.RIGHT)
	_plate(st,Vector3(-2.263,2.690,.38),Vector3(.431,.042,.102),TRIM)
	_plate(st,Vector3(-2.263,2.454,.38),Vector3(.475,.026,.103),ENAMEL)
	for edge in [-1.,1.]:
		var x: float = -2.263+.17*edge
		_pin(st,Vector3(x,2.568,.38),.017,.218,ENAMEL)
		for height in [2.475,2.658]:
			_pin(st,Vector3(x,height,.38),.028,.026,BRASS)
		_pin(st,Vector3(x,2.721,.38),.021,.027,BRASS)
		# Two straps turn down the outer edges. Give the front face
		# real pins without covering the existing text-free symbol.
		var end: float = -2.263+.271*edge
		_plate(st,Vector3(end,2.169,.38),Vector3(.035,.574,.142),IVORY)
		for height in [1.949,2.388]:
			_pin(st,Vector3(end,height,.38),.011,.161,BRASS,Vector3.BACK)
			_pin(st,Vector3(end,height,.38),.013,.054,BRASS,Vector3.RIGHT)
		_pin(st,Vector3(-2.263+.12*edge,2.124,.458),.023,.036,BRASS,Vector3.BACK)
		_pin(st,Vector3(-2.263+.12*edge,2.124,.478),.015,.01,IVORY,Vector3.BACK)
	var mat := StandardMaterial3D.new()
	mat.vertex_color_use_as_albedo = true
	mat.vertex_color_is_srgb = true
	mat.roughness = .62
	st.set_material(mat)
	st.index()
	return st.commit()
