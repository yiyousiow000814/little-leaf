extends RefCounted
const SITE=preload("res://terrain/power/waste/site.gd")
var tubes:Array[Transform3D]=[]
var posts:={}
var body:StaticBody3D
var guarded:=0

func build(root:Node3D,lit:Material):
	body=StaticBody3D.new()
	body.name="Walk"
	root.add_child(body)
	body.collision_layer=8
	body.collision_mask=0
	for key in ["slab","road","dirt","grate","soil"]:
		var part:MeshInstance3D=root.get_node("yard_"+key)
		var shape:=CollisionShape3D.new()
		shape.shape=part.mesh.create_trimesh_shape()
		shape.shape.backface_collision=true
		shape.position=part.position
		body.add_child(shape)
	var walls:Array=JSON.parse_string(FileAccess.get_file_as_string(SITE.DIR+"walls.json"))
	for i in walls.size():
		var r:Array=walls[i]
		var a:=Vector3(r[0],r[5],r[1])
		var b:=Vector3(r[2],r[5],r[3])
		var high:bool=r[5]-r[4]>1.
		var crest:=1.11 if high else .42
		var floor_y:float=r[4]-.14
		var top:=a.y+crest
		barrier((a+b)*.5+Vector3.UP*((floor_y+top)*.5-a.y),Vector3(a.distance_to(b)+.03,top-floor_y,.34),-atan2(b.z-a.z,b.x-a.x))
		if not high:continue
		guarded+=1
		if i+1<walls.size():
			var next:Array=walls[i+1]
			if absf(next[0]-b.x)+absf(next[1]-b.z)<.03 and absf(next[5]-b.y)<.5:b.y=next[5]
		var spans:=ceili(a.distance_to(b)/2.1)
		for j in spans+1:
			var p:=a.lerp(b,float(j)/spans)
			if posts.has(p):continue
			posts[p]=true
			tube(p+Vector3.UP*.29,p+Vector3.UP*1.105,.036)
			tube(p+Vector3.UP*.39,p+Vector3.UP*.455,.055)
		for height in [.735,1.09]:
			tube(a+Vector3.UP*height,b+Vector3.UP*height,.031 if height>1. else .019)
	rails(root,lit)
	# Keep the walker out of the two lined treatment basins and the machine
	# envelopes. The seven parking bays, five unloading ramps and lane stay open.
	for a in [[137.,-38.,34.,20.,64.,67.89],[173.,-38.,34.,20.,64.,67.89]]:
		area(a)
	# One of the twelve skip pitches is deliberately empty.
	for n in [0,1,2,3,4,5,6,8,9,10,11]:area([121.+4.1*n,-66.55,2.67,6.4,68.35,70.33])
	for row in 5:
		var y:=71.71 if row in [0,1,3] else 70.59
		var stop:float=[211.,207.,211.,203.2,211.][row]
		area([187.37,-101.5+6.2*row,13.6,2.9,68.34,y])
		area([(197.2+stop)*.5,-101.5+6.2*row,stop-197.2,2.9,68.34,y])
	for x in [202.6,207.8,213.]:area([x,-49.,4.1,4.1,67.,71.8])
	for x in [32.,41.]:area([x,-125.,5.9,5.9,70.5,74.5])

func area(row:Array):
	barrier(SITE.point(row[0],(row[4]+row[5])*.5,row[1]),Vector3(row[2],row[5]-row[4],row[3]),-.3)

func barrier(p:Vector3,size:Vector3,yaw:float):
	var node:=CollisionShape3D.new()
	var box:=BoxShape3D.new()
	box.size=size
	node.position=p
	node.rotation.y=yaw
	node.shape=box
	body.add_child(node)

func tube(a:Vector3,b:Vector3,r:float):
	var up:=(b-a).normalized()
	var side:=up.cross(Vector3.FORWARD if absf(up.y)>.9 else Vector3.UP).normalized()
	tubes.append(Transform3D(Basis(side*r,b-a,side.cross(up)*r),(a+b)*.5))

func rails(root:Node3D,lit:Material):
	var pipe:=CylinderMesh.new()
	pipe.height=1.
	pipe.top_radius=1.
	pipe.bottom_radius=1.
	pipe.radial_segments=8
	pipe.rings=0
	var paths:=MultiMesh.new()
	paths.mesh=pipe
	paths.transform_format=MultiMesh.TRANSFORM_3D
	paths.instance_count=tubes.size()
	for i in tubes.size():paths.set_instance_transform(i,tubes[i])
	var n:=MultiMeshInstance3D.new()
	n.name="Guardrails"
	n.multimesh=paths
	n.material_override=lit
	root.add_child(n)
