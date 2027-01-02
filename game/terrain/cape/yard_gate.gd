extends Node3D
# Gate 12187 faces the house. Local +Z points into the garden.
const Court=preload("res://terrain/cape/forecourt.gd")
var wings: Array[Node3D]=[]
var amount:=0.
var wait:=0.

static func mount(page:Node3D,data:Dictionary,source:Mesh):
	if not data.has("bgate"):return
	for old in data.bgate:
		if absf(old[0]-4245.9)>.005 or absf(old[2]-11642.19)>.005:continue
		var gate=new()
		gate.name="CapeYard12187"
		page.add_child(gate)
		gate.rotation.y=-1.33059
		gate.position=Vector3(4243.67379,10.03,11642.737129)+gate.basis*Vector3(1.2,0.,-2.292)
		gate.build(source)
		data.bgate.erase(old)
		if data.bgate.is_empty():data.erase("bgate")
		return

func obstacle(parent:Node3D,p:Vector3,size:Vector3,wall:=false):
	var body:=StaticBody3D.new()
	body.collision_layer=16 if wall else 8
	body.collision_mask=0
	var proxy:=CollisionShape3D.new()
	var shape:=BoxShape3D.new()
	shape.size=size
	proxy.shape=shape
	proxy.position=p
	body.add_child(proxy)
	parent.add_child(body)

func build(source:Mesh):
	# Only the four existing approaches on this page. Copy the rendered
	# walking triangles, whose heights differ from the bare terrain.
	var floors:=StaticBody3D.new()
	floors.collision_layer=8
	floors.collision_mask=0
	var volume:=ConcavePolygonShape3D.new()
	volume.set_faces(FileAccess.get_file_as_bytes("res://terrain/cape/footings.bin").to_vector3_array())
	volume.backface_collision=true
	var hull:=CollisionShape3D.new()
	hull.shape=volume
	floors.add_child(hull)
	get_parent().add_child(floors)
	var surface=source.surface_get_arrays(0)
	assert(surface[0].size()==288)
	for side in [-1,1]:
		var start:int=144 if side>0 else 0
		var post:=Vector3(side*.68,0.,0.)
		obstacle(self,post+Vector3.UP*.57,Vector3(.128,1.26,.128),true)
		var hinge:=Node3D.new()
		add_child(hinge)
		wings.append(hinge)
		hinge.position=post+Vector3(-side*.078,0.,.075)
		for h in [.28,.736]:
			var lug:=Court.box(self,post+Vector3(-side*.048,h,.065),Vector3(.095,.06,.05),"59483a")
			var pin:=CylinderMesh.new()
			pin.top_radius=.016
			pin.bottom_radius=.016
			pin.height=.13
			pin.radial_segments=10
			pin.material=lug.mesh.material
			var axis:=MeshInstance3D.new()
			axis.mesh=pin
			axis.position=hinge.position+Vector3.UP*h
			add_child(axis)
		# Retain both surveyed posts and rails. Trim the cross braces at
		# the seam and pivot just inside the rear plane of the posts.
		for piece in 2:
			var lo:=start+36*piece
			var hi:=start+(36 if piece==0 else 144)
			var a=[]
			a.resize(Mesh.ARRAY_MAX)
			for k in [Mesh.ARRAY_VERTEX,Mesh.ARRAY_NORMAL,Mesh.ARRAY_COLOR]:a[k]=surface[k].slice(lo,hi)
			var v:PackedVector3Array=a[0]
			for j in v.size():
				v[j]*=.8
				if piece==1:
					var along:=clampf(.68-v[j].x*side,0.,.68)
					v[j].x=-side*along*(.595/.68)
			a[0]=v
			var mesh:=ArrayMesh.new()
			mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a)
			mesh.surface_set_material(0,source.surface_get_material(0))
			var part:=MeshInstance3D.new()
			part.mesh=mesh
			if piece==0:add_child(part)
			else:hinge.add_child(part)
		obstacle(hinge,Vector3(-side*.298,.49,0.),Vector3(.594,.601,.092),true)
	# A 930 mm drop behind the street. Descend into a turning landing
	# rather than walking through the wall or crossing the open wings.
	for j in 6:
		var depth:=.39 if j==0 else .29
		var z:float=-.298+depth*.5 if j==0 else .092+(j-.5)*depth
		var h:=.155*j
		var p:=Vector3(0.,-h-.271,z)
		var size:=Vector3(1.48,.542,depth)
		Court.box(self,p,size-Vector3(0.,0.,.002),"b9b0a3" if j%2==0 else "b7aea1")
		obstacle(self,p,size)
	var foot:=Vector3(-.638,-1.09,1.882)
	var slab:=Vector3(2.756,.32,.68)
	Court.box(self,foot,slab,"b9b0a3")
	obstacle(self,foot,slab)

func _process(dt):
	var camera=get_viewport().get_camera_3d()
	if camera:advance(to_local(camera.global_position),dt)

func advance(local:Vector3,dt:float):
	var approach:=absf(local.x)<1.78 and absf(local.z)<2.8 and local.y>-.25 and local.y<2.9
	wait=.72 if approach else maxf(0.,wait-dt)
	var next:=move_toward(amount,1. if wait>0. else 0.,dt/(.62 if approach else .86))
	if amount==next:return
	amount=next
	var a:=smoothstep(0.,1.,amount)*PI*.5
	wings[0].rotation.y=-a
	wings[1].rotation.y=a
