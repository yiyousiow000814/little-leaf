extends RefCounted
## Relief islands. Sources and grade corrections in tools/country/rescue36.py.
const DIR:="res://terrain/trainbridges/"
const STONE=preload("res://terrain/trainbridges/rescue.gdshader")
static var sites:Array=[]
var active:Dictionary={}
var material:=ShaderMaterial.new()

static func read():
	if sites.is_empty():
		sites=JSON.parse_string(FileAccess.get_file_as_string(DIR+"rescue.json"))
	return sites

static func align_lamps(rows:Dictionary):
	for row in rows.old:
		if row[10]<13965 or row[10]>13999:continue
		var y=fixture(row)
		if y==null:continue
		row[8]+=y-row[1]
		row[1]=y

static func fixture(row:Array):
	var p:=Vector2(row[0],row[2])
	for site in read():
		for f in site[7]:
			if p.distance_to(Vector2(f[0],f[1]))<.08:return f[2]
	return null

static func equipment(data:Dictionary):
	for row in data.get("sospole",[])+data.get("lamp",[]):
		if row[0]<19600 or row[0]>20800:continue
		var y=fixture(row)
		if y!=null:row[1]=y

# These four canopies have a continuous windscreen across the rescue stair.
# Split the original closed panel into two closed returns, retaining the posts.
static func passage(key:String,site:Array,surface:Array):
	var first=120 if key=="13449" else 36
	var v:PackedVector3Array=surface[Mesh.ARRAY_VERTEX]
	var anchor:=v[first]
	var axis:Vector3=(v[first+18]-anchor).normalized()
	var u:float=site[5][0]
	var j:int=site[3].bsearch(u)
	var a:Array=site[1][j-1]
	var b:Array=site[1][j]
	var t:float=(u-site[3][j-1])/(site[3][j]-site[3][j-1])
	var n:Array=site[2][j]
	var target:=Vector3(lerpf(a[0],b[0],t)+n[0]*3.12,0.,lerpf(a[1],b[1],t)+n[1]*3.12)
	var split:float=(target-anchor).dot(axis)
	if absf(axis.y)>.001 or split<1. or anchor.distance_to(v[first+18])<split+1.:
		push_error("Review shelter "+key+" windscreen")
		return
	for attr in [Mesh.ARRAY_NORMAL,Mesh.ARRAY_COLOR]:
		var source=surface[attr]
		source.append_array(source.slice(first,first+36))
		surface[attr]=source
	for i in range(first,first+36):
		var p:=v[i]
		var x:float=(p-anchor).dot(axis)
		if p.y<anchor.y+.01:p.y-=.40
		v.append(p+axis*maxf(split+.80-x,0.))
		v[i]=p+axis*minf(split-.80-x,0.)
	# Timber trims project beyond the 140 mm panel on both faces, with
	# side jambs but no threshold across the boarding route.
	var width:=Vector3(-axis.z,0.,axis.x)
	if width.dot(v[first+24]-v[first+18])<0.:width=-width
	var middle:=anchor+width*.07+axis*split
	var frame:=Basis(axis,Vector3.UP,width)
	var normal:PackedVector3Array=surface[Mesh.ARRAY_NORMAL]
	var paint:PackedColorArray=surface[Mesh.ARRAY_COLOR]
	for k in [-1,1,0]:
		var box:=BoxMesh.new()
		box.size=Vector3(.055,2.655,.18) if k else Vector3(1.49,.073,.181)
		var center:Vector3=middle+axis*(.7725*k)+Vector3.UP*(1.0725 if k else 2.3635)
		var faces:=box.get_mesh_arrays()
		for idx in faces[Mesh.ARRAY_INDEX]:
			v.append(center+frame*faces[Mesh.ARRAY_VERTEX][idx])
			normal.append(frame*faces[Mesh.ARRAY_NORMAL][idx])
			paint.append(Color("51615d"))
	surface[Mesh.ARRAY_NORMAL]=normal
	surface[Mesh.ARRAY_COLOR]=paint
	surface[Mesh.ARRAY_VERTEX]=v

