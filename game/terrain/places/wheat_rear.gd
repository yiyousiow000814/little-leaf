extends RefCounted
## 麦丘村 · Back doors. Use the same anchors as entries/main.gd, including
## the two moved houses. Street thresholds have separate indoor staircases.
const Survey = preload("res://terrain/places/village_survey.gd")
# Landing depth, tread run, riser count to grade, level change, masonry depth.
# The last rise is from the yard itself. Keep a clear turn inside the boundary wall.
const FLIGHTS = {
	"11059": [.78, .28, 7, 1.28, 1.54],
	"11063": [.85, .30, 2, .38, .55],
	"11064": [.72, .29, 3, .54, .72],
	"11067": [.53, .0, 1, .04, .66],
	"11066": [.68, .29, 2, .38, .52],
	"11082": [.73, .28, 5, .88, 1.02],
	"11084": [1.13, .275, 6, 1.055, 1.23],
}
const HALF := .70
var stone := SurfaceTool.new()
var mat := StandardMaterial3D.new()

static func anchors()->Dictionary:
	var bank = JSON.parse_string(FileAccess.get_file_as_string("res://wheat/village.json"))
	var result := {}
	for id in FLIGHTS:
		var d = bank.entries[id][1]
		result[id] = Transform3D(Basis(Vector3.UP,-d[3]),Vector3(d[0],d[1],d[2])+Survey.MAI_MOVES.get(id,Vector3.ZERO))
	return result

static func masks()->Array:
	var plots := []
	var frames := anchors()
	for id in FLIGHTS:
		var spec = FLIGHTS[id]
		var end:float = spec[0]+(spec[2]-1)*spec[1]+.19
		var corners := []
		var right := 1.82 if id=="11067" else .89
		var left := -.89
		if id=="11084":
			end=1.18
			right=.62
			left=-2.17
		for v in [Vector3(left,0,-.1),Vector3(right,0,-.1),Vector3(right,0,end),Vector3(left,0,end)]:
			var p:Vector3 = frames[id]*v
			corners.append([p.x,p.z])
		plots.append(["wheat",id,corners])
	return plots

func mount(holder: Node3D):
	var frames := anchors()
	mat.vertex_color_use_as_albedo = true
	mat.vertex_color_is_srgb = true
	mat.roughness = .89
	for id in FLIGHTS:
		var frame := Node3D.new()
		frame.name = "Rear"+id
		frame.transform = frames[id]
		holder.add_child(frame)
		var spec = FLIGHTS[id]
		stone.begin(Mesh.PRIMITIVE_TRIANGLES)
		stone.set_smooth_group(-1)
		if id=="11067":return_walk(frame)
		elif id=="11084":
			frame.transform=frame.transform*Transform3D(Basis(Vector3.UP,-PI/2),Vector3(.55,0,.54))
			flight(frame,spec[0],spec[1],spec[2],spec[3],spec[4],.522,true)
		else:flight(frame,spec[0],spec[1],spec[2],spec[3],spec[4])
		stone.generate_normals()
		var detail := MeshInstance3D.new()
		detail.mesh = stone.commit()
		detail.material_override = mat
		holder.get_node("/root/Quality").distance(detail,"scenery",0.,104.)
		frame.add_child(detail)
		stone.clear()
		if id=="11084":bank_return(holder)

