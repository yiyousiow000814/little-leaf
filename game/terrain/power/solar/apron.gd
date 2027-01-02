extends RefCounted
## Low-profile paved aprons for the two surveyed solar car parks.
## Work in each row's own metre basis. A shared stripe spans the stagger
## between two adjoining bays. The stock meshes overlap ~7 cm there.
const COAT=preload("res://terrain/power/solar/apron.gdshader")
const FINISH:=.038
const PAINT:=.046
const HALF:=.045
const END:=3.040
const WIDTH:=2.190

var mesh:=SurfaceTool.new()
var pivot:=Vector3.ZERO
var slope:=Vector2.ZERO
var along:=Vector2.RIGHT
var across:=Vector2.DOWN

func _point(p:Vector2,height:float,edge:float,paint:float):
	var v:=along*p.x+across*p.y
	mesh.set_uv(Vector2(edge,paint))
	mesh.add_vertex(Vector3(v.x,slope.dot(v)+height,v.y))

func _rim(poly:PackedVector2Array):
	var ids:=Geometry2D.triangulate_polygon(poly)
	for i in ids:
		_point(poly[i],FINISH,0.,0.)
	# The shoulder descends to 2 cm below grade. No disconnected edge strip.
	var skirt:=PackedVector2Array()
	var flip:=-1. if Geometry2D.is_polygon_clockwise(poly) else 1.
	for i in poly.size():
		var v:=poly[i]
		var a:=(v-poly[i-1]).normalized()
		var b:=(poly[(i+1)%poly.size()]-v).normalized()
		var bisector:=(a+b).normalized()
		skirt.append(v+Vector2(bisector.y,-bisector.x)*.18*flip)
	for i in poly.size():
		_point(poly[i-1],FINISH,0.,0.)
		_point(skirt[i-1],-.02,1.,0.)
		_point(skirt[i],-.02,1.,0.)
		_point(poly[i-1],FINISH,0.,0.)
		_point(skirt[i],-.02,1.,0.)
		_point(poly[i],FINISH,0.,0.)

func _stripe(l:float,r:float,f:float,b:float):
	var quad:=PackedVector2Array([Vector2(l,f),Vector2(r,f),Vector2(r,b),Vector2(l,b)])
	for i in [0,1,2,0,2,3]:
		_point(quad[i],PAINT,0.,1.)
	# Side faces close the 8 mm reveal when seen from wheel level.
	for i in 4:
		_point(quad[i-1],FINISH,0.,1.)
		_point(quad[i],FINISH,0.,1.)
		_point(quad[i],PAINT,0.,1.)
		_point(quad[i-1],FINISH,0.,1.)
		_point(quad[i],PAINT,0.,1.)
		_point(quad[i-1],PAINT,0.,1.)

func _row(spaces:Array):
	along=Vector2.from_angle(spaces[0][3])
	across=Vector2(-along.y,along.x)
	var centres:Array[Vector2]=[]
	for r in spaces:
		var d:=Vector2(r[0]-pivot.x,r[2]-pivot.z)
		centres.append(Vector2(d.dot(along),d.dot(across)))
	centres.sort_custom(func(a,b):return a.x<b.x)
	# Combine the staggered rectangles before rounding the exposed corners.
	var poly:=PackedVector2Array()
	for c in centres:
		var shape:=PackedVector2Array([c+Vector2(-2.38,-3.24),c+Vector2(2.38,-3.24),
			c+Vector2(2.38,3.24),c+Vector2(-2.38,3.24)])
		if poly.is_empty():poly=shape
		else:
			var merged:=Geometry2D.merge_polygons(poly,shape)
			assert(merged.size()==1)
			poly=merged[0]
	var rounded:=Geometry2D.offset_polygon(poly,.10,Geometry2D.JOIN_ROUND)
	_rim(rounded[0])
	var left:=centres[0].x-WIDTH
	for i in centres.size():
		var c:=centres[i]
		var right:float=c.x+WIDTH if i+1==centres.size() else .5*(c.x+centres[i+1].x)
		var last_z:float=centres[maxi(i-1,0)].y
		_stripe(left-HALF,left+HALF,minf(last_z,c.y)-END-HALF,maxf(last_z,c.y)+END+HALF)
		for end in [c.y-END,c.y+END]:
			_stripe(left+HALF,right-HALF,end-HALF,end+HALF)
		left=right
	_stripe(left-HALF,left+HALF,centres[-1].y-END-HALF,centres[-1].y+END+HALF)

