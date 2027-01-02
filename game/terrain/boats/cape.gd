extends RefCounted
## South Cape, #740 grid C7. XZ below are relative to (4535,12104).
const X := 4535.
const Z := 12104.
const TOP := 1.12
const DATUM := [
	Vector2(-.85,-8.17),Vector2(3.53,-7.80),Vector2(1.08,20.83),
	Vector2(-6.07,28.84),Vector2(-9.35,25.91),Vector2(-3.18,18.98)]
const POSTS := [13722,13723]

static func level(z: float) -> float:
	return lerpf(2.14,TOP,clampf((z-12099.)/10.,0.,1.))

static func lamps(rows: Dictionary):
	for row in rows.old:
		if row[10] in POSTS:
			var h := level(row[2])
			row[8] += h-row[1]
			row[1] = h

static func equipment(data: Dictionary):
	for key in ["barrel","crate","lifering","bollard","winch","lamp","quaystep","ladder"]:
		var group: Array = data.get(key,[])
		for p in group.duplicate():
			var point := Vector2(p[0]-X,p[2]-Z)
			if point.length()>32. or point.y < -9.:continue
			if key=="quaystep" or key=="ladder":
				group.erase(p) # Replace the two dry-land templates by a flight and a sea ladder.
			else:
				p[1]=level(p[2])
		if group.is_empty():data.erase(key)

var st := SurfaceTool.new()
var floor_faces := PackedVector3Array()
var origin := Vector3(X,0.,Z)

func pt(a:Vector2,h:float) -> Vector3:
	return Vector3(a.x,h,a.y)

func quad(a:Vector3,b:Vector3,c:Vector3,d:Vector3,color:Color,walk:=false):
	if walk:floor_faces.append_array(PackedVector3Array([a,b,c,a,c,d]))
	st.set_color(color.srgb_to_linear())
	st.set_uv(Vector2.ZERO)
	st.set_uv2(Vector2.ZERO)
	for p in [a,b,c,a,c,d]:st.add_vertex(p)

func face(p:Vector2,q:Vector2,side:int):
	var count:=ceili(p.distance_to(q)/1.12)
	var out:=Vector2(q.y-p.y,p.x-q.x).normalized()
	var tint:=Color("a88f76")
	for row in 7:
		var y:=float(row)*.39
		var shift:=.5*(row%2)
		for i in range(-row%2,count):
			var a:=p.lerp(q,maxf(0.,(i+shift)/count))
			var b:=p.lerp(q,minf(1.,(i+1.+shift)/count))
			var h0:=level(a.y+Z)-y
			var h1:=level(b.y+Z)-y
			var c:=tint.lerp(Color("726961"),clampf(.29+.11*row+.14*sin(side+3.52*i+row),0.,1.))
			quad(pt(a,h0),pt(b,h1),pt(b,h1-.39),pt(a,h0-.39),c)
			if row==0:
				var edge:=out*.045
				quad(pt(a+edge,h0),pt(b+edge,h1),pt(b+edge,h1-.17),pt(a+edge,h0-.17),Color("c1a68b"))
				quad(pt(a,h0),pt(b,h1),pt(b+edge,h1),pt(a+edge,h0),Color("dbc39b"))

func pave(a:Vector2,b:Vector2,c:Vector2,d:Vector2):
	var n:=ceili(maxf(a.distance_to(d),b.distance_to(c))/.69)
	for i in n:
		var t0:=float(i)/n
		var t1:=float(i+1)/n
		var left:=a.lerp(d,t0)
		var right:=b.lerp(c,t0)
		var back:=a.lerp(d,t1)
		var end:=b.lerp(c,t1)
		for j in 5:
			var u:=float(j)/5.
			var v:=float(j+1)/5.
			var p:=left.lerp(right,u)
			var q:=left.lerp(right,v)
			var r:=back.lerp(end,v)
			var s:=back.lerp(end,u)
			var color:=Color("c5ad91").lerp(Color("dfcba7"),.5+.26*sin(i*7.56+j*2.31)+(.2 if j in [0,4] else 0.))
			quad(pt(p,level(Z+p.y)),pt(q,level(Z+q.y)),pt(r,level(Z+r.y)),pt(s,level(Z+s.y)),color,true)

