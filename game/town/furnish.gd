extends RefCounted

# Instantiate once per district. Keep the original GLB colors and dimensions.
const DIR = "res://town/furnish/"
const PAINT = preload("res://town/furnish.gdshader")
const Workshop = preload("res://town/workshop.gd")
const Detail = preload("res://town/furnish_detail.gd")
var models: Dictionary
var homes: Dictionary
var cache: Dictionary
var banks := {}
var plans: FileAccess
var by_window := {}
var region = ""
var traces = preload("res://town/traces.gd").new()
var paints: Array[ShaderMaterial] = []
var drapes: Dictionary = {}
var rail: CylinderMesh
var pipes: Dictionary = {}

func _palette():
	var quality=preload("res://quality/access.gd").current()
	var file = FileAccess.open(DIR+"palette.bin", FileAccess.READ)
	var rows = file.get_32()
	var count = file.get_32()
	var entries = file.get_buffer(rows*48)
	var used = JSON.parse_string(FileAccess.get_file_as_string(DIR+"regions.json"))[region]
	var remap = {}
	for slot in used:
		var layer = int(entries.decode_float(int(slot)*48+16))
		if layer>=0:
			remap[layer] = true
	var layers: Array[Image] = []
	for n in count:
		var length = file.get_32()
		if not remap.has(n):
			file.seek(file.get_position()+length)
			continue
		remap[n] = layers.size()
		var image = Image.new()
		var data = file.get_buffer(length)
		var error = image.load_jpg_from_buffer(data) if data[0]==255 else image.load_png_from_buffer(data)
		assert(error == OK)
		image.convert(Image.FORMAT_RGBA8)
		image.generate_mipmaps()
		layers.append(quality.fit_texture(image))
	for slot in used:
		var cursor = int(slot)*48+16
		var layer = int(entries.decode_float(cursor))
		if layer>=0:
			entries.encode_float(cursor,float(remap[layer]))
	var lookup = Image.create_from_data(3, rows, false, Image.FORMAT_RGBAF, entries)
	var palette = ImageTexture.create_from_image(lookup)
	var textures = Texture2DArray.new()
	var status = textures.create_from_images(layers)
	assert(status == OK)
	var glass = Shader.new()
	glass.code = "#define TRANSLUCENT\n"+PAINT.code
	for shader in [PAINT,glass]:
		var mat = ShaderMaterial.new()
		mat.shader = shader
		mat.set_shader_parameter("pbr",palette)
		mat.set_shader_parameter("prints",textures)
		paints.append(mat)

func _load_plan(district: String):
	if models.is_empty():
		models = JSON.parse_string(FileAccess.get_file_as_string(DIR+"catalog.json"))
	if region != district:
		cache.clear()
		paints.clear()
		pipes.clear()
		region = district
		by_window = {}
		if district in preload("res://terrain/places/village_survey.gd").WINDOWS:
			by_window = JSON.parse_string(FileAccess.get_file_as_string("res://terrain/places/"+district+"_drapes.json"))
		homes = JSON.parse_string(FileAccess.get_file_as_string(DIR+region+".json"))
		plans = FileAccess.open(DIR+region+".bin", FileAccess.READ)

func _read(file: FileAccess, span: Array) -> PackedByteArray:
	file.seek(int(span[0]))
	return file.get_buffer(int(span[1])).decompress(int(span[2]),FileAccess.COMPRESSION_DEFLATE)

# B34. The shelf, utensils and flue are baked into the stove. Use the low
# version only where a window crosses that particular part of the mesh.
const CLEAR_SHELF = ["11057","11058","11081","11093","11100","11073","11041","11105","11054","11074","11042","11080","11068","13605"]
const CLEAR_FLUE = ["11065","11044","11045","11071","11049","11050"]

