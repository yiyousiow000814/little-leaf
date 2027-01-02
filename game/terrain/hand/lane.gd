extends RefCounted
## Select by source record and triangle, never by a camera/screen mask.
## Split one copy out for the arc UVs. Navigation keeps its original surface.
const ROOT = "res://terrain/hand/"
var slot: int
var table := {}
var pages := {}

func reserve(materials: Array, base: ShaderMaterial = null):
	if base:
		bind_surface(materials,"lane20.bin",preload("res://terrain/hand/luoyu.gdshader"),{
			"aggregate":base.get_shader_parameter("aggregate"),
			"chips":grain_map("lane_shingle.bin")
		})
	else:
		bind_surface(materials,"lane26.bin",preload("res://terrain/hand/lane.gdshader"),{
			"aggregate":grain_map("lane_grain.bin")
		})

func grain_map(file_name: String) -> ImageTexture:
	var pixels := FileAccess.get_file_as_bytes(ROOT+file_name).decompress(512*512*4,FileAccess.COMPRESSION_DEFLATE)
	var image := Image.create_from_data(512,512,false,Image.FORMAT_RGBA8,pixels)
	image.generate_mipmaps()
	return ImageTexture.create_from_image(image)

func bind_surface(materials: Array, layout: String, coat: Shader, maps: Dictionary):
	var f := FileAccess.open(ROOT+layout, FileAccess.READ)
	table = JSON.parse_string(f.get_buffer(f.get_32()).get_string_from_utf8())
	var start := f.get_position()
	for source in table:
		pages[source] = {}
		for key in table[source]:
			var row: Array = table[source][key]
			f.seek(start+int(row[2]))
			var n := int(row[1])
			var bytes := f.get_buffer(int(row[3])).decompress(n*52,FileAccess.COMPRESSION_DEFLATE)
			pages[source][int(key)] = [int(row[0]),bytes.slice(0,4*n).to_int32_array(),bytes.slice(4*n,28*n).to_vector2_array(),bytes.slice(28*n).to_vector2_array()]
	var material := ShaderMaterial.new()
	material.shader = coat
	for key in maps:material.set_shader_parameter(key,maps[key])
	slot = materials.size()
	materials.append(material)

func take(source: String, key: int, geometry: Array, meshes: Array):
	if not pages.has(source) or not pages[source].has(key):return
	var page: Array = pages[source][key]
	if geometry[0].size()!=page[0]*36:
		push_error("Lane mesh changed, rebuild "+source+" "+str(key))
		return
	var ids: PackedInt32Array = page[1]
	var panel := []
	panel.resize(Mesh.ARRAY_MAX)
	for channel in 3:
		var stride := 48 if channel==2 else 36
		var raw: PackedByteArray = geometry[channel]
		var part := PackedByteArray()
		var rest := PackedByteArray()
		var lo := 0
		var cursor := 0
		for i in ids.size():
			var end := ids[i]+1
			if i+1<ids.size() and ids[i+1]==end:continue
			var first := ids[lo]*stride
			if first>cursor:rest.append_array(raw.slice(cursor,first))
			cursor = end*stride
			part.append_array(raw.slice(first,cursor))
			lo=i+1
		rest.append_array(raw.slice(cursor))
		assert(rest.size()+part.size()==raw.size())
		geometry[channel]=rest
		if channel==2:panel[Mesh.ARRAY_COLOR]=part.to_color_array()
		else:panel[channel]=part.to_vector3_array()
	panel[Mesh.ARRAY_TEX_UV]=page[2]
	panel[Mesh.ARRAY_TEX_UV2]=page[3]
	meshes.append([panel,slot])
