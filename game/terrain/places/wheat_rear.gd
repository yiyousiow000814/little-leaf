extends RefCounted
## 麦丘村 · Back doors. Use the same anchors as entries/main.gd, including
## the two moved houses. Street thresholds have separate indoor staircases.
const Survey = preload("res://terrain/places/village_survey.gd")
# Landing depth, tread run, riser count to grade, level change, masonry depth.
# The last rise is from the yard itself. Keep a clear turn inside the boundary wall.
const FLIGHTS = {
	"11040": [.65, .29, 2, .37, .49],
	"11043": [.65, .29, 2, .37, .49],
	"11047": [.65, .29, 3, .55, .67],
	"11059": [.78, .28, 7, 1.28, 1.54],
	"11063": [.85, .30, 2, .38, .55],
	"11064": [.72, .29, 3, .54, .72],
	"11067": [.53, .0, 1, .04, .66],
	"11066": [.61, .29, 2, .38, .52],
	"11082": [.73, .0, 1, .15, .34],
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
		if id in ["11064","11066"]:end+=1.01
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
		if id=="11082":
			upper_boundary(frame.transform.affine_inverse())
			garden_shrubs(holder)
		stone.generate_normals()
		var detail := MeshInstance3D.new()
		detail.mesh = stone.commit()
		detail.material_override = mat
		holder.get_node("/root/Quality").distance(detail,"scenery",0.,104.)
		frame.add_child(detail)
		stone.clear()
		if id=="11084":bank_return(holder)

# 11084. The upper garden is 4.1 m above the rear door path. Each metre of
# the return ends on a terrain sample. Cut the shared terrain/collision grid
# below the lower of the two neighbouring caps at each step.
const HEIGHTS := [1.21, 2.16, 3.11, 4.27]
static func grade(world,origin:Vector2i,im:Image):
	var area:=Rect2i(origin,im.get_size())
	# Two released B16 flights. The extra metre covers the four terrain
	# samples interpolated at the boundary of each 1.2 m level run-out.
	if area.grow(8).intersects(Rect2i(7358,8535,129,119)):
		var doors:=anchors()
		for id in ["11064","11066"]:
			var door:Transform3D=doors[id]
			var foot:=door.origin
			var spec=FLIGHTS[id]
			var reach:float=spec[0]+(spec[2]-1)*spec[1]+1.2
			for x in range(floori(foot.x)-6,floori(foot.x)+7):
				for z in range(floori(foot.z)-6,floori(foot.z)+7):
					# Keep the steep street bank under the two neighbouring
					# walls. The last level sample is inside the yard.
					if id=="11066" and (z>8536 or x>7488):continue
					var q:=door.affine_inverse()*Vector3(x,foot.y,z)
					var margin:=maxf(absf(q.x)-.7,maxf(-q.z,q.z-reach))
					var weight:=1.-smoothstep(1.31,2.15,margin)
					if weight>0.:cut(world,origin,im,x,z,foot.y-spec[3],weight)
	# The dog house has moved relative to the baked height field. Flatten
	# the back garden to one riser below the floor. Blend inside the
	# foundation and stop before the rail embankment to the south.
	if area.grow(10).has_point(Vector2i(7295,8532)):
		for x in range(7287,7305):
			for z in range(8525,8538):
				var delta:=Vector2(x-7287.26,z-8528.13)
				var lateral:=delta.dot(Vector2(-.624732,.78084))
				var depth:=delta.dot(Vector2(.78084,.624732))
				var edge:=minf(minf(lateral+9.35,6.9-lateral),minf(depth-5.85,17.05-depth))
				if edge>0.:cut(world,origin,im,x,z,64.05,smoothstep(0.,1.25,edge))
	if not area.grow(10).has_point(Vector2i(7308,8649)):return
	for i in 5:
		var cap:float=63.43+HEIGHTS[maxi(i-1,0)]-.15
		cut(world,origin,im,7301+i,8653,cap)
	# The adjoining plot (11051) is level at 67.62. Keep the lower cells
	# behind the diagonal face as well, so neither triangle can cross it.
	for x in range(7306,7314):
		for sum_xz in [15956,15957,15958]:
			var z:int=sum_xz-x
			if z>=8645:cut(world,origin,im,x,z,63.52+.10*maxi(x-7310,0))
	for x in range(7312,7318):
		var grade_y:=64.24+.16*(x-7312)
		cut(world,origin,im,x,8644,grade_y)
		cut(world,origin,im,x,8645,grade_y)

static func cut(world,origin:Vector2i,im:Image,x:int,z:int,cap:float,blend:float=0.):
	var at:=Vector2i(x,z)-origin
	if not Rect2i(Vector2i.ZERO,im.get_size()).has_point(at):return
	var u:=(x-3.)/6.
	var v:=(z-3.)/6.
	var a:=floori(u)
	var b:=floori(v)
	var dem:Image=world.dem
	var base:=lerpf(lerpf(dem.get_pixel(a,b).r,dem.get_pixel(a+1,b).r,u-a),
		lerpf(dem.get_pixel(a,b+1).r,dem.get_pixel(a+1,b+1).r,u-a),v-b)
	var current:=im.get_pixelv(at).r
	if blend>0.:im.set_pixelv(at,Color(lerpf(current,cap-base,blend),0.,0.))
	elif base+current>cap:im.set_pixelv(at,Color(cap-base,0.,0.))

func garden_shrubs(holder:Node3D):
	for plant in [[Vector3(7294.65,63.93,8537.1),Vector3(.52,.52,.41),"bush"],
			[Vector3(7299.1,64.04,8529.8),Vector3(.55,.58,.54),"bush_1"]]:
		var crown:=MeshInstance3D.new()
		var leaf:=mat.duplicate() as StandardMaterial3D
		leaf.albedo_color=Color("a8bc91")
		crown.mesh=preload("res://terrain/cover/shrub.gd").new().build(plant[2],leaf)
		crown.position=plant[0]
		crown.scale=plant[1]
		holder.get_node("/root/Quality").distance(crown,"scenery",0.,104.)
		holder.add_child(crown)

# Preserve only the unreleased fourth side until the neighbour section arrives.
func upper_boundary(to_local:Transform3D):
	var line:=PackedVector3Array([
		Vector3(7302.81,65.68,8530.48),Vector3(7296.93,64.77,8525.94)])
	for i in line.size()-1:
		var a:=line[i]
		var b:=line[i+1]
		var axis:=(b-a)*Vector3(1,0,1)
		var length:=axis.length()
		var dir:=axis/length
		var axes:=to_local.basis*Basis((b-a)/length,Vector3.UP,dir.cross(Vector3.UP))
		var rows:=ceili((maxf(a.y,b.y)-63.26)/.31)
		var mid:=(a+b)*.5+Vector3.UP*(.05-rows*.155)
		box(to_local*mid,Vector3(length+.10,rows*.31,.233),Color("796b59"),axes)
		for j in rows:
			var start:=0.
			while start<length:
				var end:=minf(length,start+(.36 if start==0. and j%2 else .72))
				var centre:=a.lerp(b,(start+end)*.5/length)-Vector3.UP*(.155+j*.31)
				var tint:=Color("a5957b") if (j+roundi(start*1.4))%3 else Color("a19177")
				box(to_local*centre,Vector3(end-start-.009,.302,.26),tint,axes)
				start=end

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
	for i in HEIGHTS.size():
		var l:=float(i)
		var r:=l+(1.23 if i==3 else 1.)
		var h:float=HEIGHTS[i]
		var core:=bank_block(l,r,.026,.97,0.,h,h,Color("8b7e64"))
		var hit:=CollisionShape3D.new()
		var shape:=ConvexPolygonShape3D.new()
		shape.points=core
		hit.shape=shape
		body.add_child(hit)
		for j in 2:
			var a:=lerpf(l,r,j*.5)
			var b:=lerpf(l,r,(j+1)*.5)
			bank_block(a+.002,b-.002,-.061,1.02,0.,h+.096,h+.096,Color("bdab8d") if (i+j)%2 else Color("b5a687"),.12)
		for row in ceili(h/.237):
			var y:=row*.237
			var left:=l
			while left<r-.001:
				var right:=minf(r,left+(.25 if left==l and row%2 else .50))
				var tone:=Color("ae9d81").lightened(.027*((int(left*2)*5+row*7)%4))
				var top:=minf(y+.229,h)
				bank_block(left+.003,right-.003,-.016,.049,y,top,top,tone)
				left=right
			# Return the masonry around the exposed riser, towards the upper yard.
			var sill:float=HEIGHTS[i-1]+.096 if i else 0.
			if y+.229>sill:
				var z:=.049
				while z<.965:
					var next:=minf(.97,z+(.31 if row%2 and z==.049 else .46))
					var top:=minf(y+.229,h)
					if top>maxf(y,sill):
						bank_block(l-.022,l+.005,z+.003,next-.003,maxf(y,sill),top,top,Color("b4a387").lightened(.02*(row%3)))
					z=next
	stone.generate_normals()
	var wall:=MeshInstance3D.new()
	wall.mesh=stone.commit()
	wall.material_override=mat
	holder.get_node("/root/Quality").distance(wall,"scenery",0.,104.)
	frame.add_child(wall)
	stone.clear()
	terrace(holder,Vector3(7305.09,63.43,8652.08),PI/4,10.36,1.38)
	terrace(holder,Vector3(7312.36,63.43,8644.79),0.,2.79,1.26)
	# Continue beneath the pre-existing boundary stone and end at its post.
	terrace(holder,Vector3(7315.13,63.43,8644.74),-.26,1.94,1.30,3.18)

# Return the wall along the high garden instead of stretching lawn over a
# near vertical cut. Use the same level courses as the rear stair.
func terrace(holder:Node3D,start:Vector3,angle:float,span:float,depth:float,h:=4.27):
	var frame:=Node3D.new()
	frame.position=start
	frame.rotation.y=angle
	holder.add_child(frame)
	var body:=StaticBody3D.new()
	body.collision_layer=8
	body.collision_mask=0
	body.set_meta("source","stoop")
	frame.add_child(body)
	solid(body,Vector3(span*.5,h*.5,depth*.5),Vector3(span,h,depth))
	stone.begin(Mesh.PRIMITIVE_TRIANGLES)
	stone.set_smooth_group(-1)
	box(Vector3(span*.5,h*.5,depth*.5),Vector3(span,h,depth),Color("8b7e64"))
	var count:=roundi(span/.62)
	var unit:=span/count
	for j in count:
		var x:float=unit*(j+.5)
		box(Vector3(x,h+.03,depth*.5),Vector3(unit-.005,.11,depth+.09),Color("baaa91") if j%3 else Color("b5a687"))
	for row in floori(h/.237):
		var l:=0.
		while l<span-.005:
			var r:=minf(span,l+(unit*.5 if row%2 and l==0. else unit))
			var tone:=Color("a99c84").lightened(.023*((roundi(l/unit)*7+row*3)%5))
			box(Vector3((l+r)*.5,row*.237+.115,0.),Vector3(r-l-.008,.229,.052),tone)
			l=r
	stone.generate_normals()
	var wall:=MeshInstance3D.new()
	wall.mesh=stone.commit()
	wall.material_override=mat
	holder.get_node("/root/Quality").distance(wall,"scenery",0.,104.)
	frame.add_child(wall)
	stone.clear()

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
	var dressed:bool=frame.name in [&"Rear11040",&"Rear11043",&"Rear11047",&"Rear11064",&"Rear11066"]
	if dressed:bed=drop+.12
	for i in count:
		var a := .006 if i==0 else landing+(i-1)*run
		var b := landing+i*run
		var top := -.012-i*rise
		# A continuous walking surface independent of the bevelled stone joints.
		solid(body,Vector3(0.,(top-bed)*.5,(a+b)*.5),Vector3(half_width*2,bed+top,b-a))
		if dressed:
			# Carry the footing's stone palette through the riser and the
			# 7 cm nosing. Stagger the two joints on the landing.
			var shade:=Color("b3a994") if i%2==0 else Color("b5a792")
			var height:=bed+top-.072
			var core:=Vector3(0,top-.072-height*.5,(a+b)*.5)
			box(core,Vector3(half_width*2-.055,height,b-a-.009),Color("514531"))
			var course:=height/(count-i)
			for row in range(count-i):
				var y:=top-.072-(row+.5)*course
				for j in 2:
					var width:float=half_width+(.12 if (i+row+j)%2 else -.12)
					var x:float=(half_width-width*.5)*(-1 if j==0 else 1)
					var tint:=shade.darkened(.36 if (i+row+j)%3==0 else .32)
					box(Vector3(x,y,(a+b)*.5),Vector3(width-.018,course-.006,b-a-.003),tint)
			for j in (2 if i==0 else 1):
				var length:float=(b-a)/(2 if i==0 else 1)
				var split:float=.14 if (i+j)%2 else -.14
				var start:float=a+length*j
				slab(-half_width,split-.005,start,start+length-.003,top,shade.darkened(.26))
				slab(split+.005,half_width,start,start+length-.003,top,shade.darkened(.29))
			continue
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
