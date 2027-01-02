extends Node3D

# Absolute coordinates stay identical on either side of a district boundary.
# Pages never cut a fence rail or create new posts. The source path owns them.
const DIR="res://terrain/meadows/"
const PLOT=preload("res://terrain/meadows/plots.gdshader")
const LEAF=preload("res://terrain/meadows/foliage.gdshader")
const SIZE=96
@onready var quality=get_node("/root/Quality")
var last_eye:=Vector3.INF
var page_view:float
var page_keep:float
var crop_fade:Vector2
var pages={}
var active={}
var banks={}
var palette:ImageTexture
var crop_ids := {}
var plate:PlaneMesh
var sprigs:MultiMesh
var assets=[]
var leads:ShaderMaterial
var terrain:Texture2D
var runoff:Texture2D

func _ready():
	terrain=get_parent().relief97
	runoff=get_parent().water97
	var info=JSON.parse_string(FileAccess.get_file_as_string(DIR+"index.json"))
	for key in info.pages:
		var xy=key.split(",")
		pages[Vector2i(int(xy[0]),int(xy[1]))]=info.pages[key]
	var lut=Image.create(256,1,false,Image.FORMAT_RGBA8)
	for i in info.palette.size():
		var entry=info.palette[i]
		if int(entry[1]) in [1,3,4,5,6]:crop_ids[i+1]=true
		var color=Color.html(entry[0])
		color.a=float(entry[1])/255.
		lut.set_pixel(i+1,0,color)
	palette=ImageTexture.create_from_image(lut)
	plate=PlaneMesh.new()
	plate.size=Vector2(SIZE,SIZE)
	plate.subdivide_width=SIZE-1
	plate.subdivide_depth=SIZE-1
	leads=ShaderMaterial.new()
	leads.shader=LEAF
	leads.set_shader_parameter("lines",true)
	for i in 4:
		assets.append(model(i))
	sprigs=crops()
	quality.changed.connect(_quality_changed)
	_quality_changed(["scenery"])

func _quality_changed(keys:Array):
	if not "scenery" in keys:return
	# Plots also carry orchard trees, fences and utilities. Keep every row,
	# moving only the join from field tint to fully modelled stalks.
	page_view=quality.reach("scenery",310.)
	page_keep=quality.reach("scenery",395.)
	crop_fade=Vector2(quality.reach("scenery",31.),quality.reach("scenery",48.))
	for patch in active.values():
		for node in patch.get_children():
			if node is MultiMeshInstance3D and node.multimesh==sprigs:
				_crop_range(node)
	if last_eye.is_finite():focus(last_eye)

func _crop_range(ears:MultiMeshInstance3D):
	# Visibility is measured from the centre of a 96 m parcel. Simply halving
	# the cutoff can hide every stalk when standing in the parcel corner.
	var scale:float=quality.reach("scenery",1.)
	var cutoff:=111.
	if scale<1.:
		cutoff=maxf(cutoff,(SIZE*sqrt(.5)+crop_fade.y)/scale)
	quality.distance(ears,"scenery",0.,cutoff)
	ears.material_override.set_shader_parameter("crop_fade",crop_fade)

func face(st:SurfaceTool,a:Vector3,b:Vector3,c:Vector3,paint:Color):
	st.set_color(paint)
	st.add_vertex(a)
	st.add_vertex(b)
	st.add_vertex(c)

func shape(st:SurfaceTool,primitive:PrimitiveMesh,w:Vector3,scale_:Vector3,paint:Color,rot:Basis=Basis.IDENTITY):
	var points=primitive.get_faces()
	st.set_color(paint)
	for p in points:
		st.add_vertex(w+rot*(scale_*p))

