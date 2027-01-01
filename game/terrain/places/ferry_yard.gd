extends Node3D
## #740 渡口村 11202. X runs toward the street, Z toward the parking bay.
const O = Vector3(10082.93,50.83,8557.39)
const OUT = Vector3(.9883,0,-.1522)
const SIDE = Vector3(.1522,0,.9883)
const GATE = Vector3(10086.58,50.80,8564.47)
const SPACE = Vector3(10083.80,50.83,8564.90)
const ORIGINAL = Vector3(-.74,0,.11)
const SHIFT = Vector3(-3.31,0,.50)
const FRAME = Basis(SIDE,Vector3.UP,-OUT)
var panel: Node3D
var slide := 0.
var world

static func park(parent,pose:Transform3D,registration:int):
	var car=parent.get_parent().fleet.mount(parent,"car_sen",pose,registration)
	var size=car.mesh.get_aabb().size
	# Cap at the surveyed 4.40 m including the plate standoffs.
	car.scale.z=minf(1.,4.38/size.z)
	var hull=BoxShape3D.new()
	hull.size=Vector3(size.x*.91,1.36,size.z-.06)
	var shape=CollisionShape3D.new()
	shape.shape=hull
	shape.position.y=.81
	var body=StaticBody3D.new()
	body.collision_layer=16
	body.collision_mask=0
	body.transform=Transform3D(pose.basis,SPACE)
	hull.size.z*=car.scale.z
	body.add_child(shape)
	parent.add_child(body)

static func mask():
	var outline=[]
	for corner in [Vector2(-11.,-6.),Vector2(3.8,-6.),Vector2(3.8,9.8),Vector2(-3.8,9.8),Vector2(-3.8,6.),Vector2(-11.,6.)]:
		var p=O+OUT*corner.x+SIDE*corner.y
		outline.append([p.x,p.z])
	return [11202,0,outline]

static func grade(world_ref, origin:Vector2i, image:Image):
	var tile=Rect2i(origin,Vector2i(769,769))
	if not tile.has_point(Vector2i(10083,8557)):return
	var dem=world_ref.dem
	for x in range(10068,10092):
		for z in range(8550,8572):
			var delta=Vector3(x,0,z)-O
			var u=delta.dot(OUT)
			var v=delta.dot(SIDE)
			var apron=Vector2(u,v).distance_to(Vector2(clampf(u,-11.6,3.55),clampf(v,-5.85,6.05)))
			var bay=Vector2(u,v).distance_to(Vector2(clampf(u,-3.25,3.45),clampf(v,5.6,9.4)))
			var weight=1.-smoothstep(.32,1.7,minf(apron,bay))
			if weight<=0.:continue
			var a=(x-3.)/6.
			var b=(z-3.)/6.
			var i=floori(a)
			var j=floori(b)
			var base=lerpf(lerpf(dem.get_pixel(i,j).r,dem.get_pixel(i+1,j).r,a-i),lerpf(dem.get_pixel(i,j+1).r,dem.get_pixel(i+1,j+1).r,a-i),b-j)
			var at=Vector2i(x,z)-origin
			var h=O.y-.055-.038*smoothstep(5.,6.,v)
			image.set_pixelv(at,Color(lerpf(image.get_pixelv(at).r,h-base,weight),0,0))

static func trim(key:int,geo:Array):
	if key==2897319:
		if geo[0].size()!=24832*36:return
		# Remove the old raised cobbles. Match the adjacent return strip to
		# the new flat bay, preserving the run beyond its boundary.
		var p=geo[0].to_vector3_array()
		for j in range(20070*3,min(20300*3,p.size())):
			var d=p[j]-O
			var x=d.dot(OUT)
			var z=d.dot(SIDE)
			if x< -3.4 or x>3.22 or z<5.65 or z>11.2:continue
			p[j].y=lerpf(O.y-.072,p[j].y,smoothstep(9.44,11.15,z))
		geo[0]=p.to_byte_array()
		for k in 3:
			var stride=48 if k==2 else 36
			geo[k]=geo[k].slice(0,8788*stride)+geo[k].slice(8854*stride)

