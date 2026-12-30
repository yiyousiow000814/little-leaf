extends RefCounted
## #740 logbarge only. Both barges have the same tied load on the forward
## stack, with a clear gangway on both sides. Local units are metres.
static func attach(boat: Node3D):
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in 10:
		var center := Vector3(5.34 + sin(i * 5.13) * .12, 3.34, (i-4.5)*.37)
		var length := 8.97 + .28*cos(2.43*i)
		var bark := Color("925a34").lerp(Color("c49056"),.5+.46*sin(1.75*i))
		var sawn := Color("e1ae72")
		for side in 9:
			var a := TAU*side/9.
			var b := TAU*(side+1)/9.
			var r := .181
			var u := Vector3(0.,cos(a),sin(a))
			var v := Vector3(0.,cos(b),sin(b))
			var l := center - Vector3.RIGHT*(length*.5)
			var h := l + Vector3.RIGHT*length
			var c := bark.lightened(.09*absf(sin(a*3.)))
			face(st,l+r*u,l+r*v,h+r*v,c)
			face(st,l+r*u,h+r*v,h+r*u,c)
			for end in [l,h]:
				if end == l:face(st,end+r*v,end+r*u,end,sawn)
				else:face(st,end+r*u,end+r*v,end,sawn)
	for x in [2.03,8.45]:
		var line := [Vector2(1.57,-1.896),Vector2(3.33,-1.896),Vector2(3.54,-1.745),
				Vector2(3.54,1.745),Vector2(3.33,1.896),Vector2(1.57,1.896)]
		for i in 5:
			var a := Vector3(x-.045,line[i].x,line[i].y)
			var b := Vector3(x-.045,line[i+1].x,line[i+1].y)
			var d := Vector3.RIGHT*.09
			face(st,a,b,b+d,Color("63402e"))
			face(st,a,b+d,a+d,Color("63402e"))
	st.generate_normals()
	var support := MeshInstance3D.new()
	support.name = "LashedTimber"
	support.layers = 1 | 16384
	support.mesh = st.commit()
	var mat := ShaderMaterial.new()
	mat.shader = preload("res://terrain/boats/hull.gdshader")
	mat.set_shader_parameter("kind",1)
	var pixel := Image.create(1,1,false,Image.FORMAT_RGB8)
	pixel.fill(Color.WHITE)
	mat.set_shader_parameter("skin",ImageTexture.create_from_image(pixel))
	support.material_override = mat
	boat.add_child(support)
	var deck := boat.get_node_or_null("DeckPhysics")
	if deck:
		var solid := BoxShape3D.new()
		solid.size = Vector3(9.02,.365,3.68)
		var walk := CollisionShape3D.new()
		walk.name = "LogFeet"
		walk.shape = solid
		walk.position = Vector3(5.34,3.3425,0.)
		deck.add_child(walk)

static func face(st: SurfaceTool, a: Vector3, b: Vector3, c: Vector3, tint: Color):
	var color := tint.srgb_to_linear()
	st.set_color(color)
	st.set_uv(Vector2.ZERO)
	st.set_uv2(Vector2.ZERO)
	st.add_vertex(b)
	st.add_vertex(a)
	st.add_vertex(c)
