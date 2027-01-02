extends RefCounted
## The 124 source triangles keep their original colours, footprint and angle.
## Plane 0 is whole. Plane 1 splits across X, 2 across Z. A split has
## cantilever beams ending at the gap and no obstructions in the bay.
const TABLE := "res://terrain/power/solar/carports.json"
const COLUMNS := [0,12,36,48]
const EAVE := 3.0795
static var profiles := {}

static func place(page: Node3D, model: ArrayMesh, points: Array):
	if profiles.is_empty():
		profiles=JSON.parse_string(FileAccess.get_file_as_string(TABLE))
	var src:=model.surface_get_arrays(0)
	var vertices:PackedVector3Array=src[Mesh.ARRAY_VERTEX]
	var paint:PackedColorArray=src[Mesh.ARRAY_COLOR]
	assert(vertices.size()==124*3)
	var out:=SurfaceTool.new()
	out.begin(Mesh.PRIMITIVE_TRIANGLES)
	var anchor:=Vector3(points[0][0],points[0][1],points[0][2])
	var body:=StaticBody3D.new()
	body.collision_layer=8
	body.collision_mask=0
	for p in points:
		var ref: Array=profiles["%d_%d"%[roundi(p[0]*100.),roundi(p[2]*100.)]]
		var pose:=Transform3D(Basis(Vector3.UP,-p[3]),Vector3(p[0],p[1],p[2])-anchor)
		_bay(out,body,pose,ref,vertices,paint)
	var part:=MeshInstance3D.new()
	part.name="SteppedSolar"
	part.mesh=out.commit()
	part.material_override=model.surface_get_material(0)
	part.position=anchor
	part.add_child(body)
	page.add_child(part)

static func _emit(out:SurfaceTool,pose:Transform3D,points:PackedVector3Array,c:Color):
	out.set_color(c)
	for i in range(0,points.size(),3):
		var a:=points[i]
		var b:=points[i+1]
		var d:=points[i+2]
		out.set_normal(pose.basis*((d-a).cross(b-a).normalized()))
		out.add_vertex(pose*a)
		out.add_vertex(pose*b)
		out.add_vertex(pose*d)

static func _solid(body:StaticBody3D,pose:Transform3D,center:Vector3,size:Vector3):
	var box:=BoxShape3D.new()
	box.size=size
	var id:=body.create_shape_owner(body)
	body.shape_owner_set_transform(id,pose.translated_local(center))
	body.shape_owner_add_shape(id,box)

static func _bay(out:SurfaceTool,body:StaticBody3D,pose:Transform3D,r:Array,v:PackedVector3Array,c:PackedColorArray):
	var split:=int(r[0])
	var dim:=0 if split==1 else 2
	var radius:=2.14 if split==1 else 2.477
	for j in 4:
		var start:int=COLUMNS[j]*3
		var post:=v.slice(start,start+36)
		var h:float=r[5+int(post[0][dim]>0.)]+.136
		var foot:float=r[j+1]
		for i in post.size():
			post[i].y=foot if post[i].y<0. else h
		_emit(out,pose,post,c[start])
		_solid(body,pose,Vector3(-1.992 if j%2==0 else 1.992,(h+foot)*.5,-2.329 if j<2 else 2.329),Vector3(.122,h-foot,.126))
	for idx in (2 if split else 1):
		var sign_f:=1. if idx else -1.
		var soffit:float=r[5+idx]
		var edge:=sign_f*(radius+.15)*.5
		var fraction:=(radius-.15)/(2.*radius)
		for tri in [24,60,72]:
			if split==2 and (tri==24 and idx==1 or tri==60 and idx==0):continue
			var beam:=v.slice(tri*3,tri*3+36)
			for i in beam.size():
				if split==1 or split==2 and tri==72:beam[i][dim]=edge+beam[i][dim]*fraction
				beam[i].y+=soffit-EAVE
				if tri!=72 and beam[i].y>soffit+.05:beam[i].y+=.007
			_emit(out,pose,beam,c[tri*3])
		if split==2:
			# The side brackets extend from each pair of corner posts to
			# the centre joint. They stay above the original clear envelope.
			for x in [-1.992,1.992]:
				var arm:=v.slice(72,108)
				for i in arm.size():
					var old:=arm[i]
					arm[i]=Vector3(x-(old.z+2.329),old.y-EAVE+soffit+.007,sign_f*1.2125+old.x*2.125/4.28)
				_emit(out,pose,arm,c[72])
		for cell in 20:
			var at:=252+cell*6
			var module:=v.slice(at,at+6)
			if split:
				var seam:=-.422 if split==1 else 0.
				var first:=cell%5<2 if split==1 else cell<10
				if first!=(idx==0):continue
				var low:=-radius if first else seam
				var high:=seam if first else radius
				for i in 6:
					module[i][dim]=edge+(module[i][dim]-(low+high)*.5)*(radius-.15)/(high-low)
			for i in 6:module[i].y+=soffit-EAVE
			_emit(out,pose,module,c[at])
		var bounds:=Vector3(4.28,.33,4.954)
		var center:=Vector3(0,soffit+.165,0)
		if split:
			bounds[dim]=radius-.15
			center[dim]=edge
		_solid(body,pose,center,bounds)

static var terraces:Dictionary={}
static func level(key:String,data:Dictionary,page:Node3D=null):
	if terraces.is_empty():
		terraces=JSON.parse_string(FileAccess.get_file_as_string("res://terrain/power/solar/parking_rows.json"))
	if not terraces.has(key):return
	var selected:=[]
	for row in terraces[key]:
		for point in data.get(row[0],[]):
			if absf(point[0]-row[1])>.002 or absf(point[2]-row[2])>.002:continue
			point[1]=row[3]
			if point.size()>6:
				point[5]=row[4]
				point[6]=row[5]
			if page and row[0]=="bayg":selected.append(point)
			break
	if not selected.is_empty():
		preload("res://terrain/power/solar/apron.gd").new().build(page,selected)
		for place in selected:data.bayg.erase(place)
		if data.bayg.is_empty():data.erase("bayg")

static func solid_town(group:StaticBody3D,pose:Transform3D,r:Array):
	var split:=int(r[0])
	var dim:=0 if split==1 else 2
	var radius:=2.14 if split==1 else 2.477
	for j in 4:
		var axis:=Vector3(-1.992 if j%2==0 else 1.992,0.,-2.329 if j<2 else 2.329)
		var h:float=r[5+int(axis[dim]>0.)]+.136
		var foot:float=r[j+1]
		axis.y=(h+foot)*.5
		_solid(group,pose,axis,Vector3(.122,h-foot,.126))
	for j in (2 if split else 1):
		var bounds:=Vector3(4.28,.33,4.954)
		var center:=Vector3(0,r[5+j]+.165,0)
		if split:
			bounds[dim]=radius-.15
			center[dim]=(1. if j else -1.)*(radius+.15)*.5
		_solid(group,pose,center,bounds)

static func align_lamps(rows:Dictionary):
	if terraces.is_empty():
		terraces=JSON.parse_string(FileAccess.get_file_as_string("res://terrain/power/solar/parking_rows.json"))
	for lamp in rows.old:
		if int(lamp[10]) not in [13647,13648,13915]:continue
		for row in terraces["13_43" if int(lamp[10])!=13915 else "55_21"]:
			if row[0]!="lamp" or absf(row[1]-lamp[0])>.002 or absf(row[2]-lamp[2])>.002:continue
			lamp[8]+=row[3]-lamp[1]
			lamp[1]=row[3]
			break