func model(id:int):
	var st=SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var wood=Color(.46,.28,.16,0.)
	var cube=BoxMesh.new()
	if id<2:
		var length=2.37 if id==0 else 5.1
		var pole=CylinderMesh.new()
		pole.radial_segments=8
		pole.rings=0
		pole.top_radius=.058 if id==0 else .12
		pole.bottom_radius=.134 if id==0 else .22
		pole.height=length+.32
		shape(st,pole,Vector3.UP*(length-.32)*.5,Vector3.ONE,wood)
		if id==0:
			var crown=SphereMesh.new()
			crown.radial_segments=8
			crown.rings=4
			crown.radius=1.
			crown.height=2.
			var rng=RandomNumberGenerator.new()
			rng.seed=4012
			for i in 6:
				var q=Vector3(cos(i*1.265),0.,sin(i*1.265))
				var c=q*(.76 if i<5 else 0.)+Vector3.UP*(2.18+.27*cos(i*2.34) if i<5 else 2.95)
				shape(st,crown,c,Vector3(1.13,.72+.128*cos(i),.955),Color(.285+.031*i,.487+.025*i,.206+.008*i,.6),Basis(Vector3.UP,i*.73))
				for j in 35:
					var phi=rng.randf_range(0.,TAU)
					var y=rng.randf_range(-.63,.93)
					var l=sqrt(1.-y*y)
					var p=Vector3(1.08*cos(phi)*l,.79*y,.955*sin(phi)*l)
					var side=Vector3(p.z,0.,-p.x).normalized()
					var center=c+p
					var t=rng.randf_range(.08,.20)
					var tint=Color(.32+.11*y,.48+.2*y,.21+.09*y,.65)
					face(st,center+t*side,center-t*side,center+Vector3.UP*t+p*t*.73,tint)
					if y<.0 and j%4==0:
						var fruit=SphereMesh.new()
						fruit.rings=2
						fruit.radial_segments=5
						fruit.radius=.089
						fruit.height=.178
						shape(st,fruit,c+p*.865+Vector3.DOWN*.018,Vector3.ONE,Color(.89,.246,.092,1.))
		else:
			for i in 13:
				var a=i*2.37
				var v=Vector3(cos(a),0.,sin(a))
				var w=Vector3(v.z,0.,-v.x)
				var at=Vector3.UP*length
				var bend=at+v*1.24+Vector3.UP*(.68+.34*cos(i))
				var end=at+v*2.8+Vector3.UP*(1.28*sin(i*.92)-.54)
				var paint=Color(.36+.039*sin(i),.59+.04*cos(i),.28,.6)
				var l=bend+w*.39
				var r=bend-w*.39
				face(st,at,l,bend,paint)
				face(st,at,bend,r,paint)
				face(st,l,end,bend,paint)
				face(st,r,bend,end,paint)
	elif id==2:
		for j in [-1,1]:
			shape(st,cube,Vector3(j*1.225,.65,0),Vector3(.106,1.67,.106),wood)
		shape(st,cube,Vector3(0,1.45,0),Vector3(3.86,.11,3.45),Color(.28,.45,.55,0.),Basis(Vector3.RIGHT,.38))
		for j in 5:
			var v=Basis(Vector3.RIGHT,.38)*Vector3(0,.067,(j-2)*.852)
			shape(st,cube,Vector3(0,1.45,0)+v,Vector3(3.86,.032,.028),Color(.72,.78,.77,0.))
	else:
		shape(st,cube,Vector3(0,.344,0),Vector3(1.,1.,1.),Color(.523,.327,.195,0.))
		shape(st,cube,Vector3(0,.853,0),Vector3(1.09,.042,1.09),Color(.795,.589,.395,0.))
	var mat=ShaderMaterial.new()
	mat.shader=LEAF
	mat.set_shader_parameter("crowns",id<2)
	st.set_material(mat)
	return st.commit()

func crops():
	var st=SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var rng=RandomNumberGenerator.new()
	rng.seed=740
	for i in 9:
		for j in 6:
			var x=(i-4)*.212+rng.randf_range(-.036,.036)
			var z=(j-2.5)*.316+rng.randf_range(-.093,.093)
			st.set_uv(Vector2(x,z))
			var side=Vector3(.028*cos(i+j),0.,.028*sin(i+j))
			var a=Vector3(x,0.,z)
			var b=Vector3(x+.062,.69,z+.084)
			var end=b+Vector3(.031,.32,.039)
			var curl=Vector3(side.z,0.,-side.x)
			face(st,a-side*.48,a+side*.48,b,Color.WHITE)
			face(st,a+Vector3.UP*.058,a+Vector3.UP*.37-side*1.8,b+curl*6.,Color.WHITE)
			face(st,a+Vector3.UP*.173,a+Vector3.UP*.417+curl*1.95,b-side*5.,Color.WHITE)
			face(st,b-side*.96,b+side*.96,end,Color.WHITE)
			face(st,b-curl,b+curl,end,Color.WHITE)
	var patch=MultiMesh.new()
	patch.transform_format=MultiMesh.TRANSFORM_3D
	patch.mesh=st.commit()
	patch.instance_count=48*48
	for i in patch.instance_count:
		patch.set_instance_transform(i,Transform3D(Basis.IDENTITY,Vector3(1+2*(i%48),0.,1+2*floori(i/48.))))
	return patch