func build(page:Node3D,spots:Array):
	pivot=Vector3(spots[0][0],spots[0][1],spots[0][2])
	slope=Vector2(spots[0][5],spots[0][6])
	var rows:={}
	for spot in spots:
		var angle:=roundi(spot[3]*1000.)
		if not rows.has(angle):rows[angle]=[]
		rows[angle].append(spot)
	mesh.begin(Mesh.PRIMITIVE_TRIANGLES)
	mesh.set_normal(Vector3(-slope.x,1.,-slope.y).normalized())
	for group in rows.values():_row(group)
	var part:=MeshInstance3D.new()
	part.name="SolarApron"
	part.mesh=mesh.commit()
	part.position=pivot
	var coat:=ShaderMaterial.new()
	coat.shader=COAT
	part.material_override=coat
	page.add_child(part)
	# The wheel stops and reflectors are the originals, not reconstructed.
	var original:ArrayMesh=page.get_parent().model("bayg")
	var arrays:=original.surface_get_arrays(0)
	var stops:=SurfaceTool.new()
	stops.begin(Mesh.PRIMITIVE_TRIANGLES)
	for p in spots:
		var tilt:=Basis(Quaternion(Vector3.UP,Vector3(-p[5],1.,-p[6]).normalized()))
		var pose:=tilt*Basis(Vector3.UP,-p[3])
		var point:=Vector3(p[0],p[1]+.024,p[2])-pivot
		var count:int=arrays[Mesh.ARRAY_VERTEX].size()
		assert(count==288)
		for i in count:
			var color:Color=arrays[Mesh.ARRAY_COLOR][i]
			if color.b>.70:continue
			stops.set_color(color)
			stops.set_normal(pose*arrays[Mesh.ARRAY_NORMAL][i])
			stops.add_vertex(pose*arrays[Mesh.ARRAY_VERTEX][i]+point)
	var blocks:=MeshInstance3D.new()
	blocks.name="Stops"
	blocks.mesh=stops.commit()
	blocks.material_override=original.surface_get_material(0)
	part.add_child(blocks)

# Existing meadow mask indexes metres, not captures or camera positions.
static func masks()->Array:
	var cuts:=[]
	var rows=JSON.parse_string(FileAccess.get_file_as_string("res://terrain/power/solar/parking_rows.json"))
	for bank in rows.values():
		for row in bank:
			if row[0]!="bayg":continue
			var u:=Vector2.from_angle(row[6])
			var v:=Vector2(-u.y,u.x)
			var poly:=[]
			for p in [Vector2(-2.86,-3.72),Vector2(2.86,-3.72),Vector2(2.86,3.72),Vector2(-2.86,3.72)]:
				var w:Vector2=Vector2(row[1],row[2])+u*p.x+v*p.y
				poly.append([w.x,w.y])
			cuts.append([row[1],row[2],poly])
	return cuts

# One signed margin per site. It spans 96 m around the parking entrances,
# independent of the four streaming pages meeting at the first site.
static var entrance_edges:Texture2D
static func road_mask(mat:ShaderMaterial,base:Vector2i):
	var page:=Rect2i(base,Vector2i(96,96))
	for center in [Vector2i(3462,11032),Vector2i(14225,5518)]:
		if not page.intersects(Rect2i(center-Vector2i(43,43),Vector2i(86,86))):continue
		if not entrance_edges:
			var packed:=FileAccess.get_file_as_bytes("res://terrain/power/solar/entrances.bin")
			var raw:=packed.decompress(384*768,FileAccess.COMPRESSION_DEFLATE)
			entrance_edges=ImageTexture.create_from_image(Image.create_from_data(384,768,false,Image.FORMAT_R8,raw))
		mat.set_shader_parameter("apron_center",Vector2(center))
		mat.set_shader_parameter("apron_edge",entrance_edges)
		break
