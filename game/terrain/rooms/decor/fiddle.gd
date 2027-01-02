extends RefCounted
# Shavings Lane 15. Two ferns and red flowers on the 16 cm handrail.
# Local to the front door so the arrangement travels with the house.
static func mount(parent):
	var surface=SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	var paint=StandardMaterial3D.new()
	paint.vertex_color_use_as_albedo=true
	paint.vertex_color_is_srgb=true
	paint.cull_mode=BaseMaterial3D.CULL_DISABLED
	paint.roughness=.85
	surface.set_material(paint)
	for x in [-3.13,-1.87,1.87]:
		var base=Vector3(x,3.995,.95)
		var clay=Color("c6754a") if x<0 else Color("639994")
		var lip=base+Vector3.UP*.189
		band(surface,base,lip,.069,.108,clay)
		band(surface,lip-Vector3.UP*.032,lip,.114,.118,clay.lightened(.2))
		band(surface,lip,lip+Vector3.UP*.006,.118,.10,clay.lightened(.34))
		band(surface,lip+Vector3.UP*.006,lip+Vector3.UP*.003,.10,0.,Color("64422b"))
		for k in 11:
			var dir=Vector3.RIGHT.rotated(Vector3.UP,k*2.4+x)
			var side=dir.cross(Vector3.UP)
			var green=Color("50743a").lerp(Color("a5bd4c"),.45+.4*sin(k*7.+x))
			var flowers=x> -2. and x<0.
			var reach=(.17+.092*cos(k*4.1)) if flowers else .25+.083*sin(k*3.7)
			var arch=.26+.08*sin(k*6.88+x)
			var prev=lip
			for j in range(1,9):
				var t=j/8.
				var p=lip+dir*reach*t+Vector3.UP*arch*t*(2.-(1. if flowers else 1.94)*t)
				band(surface,prev,p,.003,.002,green,4)
				if j>1 and (not flowers or j<6):
					for turn in [-1.,1.]:
						var tip=side*turn*(.091-.061*t)+dir*.055+Vector3.UP*.03
						blade(surface,p,tip,(p-prev).normalized()*(.025 if flowers else .012),green)
				prev=p
			if flowers:
				var axis=(dir+Vector3.UP*.65).normalized()
				for j in 6:
					var radial=side.rotated(axis,j*TAU/6.)
					blade(surface,prev,radial*.051+axis*.012,axis.cross(radial)*.025,Color("f74a3a").lightened(.18*sin(k)))
				band(surface,prev,prev+axis*.015,.016,.006,Color("ffca46"),7)
	var node=MeshInstance3D.new()
	node.mesh=surface.commit()
	parent.add_child(node)

static func blade(out,p,axis,width,color):
	var ridge=p+axis*.53+Vector3.UP*.007
	for sign_side in [-1.,1.]:
		var edge=p+axis*.48+width*sign_side
		out.set_color(color.lightened(.05*sign_side))
		for v in [p,edge,ridge,ridge,edge,p+axis]:
			out.set_normal((axis.cross(width)*sign_side).normalized())
			out.add_vertex(v)

static func band(out,a,b,ra,rb,color,n=20):
	var axis=(b-a).normalized()
	var d=Vector3.RIGHT if absf(axis.x)<.85 else Vector3.BACK
	var side=d.cross(axis).normalized()
	out.set_color(color)
	for k in n:
		var u=side.rotated(axis,k*TAU/n)
		var v=side.rotated(axis,(k+1)*TAU/n)
		var cap=absf(b.y-a.y)<.01 and ra>.05
		for i in ([0,1,2] if rb==0. else [0,1,2,2,1,3]):
			var ray=u if i%2==0 else v
			out.set_normal(Vector3.UP if cap else ray)
			out.add_vertex((a+ray*ra) if i<2 else (b+ray*rb))