# Fine town elevation, cuttings and bore mouths must coincide with land.gdshader.
# 96 m parcels use an absolute 0 m origin and can straddle four terrain tiles.
var fine_cache={}
func local_map(base:Vector2i):
	var world=get_parent()
	var span=Vector2i(97,97)
	var correction=Image.create(97,97,false,Image.FORMAT_RF)
	var exclusion=Image.create(97,97,false,Image.FORMAT_R8)
	var first=Vector2i((Vector2(base-Vector2i(3,3))/768.).floor())
	for delta in [Vector2i.ZERO,Vector2i.RIGHT,Vector2i.DOWN,Vector2i.ONE]:
		var xy=first+delta
		var corner=xy*768+Vector2i(3,3)
		var common=Rect2i(base,span).intersection(Rect2i(corner,Vector2i(769,769)))
		var id="%d_%d.bin"%[xy.x,xy.y]
		if not common.has_area() or not world.pages.has(id):continue
		if not fine_cache.has(id):
			var file=FileAccess.open(world.PAGES+id,FileAccess.READ)
			var lift=Image.create_from_data(769,769,false,Image.FORMAT_RF,world.chunk(file))
			# Keep field paint and grass roots level with the walked surface.
			if world.foundations.has(id):
				var values:PackedByteArray=world.foundations[id]
				for k in range(0,values.size(),8):
					var pos=values.decode_u32(k)
					lift.set_pixel(pos%769,floori(pos/769.),Color(values.decode_float(k+4),0,0))
			file.get_32()
			var packed=file.get_32()
			file.seek(file.get_position()+packed)
			var cut=Image.create_from_data(769,769,false,Image.FORMAT_R8,world.chunk(file))
			# B41 supplies its own hillside. Retire old field and stream
			# paint where the new west wing walls meet the bank.
			if id=="5_3.bin":
				var mask=Image.create_from_data(480,360,false,Image.FORMAT_R8,FileAccess.get_file_as_bytes("res://terrain/tunnels/ring_cut.bin"))
				mask.resize(240,180,Image.INTERPOLATE_BILINEAR)
				var at=Vector2i(4020,2750)-corner
				for y in 180:
					for x in 240:
						if mask.get_pixel(x,y).r>.25:cut.set_pixel(at.x+x,at.y+y,Color.WHITE)
			if fine_cache.size()>=6:fine_cache.erase(fine_cache.keys()[0])
			fine_cache[id]=[lift,cut]
		var src=Rect2i(common.position-corner,common.size)
		correction.blit_rect(fine_cache[id][0],src,common.position-base)
		exclusion.blit_rect(fine_cache[id][1],src,common.position-base)
	return [ImageTexture.create_from_image(correction), ImageTexture.create_from_image(exclusion)]

func fields(tex:ImageTexture,origin:Vector2,tufts:bool,fine:Array):
	var mat=ShaderMaterial.new()
	mat.shader=PLOT
	mat.set_shader_parameter("terrain",terrain)
	mat.set_shader_parameter("water_map",runoff)
	mat.set_shader_parameter("fine_lift",fine[0])
	mat.set_shader_parameter("bore",fine[1])
	mat.set_shader_parameter("palette",palette)
	mat.set_shader_parameter("origin",origin)
	mat.set_shader_parameter("field",tex)
	if not tufts and get_parent().cover:
		var paint=get_parent().cover.plot(Vector2i(origin))
		if paint:mat.set_shader_parameter("painted",paint)
		preload("res://terrain/power/solar/apron.gd").road_mask(mat,Vector2i(origin))
	mat.set_shader_parameter("blades",tufts)
	return mat

# Remove seeded cells under a round store at load time. Register against all
# intersected pages, including when the door and rear wall straddle the seam.
var stores: Dictionary = {}
func reserve_store(center:Vector2,radius:float):
	var reach:=radius+.42 # allow for a quarter-metre cell plus wind
	var first:=Vector2i(((center-Vector2.ONE*reach)/SIZE).floor())
	var last:=Vector2i(((center+Vector2.ONE*reach)/SIZE).floor())
	for x in range(first.x,last.x+1):
		for z in range(first.y,last.y+1):
			var page:=Vector2i(x,z)
			if not stores.has(page):stores[page]=[]
			stores[page].append([(center-Vector2(page*SIZE))*4.,reach*4.])

