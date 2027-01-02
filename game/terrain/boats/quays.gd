extends RefCounted
## #740 b64759358, Old City, facing east. Local XZ origin lies just
## behind the boarding pocket. The existing public quay is at 1.55 m.
const ORIGIN := Vector3(11110., 0., 10331.)
const STONE := Color("c2af95")
const IRON := Color("535963")
const TIMBER := Color("916046")
const LINE := Color("efbb54")
const BED := 2.613
const LIP := .522
const RIM := .96
const GAP := 2.8
var builder := preload("res://terrain/boats/cape.gd").new()

func surface(x:float, z:float) -> Vector3:
	# A flat band around the landing, plus a side return clear of the
	# old bench. The road climbs the south ramp from the ferry slope.
	var lift := clampf((x+18.)/9.,0.,1.)
	var rise := minf(clampf((15.-z)/12.,0.,1.),clampf((z+5.75)/2.75,0.,1.))
	return Vector3(x,1.562+1.238*lift*rise,z)

func slab():
	var xs := [-18., -16.5, -15., -13.5, -12., -10.5, -9., -7.5, -6., -4.5, -3., -1.5, LIP, RIM]
	var zs := [-5.75, -4.85, -3.95, -3., -GAP, -1.85, -.92, 0., .92, 1.85, GAP, 3.]
	for i in range(1,13):zs.append(3.+i)
	for i in range(xs.size()-1):
		for j in range(zs.size()-1):
			var p := surface(xs[i],zs[j])
			var q := surface(xs[i+1],zs[j])
			var r := surface(xs[i+1],zs[j+1])
			var s := surface(xs[i],zs[j+1])
			var c := STONE.lerp(Color("978a7a"),.28+.1*sin(1.37*i+3.12*j))
			if p.x>=LIP-.001:
				c = Color("dbcaaf")
				if p.z>=-GAP-.001 and s.z<=GAP+.001:
					c = IRON
					p.y=BED
					q.y=BED
					r.y=BED
					s.y=BED
					builder.quad(p,s,Vector3(s.x,2.8,s.z),Vector3(p.x,2.8,p.z),IRON)
					if absf(p.z+GAP)<.001:builder.quad(q,p,Vector3(p.x,2.8,p.z),Vector3(q.x,2.8,q.z),IRON)
					if absf(s.z-GAP)<.001:builder.quad(s,r,Vector3(r.x,2.8,r.z),Vector3(s.x,2.8,s.z),IRON)
				builder.quad(r,q,Vector3(q.x,1.54,q.z),Vector3(r.x,1.54,r.z),Color("938272"))
			builder.quad(p,q,r,s,c,true)
	# Follow the approach lane out of the bend and align with the flap.
	var track := PackedVector2Array()
	for i in 17:
		var a:=PI*.5*(1.-i/16.)
		track.append(Vector2(-12.5,10.5)+4.5*Vector2.from_angle(a))
	for i in range(10,4,-1):track.append(Vector2(-8.,i))
	for i in 17:
		var a:=PI*(1.+.5*i/16.)
		track.append(Vector2(-3.5,4.5)+4.5*Vector2.from_angle(a))
	track.append(Vector2(.51,0.))
	var prev_left:Vector3
	var prev_right:Vector3
	for i in track.size():
		var edge:=track[mini(i+1,track.size()-1)]-track[maxi(0,i-1)]
		var n:=Vector2(-edge.y,edge.x).normalized()*.062
		var left:=surface(track[i].x-n.x,track[i].y-n.y)+Vector3.UP*.014
		var right:=surface(track[i].x+n.x,track[i].y+n.y)+Vector3.UP*.014
		if i:builder.quad(prev_left,prev_right,right,left,LINE)
		prev_left=left
		prev_right=right

func post(p:Vector3,h:float,r:float,color:Color):
	var top := p + Vector3.UP*h
	for j in 12:
		var a:=Vector2.from_angle(TAU*j/12.)*r
		var b:=Vector2.from_angle(TAU*(j+1)/12.)*r
		var u:=Vector3(a.x,0.,a.y)
		var v:=Vector3(b.x,0.,b.y)
		builder.quad(p+v,p+u,top+u,top+v,color.darkened(.04*(j%3)))
		if j<10:
			var o:=Vector3(r,0.,0.)
			var w:=Vector2.from_angle(TAU*(j+2)/12.)*r
			if j%2==0:builder.quad(top+o,top+v,top+Vector3(w.x,0.,w.y),top+Vector3(r*cos(TAU*mini(j+3,11)/12.),0.,r*sin(TAU*mini(j+3,11)/12.)),color.lightened(.11))

func line(a:Vector3,b:Vector3,sag:float,radius:float):
	var prev:=a
	for i in range(1,9):
		var t:=i/8.
		var v:=a.lerp(b,t)-Vector3.UP*(4.*sag*t*(1.-t))
		builder.rod(prev,v,radius)
		prev=v

func fittings():
	for sign_z in [-1.,1.]:
		# Two low chains leave a clear six metres between the end posts.
		var first:=surface(.73,sign_z*3.14)
		var second:=surface(.73,sign_z*4.82)
		for p in [first,second]:
			post(p,.61,.068,IRON)
			post(p+Vector3.UP*.58,.055,.082,Color("a78b57"))
		line(first+Vector3.UP*.535,second+Vector3.UP*.535,.192,.017)
		var bollard:=surface(.4,sign_z*8.)
		post(bollard,.092,.27,IRON)
		post(bollard+Vector3.UP*.092,.28,.144,IRON)
		post(bollard+Vector3.UP*.372,.082,.208,IRON)
		line(Vector3(4.18,2.73,sign_z*3.79),bollard+Vector3.UP*.29,.26,.041)
	for x in [12.,28.]:
		for u in [Vector2(-.205,.1),Vector2(.205,.1),Vector2(0.,-.24)]:
			var p:=Vector3(x+u.x,-3.35,5.4+u.y)
			post(p,6.85,.175,TIMBER)
			for y in [2.38,3.31]:post(Vector3(p.x,y,p.z),.091,.184,IRON)
		line(Vector3(x,2.73,4.13),Vector3(x,2.82,5.1),.087,.044)

func install(world:Node3D):
	builder.st.begin(Mesh.PRIMITIVE_TRIANGLES)
	slab()
	fittings()
	builder.st.generate_normals()
	var pier:=MeshInstance3D.new()
	pier.name = "VehicleSlip"
	pier.mesh = builder.st.commit()
	pier.position = ORIGIN
	pier.layers = 1|16384
	var mat:=ShaderMaterial.new()
	mat.shader = preload("res://terrain/boats/hull.gdshader")
	pier.material_override = mat
	var body:=StaticBody3D.new()
	body.collision_layer=8
	body.collision_mask=0
	var shape:=ConcavePolygonShape3D.new()
	shape.backface_collision=true
	shape.set_faces(builder.floor_faces)
	var hit:=CollisionShape3D.new()
	hit.shape=shape
	body.add_child(hit)
	pier.add_child(body)
	world.add_child(pier)
