extends RefCounted
## Local-metre scenery. Each piece shares its caller's materials, with one
## mesh surface per finish. Only the lantern light needs a runtime node.

class Joinery:
	var surfaces := {}

	func face(finish: String, a: Vector3, b: Vector3, c: Vector3, d = null):
		if not surfaces.has(finish):
			var surface := SurfaceTool.new()
			surface.begin(Mesh.PRIMITIVE_TRIANGLES)
			surfaces[finish] = surface
		var buf: SurfaceTool = surfaces[finish]
		var normal := (c-a).cross(b-a).normalized()
		var side := Vector3.UP.cross(normal).normalized() if absf(normal.y)<.9 else Vector3.RIGHT
		var rise := normal.cross(side)
		for p: Vector3 in ([a,b,c] if d == null else [a,b,c,a,c,d]):
			buf.set_normal(normal)
			buf.set_uv(Vector2(p.dot(side),p.dot(rise)))
			buf.add_vertex(p)

	func loft(finish: String, a: Vector3, b: Vector3, profile: Array, ratio := 1.0):
		for i in profile.size():
			var u: Vector3 = profile[i-1]
			var v: Vector3 = profile[i]
			face(finish,a+u,a+v,b+v*ratio,b+u*ratio)
			face(finish,a,a+v,a+u)
			face(finish,b,b+u*ratio,b+v*ratio)

	# Clipped corners pick up highlights even on the small rails and pickets.
	func board(finish: String, a: Vector3, b: Vector3, width: float, depth: float, bevel: float, ratio := 1.0):
		var w := width*.5
		var d := depth*.5
		var u := w-bevel
		var v := d-bevel
		loft(finish,a,b,[Vector3(w,0,v),Vector3(u,0,d),Vector3(-u,0,d),Vector3(-w,0,v),
				Vector3(-w,0,-v),Vector3(-u,0,-d),Vector3(u,0,-d),Vector3(w,0,-v)],ratio)

	func spindle(finish: String, a: Vector3, b: Vector3, bottom: float, top: float, sides := 10):
		var up := (b-a).normalized()
		var x := Vector3.RIGHT if absf(up.x)<.92 else Vector3.BACK
		var z := x.cross(up).normalized()
		x = up.cross(z)
		var profile := []
		for j in sides:
			var angle := TAU*j/sides
			profile.append(bottom*(cos(angle)*x+sin(angle)*z))
		loft(finish,a,b,profile,top/bottom)

	func turn(finish: String, lo: float, hi: float, r: float, tip: float, sides := 10):
		spindle(finish,Vector3.UP*lo,Vector3.UP*hi,r,tip,sides)

	func install(parent: Node3D, label: String, origin: Vector3, mats: Dictionary, basis := Basis.IDENTITY):
		var mesh := ArrayMesh.new()
		for key in surfaces:
			var buf: SurfaceTool = surfaces[key]
			buf.set_material(mats[key])
			buf.index()
			buf.commit(mesh)
			mesh.surface_set_name(mesh.get_surface_count()-1,key)
		var item := MeshInstance3D.new()
		item.mesh = mesh
		item.name = label
		item.transform = Transform3D(basis,origin)
		parent.add_child(item)


func chimney(parent: Node3D, at: Vector3, height: float, mats: Dictionary):
	if height<=0.0:
		return
	var part := Joinery.new()
	# Scale the exposed cap on short flues without stretching it on tall stacks.
	var scale := minf(1.0,height/1.25)
	var neck := height-.61*scale
	part.board("plaster",Vector3.ZERO,Vector3.UP*neck,.56,.49,.047,.90)
	part.board("metal",Vector3.ZERO,Vector3.UP*.12*scale,.69,.62,.052,.90)
	part.board("stone",Vector3.UP*(neck-.145*scale),Vector3.UP*(neck-.054*scale),.53,.47,.034,1.17)
	part.board("trim",Vector3.UP*(neck-.06*scale),Vector3.UP*(neck+.032*scale),.65,.57,.031)
	# Fired clay neck, flared lip and a vented, folded rain hood.
	part.turn("stone",neck+.027*scale,neck+.229*scale,.224,.185,12)
	part.turn("trim",neck+.204*scale,neck+.274*scale,.212,.229,12)
	part.turn("metal",neck+.272*scale,neck+.278*scale,.153,.153,12)
	for i in 4:
		var p := Vector3.RIGHT.rotated(Vector3.UP,PI*.5*i+PI*.25)*.191
		part.spindle("metal",p+Vector3.UP*(neck+.26*scale),p+Vector3.UP*(neck+.486*scale),.022,.017,6)
	part.turn("metal",height-.174*scale,height-.139*scale,.326,.337,8)
	part.turn("paint",height-.139*scale,height-.031*scale,.337,.079,8)
	part.turn("brass",height-.033*scale,height,.083,.055,8)
	part.install(parent,"Chimney",at,mats)