func clear_stores(coord:Vector2i,image:Image):
	if not stores.has(coord):return
	for data in stores[coord]:
		var c:Vector2=data[0]
		var r:float=data[1]
		for y in range(maxi(0,floori(c.y-r)),mini(image.get_height(),ceili(c.y+r))):
			var chord:=sqrt(maxf(0.,r*r-(y+.5-c.y)*(y+.5-c.y)))
			var left:=maxi(0,ceili(c.x-chord-.5))
			var right:=mini(image.get_width(),floori(c.x+chord-.5)+1)
			if right>left:image.fill_rect(Rect2i(left,y,right-left,1),Color.BLACK)

# Crop exclusion for rectangular sheds. Their loading pads extend 1.2 m
# past each jamb-side wall and 2.6 m out from the front (outland/ground).
# Index only after the sibling building stream has registered its plans.
var shed_pages := {}
var sheds_indexed := false
func index_sheds():
	var outland=get_node_or_null("../outland")
	if not outland or not outland.rooms:return
	sheds_indexed=true
	for plan in outland.rooms.rooms.index:
		var doors=outland.plans.get(plan[0],[])
		if doors.is_empty() or doors[0][6]!="lift":continue
		var origin:=Vector2(plan[1],plan[3])
		var across:=Vector2(plan[4],plan[5]).normalized()
		var into:=Vector2(across.y,-across.x)
		var pose:=Transform2D(across,into,origin)
		var walls:=Rect2(Vector2(plan[15],plan[16]),Vector2(plan[17]-plan[15],plan[18]-plan[16]))
		# The long packing house has a deeper truck apron than the barns.
		var apron:=Vector2(1.,6.) if plan[0]=="13178" else Vector2(1.2,2.6)
		var pad:=Rect2(walls.position-apron,Vector2(walls.size.x+2.*apron.x,apron.y))
		# Cover the head's maximum wind excursion plus half a texel diagonal.
		for shape in [walls.grow(.54),pad.grow(.49)]:
			var bounds:Rect2=pose*shape
			var first:=Vector2i((bounds.position/SIZE).floor())
			var last:=Vector2i((bounds.end/SIZE).floor())
			for x in range(first.x,last.x+1):
				for z in range(first.y,last.y+1):
					var page:=Vector2i(x,z)
					if not shed_pages.has(page):shed_pages[page]=[]
					shed_pages[page].append([pose.affine_inverse(),shape,bounds])

func clear_sheds(coord:Vector2i,image:Image):
	if not shed_pages.has(coord):return
	var base:=Vector2(coord*SIZE)
	for record in shed_pages[coord]:
		var local:Transform2D=record[0]
		var rect:Rect2=record[1]
		var bounds:Rect2=record[2]
		var first:=Vector2i(((bounds.position-base)*4.).floor()).max(Vector2i.ZERO)
		var last:=Vector2i(((bounds.end-base)*4.).ceil()).min(image.get_size())
		for y in range(first.y,last.y):
			for x in range(first.x,last.x):
				var pigment:=image.get_pixel(x,y).r8
				if not pigment or not crop_ids.has(pigment):continue
				if rect.has_point(local*(base+Vector2(x+.5,y+.5)*.25)):
					image.set_pixel(x,y,Color.BLACK)