# The upper garden rises four metres in one metre of run beside the landing.
# Retain its edge on the old survey line. Keep the slope underneath the coping.
func bank_return(holder:Node3D):
	var frame:=Node3D.new()
	frame.position=Vector3(7301.00,63.43,8652.1)
	holder.add_child(frame)
	var body:=StaticBody3D.new()
	body.collision_layer=8
	body.collision_mask=0
	body.set_meta("source","stoop")
	frame.add_child(body)
	stone.begin(Mesh.PRIMITIVE_TRIANGLES)
	stone.set_smooth_group(-1)
	# Continuous sloping coping. Stagger the joints on the exposed face.
	const SPAN:=.423
	for i in 10:
		var l:=i*SPAN
		var r:=l+SPAN
		var h:=bank_height(l)
		var k:=bank_height(r)
		var core:=bank_block(l,r,.026,.97,0.,h,k,Color("8b7e64"))
		var hit:=CollisionShape3D.new()
		var shape:=ConvexPolygonShape3D.new()
		shape.points=core
		hit.shape=shape
		body.add_child(hit)
		bank_block(l+.002,r-.002,-.061,1.02,0.,h+.096,k+.096,Color("c4b392"),.12)
	for row in 18:
		var y:=row*.237
		var left:=0.
		while left<10.*SPAN-.001:
			var right:=minf(10.*SPAN,left+(SPAN*.5 if left==0. and row%2 else SPAN))
			var x0:=maxf(left+.003,(y-.39)/1.14)
			var x1:=right-.003
			if x0<x1-.005:
				var tone:=Color("ae9d81").lightened(.027*((int(left/SPAN)*5+row*7)%4))
				bank_block(x0,x1,-.016,.049,y,minf(y+.229,bank_height(x0)),minf(y+.229,bank_height(x1)),tone)
			left=right
	stone.generate_normals()
	var wall:=MeshInstance3D.new()
	wall.mesh=stone.commit()
	wall.material_override=mat
	holder.get_node("/root/Quality").distance(wall,"scenery",0.,104.)
	frame.add_child(wall)
	stone.clear()

func bank_height(x:float)->float:
	return minf(4.27,.4+1.14*x)

func bank_block(l:float,r:float,z:float,back:float,y:float,h:float,k:float,shade:Color,thickness:=0.)->PackedVector3Array:
	var a:=Vector3(l,h,z)
	var b:=Vector3(r,k,z)
	var c:=Vector3(r,k,back)
	var d:=Vector3(l,h,back)
	var e:=Vector3(l,h-thickness if thickness else y,z)
	var g:=Vector3(r,k-thickness if thickness else y,z)
	var m:=Vector3(r,g.y,back)
	var n:=Vector3(l,e.y,back)
	face(a,b,c,d,shade)
	face(e,n,m,g,shade)
	face(e,g,b,a,shade)
	face(n,d,c,m,shade)
	face(e,a,d,n,shade)
	face(g,m,c,b,shade)
	return PackedVector3Array([a,b,c,d,e,g,m,n])

# The shared boundary is 68 cm from this door. Turn toward the bicycle
# along the wall, keeping the walk on the high side of the adjoining yard.
func return_walk(frame):
	var body:=StaticBody3D.new()
	body.collision_layer=8
	body.collision_mask=0
	body.set_meta("source","stoop")
	frame.add_child(body)
	solid(body,Vector3(.5,-.327,.265),Vector3(2.14,.61,.526))
	box(Vector3(.5,-.358,.264),Vector3(2.13,.556,.51),Color("9b896e"))
	for i in 4:
		var x:float=-.57+i*.535
		slab(x+.002,x+.533,.003,.527,-.022,Color("bfae92") if i%2 else Color("c2b294"))

