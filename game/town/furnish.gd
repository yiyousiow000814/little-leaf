extends RefCounted

# Instantiate once per district. Keep the original GLB colors and dimensions.
const DIR = "res://town/furnish/"
const PAINT = preload("res://town/furnish.gdshader")
const Detail = preload("res://town/furnish_detail.gd")
var models: Dictionary
var homes: Dictionary
var cache: Dictionary
var banks := {}
var plans: FileAccess
var region = ""
var traces = preload("res://town/traces.gd").new()
var paints: Array[ShaderMaterial] = []
var drapes: Dictionary = {}
var rail: CylinderMesh
var pipes: Dictionary = {}

func _palette():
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
		layers.append(image)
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
		homes = JSON.parse_string(FileAccess.get_file_as_string(DIR+region+".json"))
		plans = FileAccess.open(DIR+region+".bin", FileAccess.READ)

func _read(file: FileAccess, span: Array) -> PackedByteArray:
	file.seek(int(span[0]))
	return file.get_buffer(int(span[1])).decompress(int(span[2]),FileAccess.COMPRESSION_DEFLATE)

func model(key: String) -> ArrayMesh:
	if cache.has(key):
		return cache[key]
	if paints.is_empty():
		_palette()
	var entry: Array = models[key]
	var part := int(entry[7]) if entry.size() > 7 else 0
	if not banks.has(part):
		var path := "meshes.bin" if part == 0 else "meshes%d.bin" % part
		banks[part] = FileAccess.open(DIR+path, FileAccess.READ)
	var data = _read(banks[part],entry)
	var shape = ArrayMesh.new()
	var cursor = 0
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
		var flags := Detail.prepare(arrays,key.begins_with("蔬果台"))
		shape.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays,[],{},flags)
		shape.surface_set_material(shape.get_surface_count()-1,paints[layer])
	assert(cursor == data.size())
	if key.begins_with("架着修的小船_"):
		Detail.stem(shape,paints[0])
	if cache.size() >= 384:
		cache.erase(cache.keys()[0])
	cache[key] = shape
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

func _panel(parent: Node3D, row: Array):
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
	var gathered = row.size()>8
	rod.scale.y = row[4]+(.10 if gathered else .36)
	rod.position.z = 0. if gathered else .047
	joint.add_child(rod)
	for side in ([-1] if gathered else ([0] if row[7] else [-1,1])):
		var cloth = MeshInstance3D.new()
		cloth.mesh = _cloth(row[6])
		var width = row[4] if row[7] else row[4]*.2+.08
		if gathered:
			width = row[4]*.2
		cloth.scale = Vector3(width,row[5],1.)
		var offset = .12 if not gathered else -.02
		cloth.position = Vector3((row[4]*.5+offset-width*.5)*side,0,rod.position.z)
		joint.add_child(cloth)

func place(parent: Node3D, district: String, id: String):
	_load_plan(district)
	if not homes.has(id):
		return
	var layout = JSON.parse_string(_read(plans,homes[id]).get_string_from_utf8())
	for row in layout[0]:
		var instance = MeshInstance3D.new()
		instance.mesh = model(row[0])
		instance.position = Vector3(row[1],row[2],row[3])
		instance.rotation.y = row[4]
		if row.size() > 5:
			instance.scale = Vector3(row[5],1.,row[6])
			if row[7] != 0.:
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
	for row in layout[1]:
		_panel(parent,row)
	if FileAccess.file_exists("res://town/traces/"+district+".json"):
		traces.place(parent,district,id)
