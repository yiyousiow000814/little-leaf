extends RefCounted
## #740 f26bba94, Map answers 35-37. Keep the raw town packets and their
## stable offsets. The five regular courts have an existing bearing surface.
## East, south, facing, scale, model, finished Y, local rise x / z, local shift x / z.
const BAYS := [
	[14452.28,2925.60,.518,1.,"car_v",576.43756,-.019154,-.005531,-.068,-.236],
	[14460.56,2918.05,-2.521,1.,"car_v",581.66505,-.010818,-.016844,.12,-.235],
	[2167.55,6287.02,-.745,1.,"car_v",88.60833,-.004164,.019557,.30,.18],
	[6632.31,1159.04,-1.175,1.,"car_v",18.96,-.008,.018,.35,.29],
	[6644.9,14430.,-1.75,1.,"car2",9.50,-.014,0.,.271,.401],
	[14292.94,7261.10,2.66,.95,"car_v",88.84,-.040,-.008,0.,0.],
	[23787.63,13037.57,-.27,1.,"van",6.03164,.001539,.019932,1.29,.18],
	[23554.83,13117.19,-.27,1.,"van",6.48175,-.00860,-.018045,-.825,0.]
]
const HULL := {"car_v":Vector3(3.77,1.84,1.78),"car2":Vector3(5.07,2.16,2.38),"van":Vector3(7.4,3.14,3.)}
var live := {}

# Tile D8 already owns a copy over the two half-driveways. Suppress this one
# transform on every load, including after changing the view distance.
static func retire(data:Dictionary):
	for row in data.get("car2",[]):
		if absf(row[0]-6644.9)<.005 and absf(row[2]-14430.)<.005:
			data.car2.erase(row)
			if data.car2.is_empty():data.erase("car2")
			return

static func patch(source:String,offset:int,geometry:Array):
	if source=="town/snowgate/fixtures00.bin" and offset==234630:
		# Driveway and the two approach openings at 12026 and 12027.
		# Retain the posts either side, and the entire retaining wall.
		if geometry[0].size()!=2184*36:
			push_error("Check snowgate driveway rail packet")
			return
		for c in 3:
			var stride:=48 if c==2 else 36
			var raw:PackedByteArray=geometry[c]
			geometry[c]=raw.slice(84*stride,525*stride)+raw.slice(756*stride,1386*stride)+raw.slice(1554*stride)
	elif source=="town/oasis/earth00.bin" and offset==564237:
		# Bed the steep old fragment beneath the new court. Keep the street
		# tie-in and every adjoining pavement vertex outside the apron.
		var verts:PackedVector3Array=geometry[0].to_vector3_array()
		var inv:=frame(BAYS[5]).affine_inverse()
		for j in verts.size():
			var pt:=inv*verts[j]
			if pt.x< -2.67 or pt.x>2.30 or pt.z< -2.71 or pt.z>1.225:continue
			verts[j].y=minf(verts[j].y,88.78-.04*pt.x-.008*pt.z)
		geometry[0]=verts.to_byte_array()

static func frame(r:Array)->Transform3D:
	return Transform3D(Basis(Vector3.UP,-r[2]),Vector3(r[0],r[5],r[1]))

func focus(places:Node3D,eye:Vector3):
	var stream:=places.get_node_or_null("../crossings")
	if not stream:return
	for i in BAYS.size():
		var r:Array=BAYS[i]
		var center:=frame(r)
		var near:=center.origin.distance_to(eye)
		if live.has(i):
			if near>395.*places.scenery_scale:
				live[i].queue_free()
				live.erase(i)
			continue
		if near>365.*places.scenery_scale:continue
		var holder:=Node3D.new()
		holder.name="Court%d"%i
		places.add_child(holder)
		live[i]=holder
		holder.transform=center
		if i==3:
			mount(holder,places.materials[0],i)
			continue
		var car:=MeshInstance3D.new()
		car.name="Parked"
		car.mesh=stream.model(r[4])
		var normal:=Vector3(-r[6],1.,-r[7]).normalized()
		car.transform=Transform3D(Basis(Quaternion(Vector3.UP,normal)).scaled(Vector3.ONE*r[3]),
			Vector3(r[8],r[8]*r[6]+r[9]*r[7],r[9]))
		holder.add_child(car)
		var solid:=BoxShape3D.new()
		solid.size=HULL[r[4]]*r[3]
		var body:=StaticBody3D.new()
		var shape:=CollisionShape3D.new()
		body.collision_layer=16
		body.collision_mask=0
		shape.shape=solid
		body.transform=car.transform.orthonormalized().translated_local(Vector3.UP*(solid.size.y*.50+.018))
		holder.add_child(body)
		body.add_child(shape)
		if i in [4,5]:mount(holder,places.materials[0],i)