func box(p:Vector3,size:Vector3,color:String,solid:=false,holder:Node3D=self):
	var mesh=BoxMesh.new()
	mesh.size=size
	var mat=StandardMaterial3D.new()
	mat.albedo_color=Color(color)
	mat.roughness=.91
	mesh.material=mat
	var instance=MeshInstance3D.new()
	instance.mesh=mesh
	instance.position=p
	holder.add_child(instance)
	if solid:collision(holder,p,size)

func collision(holder,p,size):
	var body=StaticBody3D.new()
	body.collision_layer=16
	body.collision_mask=0
	var shape=CollisionShape3D.new()
	shape.shape=BoxShape3D.new()
	shape.shape.size=size
	body.position=p
	body.add_child(shape)
	holder.add_child(body)

const PAVER="83765b"

func approach(edge:float,width:float,y:float):
	# A straight joint clear of the uneven sidewalk boundary. The rise
	# across the drive stops before the gate track and the parked tyres.
	var start=-.48
	var end=.62
	var high=.126
	var span=end-start
	# The pavement falls 49 mm along the frontage. Match its surveyed
	# elevation at the joint rather than leaving a step at the downhill end.
	var lip=SurfaceTool.new()
	lip.begin(Mesh.PRIMITIVE_TRIANGLES)
	var corners=PackedVector3Array()
	for x in [edge,edge+width]:
		var h=high+minf(0.,x+2.5)*.00435
		corners.append(Vector3(x,h,-1.20))
		corners.append(Vector3(x,high,start))
	for i in [0,2,1,1,2,3]:
		lip.add_vertex(corners[i])
	lip.generate_normals()
	var joint=MeshInstance3D.new()
	joint.mesh=lip.commit()
	add_child(joint)
	joint.create_trimesh_collision()
	joint.get_child(0).collision_layer=8
	joint.get_child(0).collision_mask=0
	var mid=Vector3(edge+width*.5,(high+y)*.5-.076,(start+end)*.5)
	var slope=Basis(Vector3.RIGHT,Vector3.UP,Vector3(0,(y-high)/span,1))
	var slab=BoxMesh.new()
	slab.size=Vector3(width,.15,span)
	var mat=StandardMaterial3D.new()
	mat.albedo_color=Color(PAVER)
	mat.roughness=.94
	slab.material=mat
	joint.material_override=mat
	var ramp=MeshInstance3D.new()
	ramp.mesh=slab
	ramp.transform=Transform3D(slope,mid)
	add_child(ramp)
	var body=StaticBody3D.new()
	body.collision_layer=8
	body.collision_mask=0
	var face=CollisionShape3D.new()
	var hull=ConvexPolygonShape3D.new()
	hull.points=Transform3D(slope,Vector3.ZERO)*slab.get_faces()
	face.shape=hull
	face.position=mid
	body.add_child(face)
	add_child(body)

func paving():
	# Two axes in gate space. The slab carries collision across tile joints.
	var holder=StaticBody3D.new()
	holder.collision_layer=8
	holder.collision_mask=0
	add_child(holder)
	for leg in 2:
		var edge=-1.72 if leg else -13.2
		var width=3.61 if leg else 11.48
		var length=5.24 if leg else 1.96
		var y=.03 if leg else .019
		approach(edge,width,y)
		var shape=CollisionShape3D.new()
		shape.shape=BoxShape3D.new()
		shape.shape.size=Vector3(width,.13,length)
		shape.position=Vector3(edge+width*.5,y-.065,length*.5+.62)
		holder.add_child(shape)
		var cols=6 if leg else 18
		var rows=8 if leg else 4
		var stones=MultiMesh.new()
		stones.transform_format=MultiMesh.TRANSFORM_3D
		stones.use_colors=true
		var slab=BoxMesh.new()
		slab.size=Vector3(width/cols-.004,.135,length/rows-.004)
		var material=StandardMaterial3D.new()
		material.vertex_color_use_as_albedo=true
		material.albedo_color=Color(PAVER)
		material.roughness=.94
		slab.material=material
		stones.mesh=slab
		stones.instance_count=cols*rows
		var tones=[.98,.965,1.,.995,.975]
		for i in rows:
			for j in cols:
				var p=Vector3(edge+(j+.5)*width/cols,y-.0675,(i+.5)*length/rows+.62)
				stones.set_instance_transform(i*cols+j,Transform3D(Basis.IDENTITY,p))
				stones.set_instance_color(i*cols+j,Color.WHITE.darkened(1.-tones[(i*11+j*19+i*j)%5]))
		var tiles=MultiMeshInstance3D.new()
		tiles.multimesh=stones
		add_child(tiles)
		box(Vector3(edge+width*.5,y-.085,length*.5+.62),Vector3(width,.14,length),"847968")

