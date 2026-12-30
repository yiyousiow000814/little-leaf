extends RefCounted
## Reuse the world's river tiles, materials, culling and 6 m grid. The bank
## and road masks do not change. Never draw a second surface over the river.
const Read = preload("res://terrain/places/lookout.gd")
const DATA = "res://terrain/places/moat48.bin"
# Only used on the places stream worker.
static var offsets:Dictionary={}

static func notch(offset:int,raw:Array):
	if offsets.is_empty():
		var file:=FileAccess.open(DATA,FileAccess.READ)
		offsets=JSON.parse_string(Read.block(file).get_string_from_utf8()).adjust
	if not offsets.has(str(offset)):return
	var edits:Array=offsets[str(offset)]
	var vertices:PackedByteArray=raw[0]
	assert(vertices.size()==int(edits[0])*12)
	for index in edits[1]:
		var slot:=int(index)*12+4
		vertices.encode_float(slot,vertices.decode_float(slot)-.384)

static func install(world):
	if not world.get("relief_groups") or world.has_meta("moat_cells"):return
	var tiles:={}
	for record in world.relief_groups:
		for piece in record[0].get_children():
			if piece is MeshInstance3D and piece.material_override==world.mats[1]:
				tiles[Vector2i(piece.position.x,piece.position.z)]=piece
	var source:=FileAccess.open(DATA,FileAccess.READ)
	var layout=JSON.parse_string(Read.block(source).get_string_from_utf8())
	var fixed:=[]
	while source.get_position()<source.get_length():
		var key:=Vector2i(source.get_16(),source.get_16())
		var data:=[]
		data.resize(Mesh.ARRAY_MAX)
		data[Mesh.ARRAY_VERTEX]=Read.block(source).to_vector3_array()
		data[Mesh.ARRAY_INDEX]=Read.block(source).to_int32_array()
		assert(tiles.has(key))
		if tiles.has(key):
			var mesh:=ArrayMesh.new()
			mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,data)
			tiles[key].mesh=mesh
			fixed.append(key)
	world.set_meta("moat_cells",fixed)
	var paint:=ShaderMaterial.new()
	paint.shader=preload("res://terrain/places/spillway.gdshader")
	if world.sky:world.sky.receivers.append(paint)
	for profile in layout.profiles:spill(world,profile,paint)

static func spill(world,row:Array,paint:ShaderMaterial):
	# Begin on the cut line. The sheet falls steeply into the lower pool
	# instead of laying a second surface across either horizontal water mesh.
	var along:=Vector3(row[3],0.,row[4])
	var across:=Vector3(along.z,0.,-along.x)
	var centre:=Vector3(row[1],row[6],row[2])
	var drop:float=row[6]-row[7]
	var path:=[Vector2(0.,0.),Vector2(.17,.005),Vector2(.27,.041),Vector2(.38,.15)]
	for i in range(1,8):
		var f:=float(i)/7.
		path.append(Vector2(.38+.34*f,.15+(drop-.07)*f*f))
	var xyz:=PackedVector3Array()
	var uv:=PackedVector2Array()
	var faces:=PackedInt32Array()
	for j in path.size():
		var q:Vector2=path[j]
		for i in 25:
			var u:=float(i)/24.
			var spread:float=row[5]-.012-.15*q.y/drop+.35*smoothstep(.67,1.,q.y/drop)
			var wave:=.033*sin(u*28.+row[0])*smoothstep(.18,.42,q.x)
			xyz.append(across*((u-.5)*spread)+along*(q.x+wave)-Vector3.UP*q.y)
			uv.append(Vector2(u,q.y/drop))
			if i<24 and j+1<path.size():
				var a:=25*j+i
				faces.append_array(PackedInt32Array([a,a+1,a+25,a+25,a+1,a+26]))
	var data:=[]
	data.resize(Mesh.ARRAY_MAX)
	data[Mesh.ARRAY_VERTEX]=xyz
	data[Mesh.ARRAY_INDEX]=faces
	data[Mesh.ARRAY_TEX_UV]=uv
	var mesh:=ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,data)
	var flow:=MeshInstance3D.new()
	flow.name="Spillway%d"%int(row[0])
	flow.position=centre
	flow.mesh=mesh
	flow.material_override=paint
	flow.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	world.add_child(flow)
	world.get_node("/root/Quality").distance(flow,"scenery",0.,98.,5.)

# A pair of longitudinal fascias are hidden inside the joined deck.
# Trim just the uprights; keep the joists and the visible outer ends.
static func deck(raw:Array):
	var xyz:PackedVector3Array=raw[0].to_vector3_array()
	assert(xyz.size()==14008*3)
	for face in [62,80,98,116,134,152,170,306,538,11924,11942,11960,11978]:
		for i in range(face*3,(face+2)*3):
			var p:=xyz[i]
			if p.y>19.8:
				p.y=19.887
				xyz[i]=p
	# The two approaches are strips of five planks per underlying ribbon.
	# Use shared endpoints for each joint. Visible colour variation remains,
	# but the pale road under the deck cannot leak through subpixel cracks.
	for start in [50,68,86,104,122,140,158,176,408,544,680,934,1188,1538,1792,2046,2300,2554,2904,3158,3412,3666,3920,
			4342,4596,4850,5200,5454,5708,5962,6216,6566,6820,7074,7328,7582,7932,8186,8440,8694,8948,9298,9552,9806,10060,10314,10664,10918,11172,11426,11680,11912,11930,11948,11966]:
		var base:int=(start-2)*3
		var left:=xyz[base]+Vector3.UP*.074
		var right:=xyz[base+5]+Vector3.UP*.074
		for index in 5:
			var f:=float(index+1)/5.
			var tip:=xyz[base+1]+Vector3.UP*.074
			var far_tip:=xyz[base+2]+Vector3.UP*.074
			var end_left:=tip if index==4 else (xyz[base]+Vector3.UP*.074).lerp(tip,f)
			var end_right:=far_tip if index==4 else (xyz[base+5]+Vector3.UP*.074).lerp(far_tip,f)
			var dst:=base+6+index*6
			var board:=[left,right,end_right,left,end_right,end_left]
			for k in 6:
				assert(xyz[dst+k].distance_to(board[k])<.008)
				xyz[dst+k]=board[k]
			left=end_left
			right=end_right
	raw[0]=xyz.to_byte_array()