func mount(parent:Node3D,material:Material,id:int):
	var tool:=SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	if id==3:
		snow(tool)
	elif id==4:
		# The existing apron ends midway through the space. Return the
		# bearing plane to its upland edge, with a shallow seaward fall.
		block(tool,-2.7,2.94,-1.02,1.715,-1.94,.0,-.014,0.,Color("c8ac83"))
		block(tool,-3.20,-2.70,-1.02,1.715,-.42,.0378,.132,0.,Color("bda17e"),-2.70)
		block(tool,-2.69,2.96,1.715,1.79,-1.94,.062,-.014,0.,Color("a78b69"))
		block(tool,2.94,3.04,-1.02,1.715,-1.94,.047,-.014,0.,Color("ac906c"))
		# Exposed end of the fill, immediately above the sand. The existing
		# side fence meets the flat court at the town boundary.
		for x in [.09,1.51,2.985]:
			block(tool,x-.047,x+.047,1.715,1.81,-.01,1.06,0.,0.,Color("896345"))
		for z in [-.76,.51]:
			block(tool,2.95,3.04,z-.045,z+.045,-.03,1.06,0.,0.,Color("896345"))
		for y in [.45,.95]:
			block(tool,2.964,3.025,-.76,1.755,y,y+.08,0.,0.,Color("aa835a"))
			block(tool,.09,2.98,1.728,1.791,y,y+.08,0.,0.,Color("aa835a"))
	else:
		block(tool,-2.57,2.09,-2.51,1.20,-.54,0.,-.04,-.008,Color("c7ac89"))
		block(tool,2.09,2.86,-2.51,1.20,-.54,-.0836,-.111,-.008,Color("c5a782"),2.09)
		block(tool,-2.65,-2.51,-2.515,1.205,-.40,.847,0.,0.,Color("ad8763"))
		block(tool,-2.68,-2.49,-2.54,1.23,.847,.894,0.,0.,Color("c39e75"))
	tool.generate_normals()
	var mesh:=tool.commit()
	var surface:=MeshInstance3D.new()
	surface.name="Bearing"
	surface.mesh=mesh
	surface.material_override=material
	parent.add_child(surface)
	var body:=StaticBody3D.new()
	body.collision_layer=8
	body.collision_mask=0
	var hull:=mesh.create_trimesh_shape()
	hull.backface_collision=true
	var shape:=CollisionShape3D.new()
	shape.shape=hull
	body.add_child(shape)
	surface.add_child(body)

# Solid masonry, bottom closed against the terrain, sloped wearing surface.
static func block(t:SurfaceTool,x:float,u:float,z:float,v:float,bottom:float,h:float,
		dx:float,dz:float,tint:Color,start:=0.,join:=false):
	var p:=PackedVector3Array()
	for side in [false,true]:
		for a in [Vector2(x,z),Vector2(u,z),Vector2(u,v),Vector2(x,v)]:
			var top:float=h+(a.x-start)*dx+a.y*dz
			if join and a.x==u:top=-.008*u+.018*a.y
			p.append(Vector3(a.x,top if side else bottom,a.y))
	for face in [[4,5,6,7],[0,4,7,3],[1,2,6,5],[0,1,5,4],[3,7,6,2],[0,3,2,1]]:
		t.set_color(tint if face[0]==4 else tint.darkened(.12))
		for j in [0,1,2,0,2,3]:t.add_vertex(p[face[j]])

static func snow(t:SurfaceTool):
	var stone:=Color("9e9790")
	var cap:=Color("cfbfa4")
	var wood:=Color("80533d")
	# The raised street in the current world sits at 18.97 rather than 18.30.
	block(t,-1.60,2.52,-1.23,2.07,-3.79,-.09,0.,0.,stone)
	block(t,-.93,2.52,-1.23,2.07,-.09,0.,-.008,.018,cap)
	block(t,-1.88,-1.57,-1.23,2.07,-.09,.032,0.,.072,cap)
	block(t,-1.57,-.93,-1.23,2.07,-.09,.032,0.,.072,cap,0.,true)
	# Two ten-riser flights along the courtyard. A full landing joins them.
	for i in 10:
		var x:float=-1.35+i*.27
		var tone:=stone.lightened(.13+.04*(i%3))
		block(t,x,x+.27,-2.24,-1.23,-3.71,-.166*i,0.,0.,tone)
		block(t,x,x+.27,-3.25,-2.24,-3.71,-.166*(20-i),0.,0.,tone)
	block(t,1.35,2.45,-3.25,-1.23,-3.72,-1.66,0.,0.,cap)
	for run in [[-1.53,2.43,2.00],[.03,2.43,-1.20]]:
		var n:=ceili((run[1]-run[0])/1.75)
		for j in n+1:
			var x:float=lerpf(run[0],run[1],float(j)/n)
			block(t,x-.045,x+.045,run[2]-.045,run[2]+.045,-.06,1.12,0.,0.,wood)
		for y in [.47,1.02]:
			block(t,run[0],run[1],run[2]-.032,run[2]+.032,y,y+.083,0.,0.,wood)
	for y in [.47,1.02]:
		block(t,2.396,2.464,-1.2,2.,y,y+.083,0.,0.,wood)
	for j in 5:
		var x:float=-1.305+j*.6525
		block(t,x-.036,x+.036,-2.258,-2.193,-.20-.415*j,.92-.415*j,0.,0.,wood)
	# Inclined handrail follows the inner stringer.
	beam(t,Vector3(-1.305,.88,-2.225),Vector3(1.305,-.78,-2.225),wood)

static func beam(t:SurfaceTool,a:Vector3,b:Vector3,tint:Color):
	var axis:=(b-a).normalized()
	var stem:=axis.cross(Vector3.BACK)*.042
	for i in 4:
		var u:Vector3=stem.rotated(axis,i*PI*.5)
		var v:Vector3=stem.rotated(axis,(i+1)*PI*.5)
		t.set_color(tint)
		for p in [a+u,b+u,b+v,a+u,b+v,a+v]:t.add_vertex(p)