func mount(parent):
	world=parent.get_parent().get_parent()
	name="Ferry11202"
	transform=Transform3D(FRAME,GATE)
	parent.add_child(self)
	paving()
	var doc=GLTFDocument.new()
	var state=GLTFState.new()
	var err=doc.append_from_buffer(FileAccess.get_file_as_bytes("res://terrain/places/ferry_gate.bin"),"",state)
	if err!=OK:
		push_error("Cannot load ferry gate")
		set_process(false)
		return
	var model=doc.generate_scene(state)
	panel=Node3D.new()
	add_child(panel)
	# The reference is a double gate. Join the timber leaves on one roller
	# carriage and retain the two stone piers at the surveyed opening.
	for part in model.get_children():
		if not part is MeshInstance3D:continue
		if part.name.begins_with("post"):
			# Keep the supplied GLB core and all its dressed stones. Compress
			# only the random relief beyond the 145 mm face of each post.
			var shell=ArrayMesh.new()
			var arrays=part.mesh.surface_get_arrays(0)
			var pts:PackedVector3Array=arrays[Mesh.ARRAY_VERTEX]
			for i in pts.size():
				var center=signf(pts[i].x)*1.75
				var dx=pts[i].x-center
				pts[i].x=center+signf(dx)*minf(absf(dx),.161)
				pts[i].z=clampf(pts[i].z,-.161,.161)
			arrays[Mesh.ARRAY_VERTEX]=pts
			shell.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
			part.mesh=shell
			var face=StandardMaterial3D.new()
			face.albedo_color=Color("8d7d62")
			face.roughness=.95
			part.material_override=face
			part.owner=null
			part.reparent(self,false)
			part.position.y-=.11
			continue
		part.owner=null
		part.reparent(panel,false)
		var finish=StandardMaterial3D.new()
		finish.albedo_color=Color("7a5636" if "wood" in part.name else "4c4a46")
		finish.roughness=.82
		part.material_override=finish
		part.position.y-=.12
		part.scale.x=1.01
	model.free()
	for sign_x in [-1.,1.]:
		collision(self,Vector3(sign_x*1.75,.72,0),Vector3(.333,1.44,.333))
		box(Vector3(sign_x*1.75,1.512,0),Vector3(.37,.089,.37),"968467")
	box(Vector3(0,.126,0),Vector3(3.26,.087,.08),"48433b",false,panel)
	collision(panel,Vector3(0,.63,0),Vector3(3.17,1.18,.098))
	box(Vector3(1.58,.076,.28),Vector3(6.5,.04,.09),"635a49")
	# Seal the joint between the lowered door leaf and the old header.
	box(Vector3(-7.55,2.185,2.49),Vector3(1.08,.088,.24),"513829")
	set_process(true)

func _process(dt):
	if not is_instance_valid(world) or not world.cam or not panel:return
	var here=to_local(world.cam.global_position)
	if not world.manual and world.walk:here=to_local(world.walk.foot)
	var want=absf(here.x)<2.18 and absf(here.z)<2.45 and absf(here.y)<3.1
	if here.x>=1.5 and here.x<5.1 and absf(here.z-.28)<.6:return
	slide=move_toward(slide,1. if want else 0.,dt*.72)
	panel.position=Vector3(3.26*smoothstep(0.,1.,slide),0,.28)