func model(key: String, cut_at:=0., extension:=0., station:=false, low:=false, workshop:=false, clear_part:=0) -> ArrayMesh:
	var variant:=key if extension==0. else "%s/%f/%f"%[key,cut_at,extension]
	if low:variant+="/under_window"
	if clear_part:variant+="/clear"+str(clear_part)
	if workshop:variant+="/open"
	if cache.has(variant):
		return cache[variant]
	if paints.is_empty():
		_palette()
	if key.begins_with("粮食堆_"):
		var grain:=ArrayMesh.new()
		preload("res://terrain/outland/grain.gd").new().build(grain,key)
		cache[variant]=grain
		return grain
	var entry: Array = models[key]
	var part := int(entry[7]) if entry.size() > 7 else 0
	if not banks.has(part):
		var path := "meshes.bin" if part == 0 else "meshes%d.bin" % part
		banks[part] = FileAccess.open(DIR+path, FileAccess.READ)
	var data = _read(banks[part],entry)
	var shape = ArrayMesh.new()
	var insert=Workshop.new() if workshop else null
	var cursor = 0
	var originals := []
	while cursor < data.size():
		var layer = data.decode_u32(cursor)
		var vertices = data.decode_u32(cursor+4)
		var indices = data.decode_u32(cursor+8)
		cursor += 12
		var arrays = []
		arrays.resize(Mesh.ARRAY_MAX)
		for attr in [Mesh.ARRAY_VERTEX, Mesh.ARRAY_NORMAL]:
			arrays[attr] = data.slice(cursor,cursor+12*vertices).to_vector3_array()
			cursor += 12*vertices
		for attr in [Mesh.ARRAY_TEX_UV, Mesh.ARRAY_TEX_UV2]:
			arrays[attr] = data.slice(cursor,cursor+8*vertices).to_vector2_array()
			cursor += 8*vertices
		arrays[Mesh.ARRAY_INDEX] = data.slice(cursor,cursor+4*indices).to_int32_array()
		cursor += 4*indices
		if clear_part in [3,4]:
			# The washstand mirror starts at 1.31 m. Slide its whole frame
			# onto the solid wall next to the curtain. Do not move the basin.
			var points:PackedVector3Array=arrays[Mesh.ARRAY_VERTEX]
			for j in points.size():
				if points[j].y>1.20:points[j].x+=.51 if clear_part==3 else -.51
			arrays[Mesh.ARRAY_VERTEX]=points
		elif low or clear_part:
			# In the three @眠 sets the tap ends at 1.162 m and the
			# suspended utensils begin at 1.172. Layer 1 has a wall shadow.
			var keep:=PackedInt32Array()
			var ids:PackedInt32Array=arrays[Mesh.ARRAY_INDEX]
			var v:PackedVector3Array=arrays[Mesh.ARRAY_VERTEX]
			for i in range(0,ids.size(),3):
				var a=v[ids[i]]
				var b=v[ids[i+1]]
				var c=v[ids[i+2]]
				var high=maxf(a.y,maxf(b.y,c.y))
				if low and high>(.99 if layer==1 else 1.167):continue
				# @麦 tap ends at 1.133 m, suspended pieces start at 1.160 m.
				# The vertical flue is above the rear burner at (.86,-.20).
				if clear_part and high>1.145:
					if (high>2.5)==(clear_part==2):continue
				keep.append_array(ids.slice(i,i+3))
			if keep.is_empty():continue
			arrays[Mesh.ARRAY_INDEX]=keep
		if extension!=0. and shape.get_surface_count()==0:
			# Short pipe crossing the logical height of an upstairs doorway.
			# Bake the normal shader adjustment into both render and physics.
			var points:PackedVector3Array=arrays[Mesh.ARRAY_VERTEX]
			for j in points.size():
				if points[j].y>cut_at-.001:
					points[j].y+=extension
			arrays[Mesh.ARRAY_VERTEX]=points
		if region=="depots" and key.begins_with("修着的火车_"):
			preload("res://terrain/depots/stock.gd").workshop_car(arrays)
		if key.begins_with("扶手椅_") or key.begins_with("长椅_") or (key.contains("沙发") and key.ends_with("@城")):
			preload("res://town/upholstery.gd").new().tailor(arrays,shape,key)
		if key.begins_with("墙·挂着的干草束_") and key.ends_with("@雪"):
			Detail.bind_sheaves(arrays)
		if key in ["碗盘架_A@雪", "碗盘架_B@雪"]:
			Detail.fit_hutch(arrays)
		if key.begins_with("地毯桌椅_") or key.begins_with("小方桌和两张凳_"):
			Detail.fit_chair_joints(arrays,key)
		if region=="star" and shape.get_surface_count()==0 and key.ends_with("@城"):
			preload("res://town/star_seating.gd").stow(arrays,key,shape)
		var flags := Detail.prepare(arrays,key.begins_with("蔬果台"))
		if key == "小铁炉_B@眠" and flags:
			Detail.fit_firebox(arrays)
		if insert:insert.open_mouth(arrays,key)
		if station: originals.append(arrays)
		shape.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays,[],{},flags)
		shape.surface_set_material(shape.get_surface_count()-1,paints[layer])
	assert(cursor == data.size())
	if insert:insert.finish(shape,key)
	if station: shape.set_meta("station_arrays", originals)
	if key.begins_with("架着修的小船_"):
		Detail.stem(shape,paints[0])
	if cache.size() >= 384:
		cache.erase(cache.keys()[0])
	cache[variant] = shape
	return shape