func load_page(coord:Vector2i,region:Array):
	var part=int(region[0])
	if not banks.has(part):
		banks[part]=FileAccess.open(DIR+"land"+str(part)+".bin",FileAccess.READ)
	var file:FileAccess=banks[part]
	file.seek(int(region[1]))
	var bytes=file.get_buffer(int(region[2])).decompress(int(region[3]),FileAccess.COMPRESSION_DEFLATE)
	var cursor=0
	var data=[]
	for i in 8:
		var n=bytes.decode_u32(cursor)
		cursor+=4
		data.append(bytes.slice(cursor,cursor+n))
		cursor+=n
	assert(cursor==bytes.size())
	preload("res://terrain/power/solar/main.gd").clear_old(data,coord)
	if coord in [Vector2i(85,87),Vector2i(86,87),Vector2i(52,81)]:
		preload("res://terrain/depots/feet.gd").fence(data)
	var collector=get_parent().get_node_or_null("utilities/waste")
	if collector:collector.site.clear_old(data,coord)
	var patch=Node3D.new()
	patch.name="Plot_%d_%d"%[coord.x,coord.y]
	var pos=Vector2(coord*SIZE)
	if not data[0].is_empty():
		var fine=local_map(coord*SIZE)
		var image=Image.create_from_data(384,384,false,Image.FORMAT_RG8,data[0])
		clear_stores(coord,image)
		clear_sheds(coord,image)
		# The old yard also has a separate quarter-metre field mask.
		var apron=Rect2i(14187,8163,86,30).intersection(Rect2i(coord*SIZE,Vector2i(SIZE,SIZE)))
		if apron.has_area():
			image.fill_rect(Rect2i((apron.position-coord*SIZE)*4,apron.size*4),Color.BLACK)
		var tex=ImageTexture.create_from_image(image)
		var soil=MeshInstance3D.new()
		soil.mesh=plate
		soil.material_override=fields(tex,pos,false,fine)
		soil.position=Vector3(pos.x+48,0,pos.y+48)
		soil.custom_aabb=AABB(Vector3(-48,region[5],-48),Vector3(96,region[6],96))
		soil.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		patch.add_child(soil)
		if region[4]:
			var ears=MultiMeshInstance3D.new()
			ears.multimesh=sprigs
			ears.material_override=fields(tex,pos,true,fine)
			ears.position=Vector3(pos.x,0,pos.y)
			ears.custom_aabb=AABB(Vector3(0.,region[5],0.),Vector3(96.,region[6],96.))
			_crop_range(ears)
			ears.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			patch.add_child(ears)
	if not data[1].is_empty() and not preload("res://terrain/power/dam/main.gd").replaces(coord):
		var arr=[]
		arr.resize(Mesh.ARRAY_MAX)
		arr[Mesh.ARRAY_VERTEX]=data[1].to_vector3_array()
		arr[Mesh.ARRAY_COLOR]=data[2].to_color_array()
		arr[Mesh.ARRAY_INDEX]=data[3].to_int32_array()
		var mesh=ArrayMesh.new()
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arr)
		var solid=MeshInstance3D.new()
		solid.mesh=mesh
		solid.material_override=leads
		patch.add_child(solid)
	for i in 4:
		var instances:PackedByteArray=data[i+4]
		if instances.is_empty():continue
		var mm=MultiMesh.new()
		mm.transform_format=MultiMesh.TRANSFORM_3D
		mm.use_custom_data=true
		mm.mesh=assets[i]
		mm.instance_count=floori(instances.size()/64.)
		mm.buffer=instances.to_float32_array()
		var m=MultiMeshInstance3D.new()
		m.multimesh=mm
		patch.add_child(m)
	add_child(patch)
	active[coord]=patch

# Stream the original Maiqiu ears where the world atlas leaves the
# hand-built village blank. Each parcel owns just its wheat, never its trees.
var village_fields := {}
var field_file: FileAccess
var wheat
var growing := {}
const CROPS = preload("res://wheat/crops.gd")

func focus_wheat(eye:Vector3):
	var here := Vector2(eye.x,eye.z)
	var limit:float = quality.reach("scenery",160.) + 88.
	if not Rect2(7000,8200,800,800).grow(limit+40.).has_point(here) and growing.is_empty():
		return
	if field_file == null:
		wheat = CROPS.new()
		add_child(wheat)
		field_file = FileAccess.open(DIR+"maiqiu.bin",FileAccess.READ)
		while field_file.get_position()<field_file.get_length():
			var cell := Vector2i(field_file.get_16(),field_file.get_16())
			village_fields[cell] = field_file.get_position()
			field_file.get_32()
			var packed := field_file.get_32()
			field_file.seek(field_file.get_position()+packed)
	for cell in village_fields:
		var d := (Vector2(cell)*100.+Vector2(50,50)).distance_to(here)
		if growing.has(cell):
			if d > limit+32.:
				growing[cell].queue_free()
				growing.erase(cell)
			continue
		if d > limit:continue
		field_file.seek(village_fields[cell])
		var roots:PackedVector3Array = get_parent().chunk(field_file).to_vector3_array()
		growing[cell] = wheat.world_patch(roots)

func focus(eye:Vector3):
	focus_wheat(eye)
	if not sheds_indexed:index_sheds()
	last_eye=eye
	var here=Vector2(eye.x,eye.z)
	var nearest=Vector2i((here/SIZE).floor())
	for point in active.keys():
		if (Vector2(point)*SIZE+Vector2.ONE*48.).distance_to(here)>page_keep:
			active[point].queue_free()
			active.erase(point)
	var batch=[]
	var radius:=ceili(page_view/SIZE)
	for ix in range(-radius,radius+1):
		for iz in range(-radius,radius+1):
			var point=nearest+Vector2i(ix,iz)
			if active.has(point) or not pages.has(point):continue
			var d=(Vector2(point)*SIZE+Vector2.ONE*48.).distance_to(here)
			if d<page_view:batch.append([d,point])
	batch.sort_custom(func(a,b):return a[0]<b[0])
	for item in batch:
		load_page(item[1],pages[item[1]])