static func canopy(key:String,models:Array):
	if int(key)<13425 or int(key)>13450:return
	for site in read():
		if site[6].has(key):
			var heights:Array=site[6][key]
			if key in ["13426","13431","13437","13449"]:passage(key,site,models[0][0][1])
			for part in models[0]:
				var v:PackedVector3Array=part[1][Mesh.ARRAY_VERTEX]
				for i in v.size():
					v[i].y+=heights[1]-heights[0]
				part[1][Mesh.ARRAY_VERTEX]=v
			return

func prepare(world):
	material.shader=STONE
	var corrections=JSON.parse_string(FileAccess.get_file_as_string(DIR+"refuge53.json"))
	for q in corrections:
		var x:=int(q[0])-3
		var z:=int(q[1])-3
		var page:="%d_%d.bin"%[x/768,z/768]
		if not world.foundations.has(page):world.foundations[page]=PackedByteArray()
		var pair:=PackedByteArray()
		pair.resize(8)
		pair.encode_u32(0,x%768+769*(z%768))
		pair.encode_float(4,q[2])
		world.foundations[page].append_array(pair)

func make(site:Array):
	var record:Array=site[4]
	var file:=FileAccess.open(DIR+"rescue.bin",FileAccess.READ)
	file.seek(record[0])
	var raw:=file.get_buffer(record[1]).decompress(record[2],FileAccess.COMPRESSION_DEFLATE).to_float32_array()
	var v:=PackedVector3Array()
	var uv:=PackedVector2Array()
	var kind:=PackedVector2Array()
	for i in range(0,raw.size(),6):
		v.append(Vector3(raw[i],raw[i+1],raw[i+2]))
		uv.append(Vector2(raw[i+3],raw[i+4]))
		kind.append(Vector2(raw[i+5],0.))
	var arrays:=[]
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX]=v
	arrays[Mesh.ARRAY_TEX_UV]=uv
	arrays[Mesh.ARRAY_TEX_UV2]=kind
	var shape:=ArrayMesh.new()
	shape.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
	var node:=MeshInstance3D.new()
	node.mesh=shape
	node.material_override=material
	node.name="Refuge%d"%int(site[0])
	var fixture_body:=StaticBody3D.new()
	fixture_body.collision_layer=8
	fixture_body.collision_mask=0
	var deck:=CollisionShape3D.new()
	deck.shape=shape.create_trimesh_shape()
	deck.shape.backface_collision=true
	fixture_body.add_child(deck)
	node.add_child(fixture_body)
	return node

func stream(bridge:Node3D,eye:Vector3,reach:float):
	for site in read():
		var id:=int(site[0])
		var mid:Array=site[1][site[1].size()/2]
		var d:=eye.distance_to(Vector3(mid[0],mid[2],mid[1]))
		if active.has(id):
			if d>reach+160.:
				active[id].queue_free()
				active.erase(id)
		elif d<reach+95.:
			active[id]=make(site)
			bridge.add_child(active[id])

func floor_near(foot:Vector3):
	for node in active.values():
		var bounds:AABB=node.get_aabb()
		if not Rect2(Vector2(bounds.position.x,bounds.position.z),Vector2(bounds.size.x,bounds.size.z)).has_point(Vector2(foot.x,foot.z)):continue
		var data:Array=node.mesh.surface_get_arrays(0)
		var v:PackedVector3Array=data[Mesh.ARRAY_VERTEX]
		var kind:PackedVector2Array=data[Mesh.ARRAY_TEX_UV2]
		for i in range(0,v.size(),3):
			if kind[i].x!=1. and kind[i].x!=4.:continue
			var p=Geometry3D.ray_intersects_triangle(Vector3(foot.x,bounds.end.y+1.,foot.z),Vector3.DOWN,v[i],v[i+1],v[i+2])
			if p!=null:return p.y
	return null