func _cloth(color: String) -> ArrayMesh:
	if drapes.has(color):
		return drapes[color]
	var st = SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in 49:
		var u = i/48.
		var phi = 8.*PI*u
		for j in 5:
			var fall = j*.25
			st.add_vertex(Vector3((u-.5)*(.9+.1*fall), -fall*(1.+.01*sin(phi)), .017*sin(phi)+.006*fall))
	for i in 48:
		for j in 4:
			var k = i*5+j
			for off in [0,5,1,1,5,6]:
				st.add_index(k+off)
	st.generate_normals()
	var mat = StandardMaterial3D.new()
	mat.albedo_color = Color(color)
	mat.roughness = .94
	mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	st.set_material(mat)
	drapes[color] = st.commit()
	return drapes[color]

func _panel(parent: Node3D, row: Array, park: int = 0):
	var joint = Node3D.new()
	joint.position = Vector3(row[0],row[1],row[2])
	joint.rotation.y = row[3]
	parent.add_child(joint)
	if not rail:
		rail = CylinderMesh.new()
		rail.top_radius = .014
		rail.bottom_radius = .014
		rail.radial_segments = 8
		rail.rings = 1
		rail.height = 1.
		var wood = StandardMaterial3D.new()
		wood.albedo_color = Color("71513b")
		rail.material = wood
	var rod = MeshInstance3D.new()
	rod.mesh = rail
	rod.rotation.z = PI*.5
	var gathered = row.size()>8 or park!=0
	rod.scale.y = row[4]+(.10 if gathered else .36)
	rod.position.z = 0. if gathered else .047
	joint.add_child(rod)
	for side in ([park if park else -1] if gathered else ([0] if row[7] else [-1,1])):
		var cloth = MeshInstance3D.new()
		cloth.mesh = _cloth(row[6])
		var width = row[4] if row[7] else row[4]*.2+.08
		if gathered:
			width = minf(row[4]*.2,.31) if park else row[4]*.2
		cloth.scale = Vector3(width,row[5],1.)
		var offset = .12 if not gathered else -.02
		cloth.position = Vector3((row[4]*.5+offset-width*.5)*side,0,rod.position.z)
		joint.add_child(cloth)

# Use the loaded survey key, never a world position. Keep layouts immutable;
# every visit starts from the original model and applies each correction once.
static var fit_data: Dictionary = {}
static var fit_ready := false

func _fit(district: String, id: String) -> Array:
	if not fit_ready:
		const PATH = "res://town/indoor_fit.json"
		if FileAccess.file_exists(PATH):
			fit_data = JSON.parse_string(FileAccess.get_file_as_string(PATH))
		fit_ready=true
	return fit_data.get(district,{}).get(id,[])

func fit_hinges(leaves: Array, district: String, id: String):
	var fit = _fit(district,id)
	if not fit:return
	for change in fit[0]:
		var number:=int(change[0])
		if number>=leaves.size():continue
		var leaf:Node3D=leaves[number]
		var pivot:Node3D=leaf.get_parent()
		var mode:=int(change[1])
		var pose:=pivot.transform
		if mode==1 or mode==2:
			pose.origin+=pose.basis.x*leaf.get_child(0).scale.x
			pose.basis.x=-pose.basis.x
		if mode==1 or mode==3:
			pose.basis.z=-pose.basis.z
		pivot.transform=pose