func stairs():
	var start:=Vector2(.17,22.02)
	var dir:=Vector2.from_angle(.856)
	var across:=Vector2(-dir.y,dir.x)*1.29
	for j in 8:
		var p:=start+dir*(j*.309-.15)
		var q:=p+dir*.309
		var h:=TOP-.14*(j+1)
		quad(pt(p-across,h),pt(p+across,h),pt(q+across,h),pt(q-across,h),Color("baaa93").darkened(.035*j),true)
		quad(pt(q+across,h),pt(q-across,h),pt(q-across,-1.9),pt(q+across,-1.9),Color("947d6d"))
		for side in [-1,1]:
			var u:Vector2=p+across*side
			var v:Vector2=q+across*side
			quad(pt(u,h),pt(v,h),pt(v,-1.9),pt(u,-1.9),Color("947d6d"))

func rod(a:Vector3,b:Vector3,r:float):
	var axis:=(b-a).normalized()
	var x:=axis.cross(Vector3.FORWARD if absf(axis.y)>.9 else Vector3.UP).normalized()*r
	var y:=axis.cross(x)
	for j in 7:
		var u:=x*cos(TAU*j/7.)+y*sin(TAU*j/7.)
		var v:=x*cos(TAU*(j+1)/7.)+y*sin(TAU*(j+1)/7.)
		quad(a+u,b+u,b+v,a+v,Color("564942"))

func install(world:Node3D):
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var t:=DATUM
	pave(t[0],t[1],t[2],t[5])
	pave(t[5],t[2],t[3],t[4])
	for i in t.size():face(t[i],t[(i+1)%6],i)
	stairs()
	var edge:=Vector3(-1.75,0.,24.38)
	var right:=Vector3(.666,0.,-.746)
	var out:=Vector3(.746,0.,.666)
	for s in [-1,1]:
		var p:Vector3=edge+right*(.31*s)
		rod(p-Vector3.UP*.53,p+Vector3.UP*1.72,.045)
		rod(p+Vector3.UP*1.72,p+Vector3.UP*1.72-out*.52,.045)
		rod(p+Vector3.UP*1.72-out*.52,p+Vector3.UP*1.09-out*.52,.045)
	for i in 9:
		var p:=edge+Vector3.UP*(.253*i-.47)
		rod(p-right*.31,p+right*.31,.034)
	# Oil tender mooring, authored moorl in C7.
	# The survey line ends 30 cm aft of the model. Make a loose hitch
	# round the actual sternpost, tall enough for the mooring's small swell.
	var cleat := Vector3(2.25,level(12106.6)+.245,2.6)
	var stern := Vector3(4.23,0.,8.32)+Basis(Vector3.UP,-1.656)*Vector3(-3.3,1.15,0.)
	for i in 12:
		var a:=TAU*i/12.
		var b:=TAU*(i+1)/12.
		rod(stern+Vector3(.089*cos(a),0.,.112*sin(a)),stern+Vector3(.089*cos(b),0.,.112*sin(b)),.022)
	var tie := stern-Vector3(.089,0.,0.)
	var prev := tie
	for i in range(1,10):
		var u:=float(i)/9.
		var current:=tie.lerp(cleat,u)-Vector3.UP*(.73*u*(1.-u))
		rod(prev,current,.026)
		prev=current
	st.generate_normals()
	var pier:=MeshInstance3D.new()
	pier.name = "CapeOilSteps"
	pier.mesh = st.commit()
	pier.position = origin
	pier.layers = 1|16384
	var mat:=ShaderMaterial.new()
	mat.shader = preload("res://terrain/boats/hull.gdshader")
	var pixel := Image.create(1,1,false,Image.FORMAT_RGB8)
	pixel.fill(Color.WHITE)
	mat.set_shader_parameter("skin",ImageTexture.create_from_image(pixel))
	pier.material_override = mat
	var body:=StaticBody3D.new()
	body.collision_layer=8
	body.collision_mask=0
	var shape:=ConcavePolygonShape3D.new()
	shape.backface_collision=true
	shape.set_faces(floor_faces)
	var hit:=CollisionShape3D.new()
	hit.shape=shape
	body.add_child(hit)
	pier.add_child(body)
	world.add_child(pier)