func flight(frame,landing:float,run:float,count:int,drop:float,bed:float,half_width:=HALF,side_entry:=false):
	# A stop on the outside of the inward swinging leaf blocks the
	# sightline through the 71 mm clearance at the top of the opening.
	if not side_entry:box(Vector3(0.,2.047,-.341),Vector3(.894,.093,.047),Color("543924"))
	var rise := drop/count
	var body := StaticBody3D.new()
	body.collision_layer = 8
	body.collision_mask = 0
	body.set_meta("source","stoop")
	frame.add_child(body)
	for i in count:
		var a := .006 if i==0 else landing+(i-1)*run
		var b := landing+i*run
		var top := -.012-i*rise
		# A continuous walking surface independent of the bevelled stone joints.
		solid(body,Vector3(0.,(top-bed)*.5,(a+b)*.5),Vector3(half_width*2,bed+top,b-a))
		box(Vector3(0.,(top-.073-bed)*.5,(a+b)*.5),Vector3(half_width*2-.09,bed+top-.073,b-a-.001),Color("897963"))
		var rows := 2 if i==0 else 1
		for j in rows:
			var length := (b-a)/rows
			var split := .12 if (i+j)%2==0 else -.13
			for side in [-1,1]:
				var left := -half_width if side<0 else split
				var right := split if side<0 else half_width
				var shade := Color("baa98d") if (i+j+side+1)%3==0 else Color("b6a589")
				slab(left+.002,right-.002,a+j*length+.002,a+(j+1)*length-.002,top,shade)
	if count<4:return
	# Handrails finish above the last tread, leaving the turn into the yard open.
	var end := landing+(count-1)*run-.075
	for sign_x in [-1.,1.]:
		if side_entry and sign_x<0.:continue
		var x:float = sign_x*(half_width-.074)
		var head := Vector3(x,.88,landing-.14)
		var tail := Vector3(x,.88-(count-1)*rise,end)
		for p in [Vector3(x,.88,.13),head,tail]:
			box(p-Vector3.UP*.44,Vector3(.068,.91,.068),Color("805337"))
			box(p-Vector3.UP*.828,Vector3(.089,.136,.089),Color("514638"))
			solid(body,p-Vector3.UP*.44,Vector3(.068,.91,.068))
		for h in [0.,.44]:
			var beam := Vector3(.085,.068,.0) if h==0 else Vector3(.04,.042,.0)
			rail(body,Vector3(x,.88-h,.07),head-Vector3.UP*h,beam)
			rail(body,head-Vector3.UP*h,tail-Vector3.UP*h,beam)

	if side_entry:
		var x:=half_width-.074
		for h in [.44,.88]:
			rail(body,Vector3(-x,h,.075),Vector3(x,h,.075),Vector3(.066,.063,0))
		box(Vector3(-x,.44,.075),Vector3(.068,.91,.068),Color("805337"))
		solid(body,Vector3(-x,.44,.075),Vector3(.068,.91,.068))

func rail(body,a:Vector3,b:Vector3,size:Vector3):
	size.z = a.distance_to(b)
	var basis := Basis.looking_at(a-b,Vector3.UP)
	box((a+b)*.5,size,Color("976442"),basis)
	solid(body,(a+b)*.5,size,basis)

func solid(body,p:Vector3,size:Vector3,axes:=Basis.IDENTITY):
	var shape := CollisionShape3D.new()
	var volume := BoxShape3D.new()
	volume.size = size
	shape.shape = volume
	shape.transform = Transform3D(axes,p)
	body.add_child(shape)

func box(p:Vector3,size:Vector3,color:Color,axes:=Basis.IDENTITY):
	var mesh := BoxMesh.new()
	mesh.size = size
	stone.set_color(color)
	for v in mesh.get_faces():stone.add_vertex(p+axes*v)

func slab(l:float,r:float,a:float,b:float,y:float,color:Color):
	var q := [Vector3(l,y,b),Vector3(l,y,a),Vector3(r,y,a),Vector3(r,y,b)]
	var t := []
	for v in q:
		t.append(v+Vector3(.009 if v.x==l else -.009,0.,.009 if v.z==a else -.009))
	face(t[0],t[1],t[2],t[3],color)
	for i in 4:
		var j := (i+1)%4
		var u:Vector3 = q[i]-Vector3.UP*.01
		var v:Vector3 = q[j]-Vector3.UP*.01
		face(t[i],u,v,t[j],color.lightened(.05))
		face(u,u-Vector3.UP*.07,v-Vector3.UP*.07,v,color.darkened(.08))

func face(a,b,c,d,color):
	stone.set_color(color)
	for p in [a,b,c,a,c,d]:stone.add_vertex(p)