func place(parent: Node3D, district: String, id: String, tracks = null):
	_load_plan(district)
	if not homes.has(id):
		return
	var layout = JSON.parse_string(_read(plans,homes[id]).get_string_from_utf8())
	var fit = _fit(district,id)
	var revised:=preload("res://terrain/rooms/answers22.gd").row(district,id)
	if not revised.is_empty():
		layout=revised[0].duplicate(true)
		fit=[] # Old adjustments refer to a different furniture order.
	if district=="leaf" and id=="864":
		layout=preload("res://terrain/places/restaurant864.gd").new().contents
		fit=[]
	if by_window.has(id):
		layout=by_window[id].duplicate(true)
		fit=[]
	if fit:
		for change in fit[1]:
			var index:=int(change[0])
			if index>=layout[0].size() or layout[0][index][0]!=change[3]:continue
			layout[0][index][1]+=change[1]
			layout[0][index][3]+=change[2]
			if change.size()>4:
				var prop:Array=layout[0][index]
				if prop.size()==5:prop.append_array([1.,1.,0.,0.])
				prop[6]=change[4]
				if change.size()>5:prop[5]=change[5]
				if change.size()>6:prop.append(change[6])
	if district=="cloud" and id=="2286":
		for prop in layout[0]:
			if prop[0]=="灰泥长凳_B@云":
				prop[1]=.83
				prop[3]= -.63
				prop[4]=PI
	if district=="breeze" and id=="16693":
		# Clear the new north stair and keep the two bamboo seats usable.
		for prop in layout[0]:
			if prop[0]=="长桌和长凳_B@岛" and prop[1]>0.:prop[1]=2.19
			if prop[1]<4.:continue
			if prop[0]=="长竹凳_B@岛":
				prop[1]=5.76
				prop[3]=-1.14
			if prop[0]=="长竹凳_A@岛":
				prop[1]=3.62
				prop[3]=-6.04
				prop[4]=0.
			if prop[0]=="椰子堆_A@岛":prop[1]=5.84
	if district=="snowgate" and id=="12016":
		for prop in layout[0]:
			if prop[0]=="挂衣钩和鞋_B@晴" and prop[3]>-1.:prop[1]=.03
	if district=="huwei" and id=="11983":
		for prop in layout[0]:
			if prop[3]<-1.:continue
			if prop[0]=="小铁炉_B@眠":prop[1]=-2.94
			if prop[0]=="架子_B@眠":prop[1]=-2.03
			if prop[0]=="箱凳_B@眠":prop[1]=-3.85
	if district=="nanmai" and id=="11376":
		# Low bench beside the bathroom opening. Keep the tall wardrobe
		# on the blank stretch between the window and the washstand.
		for prop in layout[0]:
			if prop[0].begins_with("小衣柜_") and absf(prop[1]+3.65)<.01:prop[1]=-2.65
			if prop[0].begins_with("箱凳_") and absf(prop[1]+2.65)<.01:prop[1]=-3.65
	# Keep full furniture groups on the upper floor, clear of the stairwell.
	if district=="indigo" and id=="12420":
		for prop in layout[0]:
			if prop[0]=="货桌_cloth@眠" and prop[1]<1.:prop[1]-=.86
	if district=="plum" and id=="13035":
		for prop in layout[0]:
			if prop[0]=="备菜台_A@眠":prop[1]=-1.32
	if district=="plum" and id=="13032":
		var seating={"扶手椅_A@眠":[-3.65,-3.32],"扶手椅_B@眠":[.48,-1.45],"圆几_A@眠":[-.42,-1.40]}
		for prop in layout[0]:
			if prop[0]=="圆几_A@眠" and prop[1]<-3.:continue
			if seating.has(prop[0]):
				var target=seating[prop[0]]
				prop[1]=target[0]
				prop[3]=target[1]
	if district=="dukou":
		for prop in layout[0]:
			if id=="11204" and prop[0].begins_with("摇椅_"):
				prop[1]=-1.06
				prop[3]=-1.6
			if id=="11204" and prop[0].begins_with("矮桌和坐垫_"):prop[1]=-1.28
			if id=="11213" and prop[0].begins_with("圆桌和矮凳_"):prop[1]=-1.44
			if id=="11218" and absf(prop[1]-2.625)<.01 and absf(prop[3]+2.2)<.01:
				prop[3]=-3.32
	if district=="leaf":
		preload("res://terrain/rooms/decor/station.gd").fit_lining(id,layout[0])
	for index in layout[0].size():
		var row=layout[0][index]
		var low:bool=by_window.has(id) and layout.size()>2 and layout[2].has(float(index))
		if district=="outland" and id=="20058_yard" and row[0].begins_with("坡羊二号_"):continue
		if district=="leaf" and id=="1929" and row[1]>-1.3 and row[1]<17.5:continue
		if district=="leaf" and preload("res://town/station_rooms.gd").in_shop(id,row[2],row[3]):continue
		var instance = MeshInstance3D.new()
		var exact:bool=row.size()>9 and row[9] in ["mesh","flue"]
		var flue:bool=exact and row[9]=="flue"
		if district=="leaf" and id in preload("res://terrain/rooms/decor/station.gd").STREET:
			instance.set_meta("station_source",row[0])
		var shop_detail=Workshop.applies(district,id,row[0])
		var clear_part:=0
		if district=="wheat" and row[0].begins_with("灶台和水槽_") and row[0].ends_with("@麦"):
			if id in CLEAR_SHELF:clear_part=1
			if id in CLEAR_FLUE:clear_part=2
		if district=="wheat" and row[0].begins_with("洗手台_") and row[0].ends_with("@麦"):
			if id=="11104":clear_part=4
			if id in ["11061","11064"]:clear_part=3
		instance.mesh = model(row[0],row[8],row[7]) if flue else model(row[0],0.,0.,instance.has_meta("station_source"),low,shop_detail,clear_part)
		if shop_detail and row[0]==Workshop.OVEN:
			var glow=OmniLight3D.new()
			glow.position=Vector3(0,1.13,.44)
			glow.light_color=Color("ff9442")
			glow.light_energy=.54
			glow.omni_range=.7
			glow.omni_attenuation=1.12
			glow.light_specular=.08
			instance.add_child(glow)
		if exact or row[0].begins_with("听故事的圆毯") or (district=="wheat" and id=="2244" and row[0].begins_with("圆书架")):
			instance.set_meta("use_geometry",true)
		instance.position = Vector3(row[1],row[2],row[3])
		instance.rotation.y = row[4]
		if row.size() > 5:
			instance.scale = Vector3(row[5],1.,row[6])
			if row[7] != 0. and not flue:
				var height = row[8] if row.size()>8 else 2.6
				var code = Vector2(height,row[7])
				if not pipes.has(code):
					var pipe_material = paints[0].duplicate(false)
					pipe_material.set_shader_parameter("pipe_extension",row[7])
					pipe_material.set_shader_parameter("pipe_height",height)
					pipes[code] = pipe_material
				instance.set_surface_override_material(0,pipes[code])
				instance.extra_cull_margin = absf(row[7])
		parent.add_child(instance)
		if district=="outland":
			# Ferry platform. Keep the wooden seat in the same row, clear of
			# the descending stair and the landing at its last riser.
			if id=="1943" and row[0]=="候车长椅_C@叶" and absf(instance.position.x+6.38)<.01:
				instance.position.x=-4.48
			preload("res://terrain/outland/lifeouter15.gd").install(parent,id,row[0],instance)
			preload("res://terrain/outland/lifeouter16.gd").details(id,row[0],instance)
	for row in layout[1]:
		if district=="leaf" and preload("res://town/station_rooms.gd").in_shop(id,row[1],row[2]):continue
		_panel(parent,row,tracks.gather(id,row) if tracks else 0)
	if FileAccess.file_exists("res://town/traces/"+district+".json"):
		traces.place(parent,district,id)