func fence(parent: Node3D, start: Vector3, end: Vector3, mats: Dictionary):
	var span := end-start
	var across := Vector3(span.x,0,span.z)
	var distance := across.length()
	if distance<.15:
		return
	var part := Joinery.new()
	var sections := ceili(distance/2.35)
	var pitch := distance/sections
	var delta := Vector3(distance,span.y,0)/sections
	for i in sections+1:
		var p := delta*i
		part.board("wood",p,p+Vector3.UP*.996,.143,.143,.014)
		part.board("stone",p,p+Vector3.UP*.158,.185,.185,.018,.94)
		part.board("paint",p+Vector3.UP*.938,p+Vector3.UP*1.002,.167,.167,.014)
		part.board("trim",p+Vector3.UP*1.002,p+Vector3.UP*1.061,.19,.19,.018,.43)
		if i==sections:
			break
		for h: float in [.29,.722]:
			var a := p+Vector3.UP*h
			part.spindle("wood",a,a+delta,.061,.061,8)
		# Small variations in the rounded picket tops follow the grade.
		var count := maxi(0,roundi((pitch-.17)/.192))
		for j in count:
			var center := p+delta*((.085+(j+.5)*(pitch-.17)/count)/pitch)+Vector3.BACK*.079
			var tip := .881+.036*cos((i*count+j)*2.31)+.039*cos((j+.5)*TAU/count)
			var finish := "paint" if (i*count+j)%5==2 else "wood"
			part.board(finish,center+Vector3.UP*.092,center+Vector3.UP*tip,.122,.055,.009)
			part.board(finish,center+Vector3.UP*tip,center+Vector3.UP*(tip+.048),.122,.055,.009,.51)
			for h: float in [.29,.722]:
				var peg := center+Vector3.UP*h+Vector3.BACK*.026
				part.spindle("brass",peg,peg+Vector3.BACK*.011,.015,.011,6)
	var x := across.normalized()
	part.install(parent,"Fence",start,mats,Basis(x,Vector3.UP,x.cross(Vector3.UP)))


func lamp(parent: Node3D, at: Vector3, mats: Dictionary) -> OmniLight3D:
	var part := Joinery.new()
	part.turn("stone",0,.096,.233,.223,8)
	part.turn("stone",.096,.319,.198,.152,8)
	part.turn("metal",.319,.394,.166,.147)
	part.turn("paint",.394,.579,.143,.103)
	part.turn("paint",.579,2.528,.103,.076)
	for y in [.561,.608,2.414,2.463]:
		var r := .117 if y<1.0 else .092
		part.turn("brass",y,y+.024,r,r)
	part.turn("paint",2.526,2.658,.089,.182,8)
	part.turn("metal",2.658,2.721,.197,.235,8)
	part.turn("brass",2.721,2.751,.24,.24,8)
	# Six tapered milk-glass panes with thin uprights at the arrises.
	part.turn("lantern",2.751,3.241,.203,.295,6)
	for i in 6:
		var radial := Vector3.RIGHT.rotated(Vector3.UP,i*TAU/6)
		var a := Vector3.UP*2.74+radial*.206
		var b := Vector3.UP*3.25+radial*.298
		part.spindle("metal",a,b,.021,.018,6)
		part.spindle("brass",a,a.lerp(b,.086),.027,.023,6)
	part.turn("metal",3.233,3.289,.322,.345,6)
	part.turn("brass",3.289,3.314,.385,.39,6)
	part.turn("paint",3.314,3.389,.39,.212,6)
	part.turn("paint",3.389,3.482,.212,.077,6)
	part.turn("metal",3.482,3.511,.091,.076,8)
	part.turn("brass",3.511,3.558,.036,.062)
	part.turn("brass",3.558,3.615,.062,.018)
	part.install(parent,"LanternPost",at,mats)
	var light := OmniLight3D.new()
	light.name = "LanternLight"
	light.position = at+Vector3.UP*2.985
	parent.add_child(light)
	return light
