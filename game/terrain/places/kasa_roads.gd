extends RefCounted
# Load on the same worker as each original Kasa street or parking chunk.
const DATA = "res://terrain/places/kasa_roads.bin"
var slot:int
var index:Dictionary
var paint:ShaderMaterial
var base:int
var heated
func reserve(materials:Array,world):
	slot=materials.size()
	paint=ShaderMaterial.new()
	paint.shader=preload("res://terrain/places/kasa_roads.gdshader")
	materials.append(paint)
	world.get_tree().process_frame.connect(sync.bind(world.mats[0]))

func sync(terrain):
	for key in [&"lightdir",&"world_tint",&"world_density",&"world_mist"]:
		var value=terrain.get_shader_parameter(key)
		if value!=null:paint.set_shader_parameter(key,value)

func take(source:String, offset:int, g:Array, batches:Dictionary)->bool:
	if not source in ["town/kasa/earth00.bin","town/kasa/streets00.bin"]:return false
	var f:FileAccess
	if index.is_empty():
		f=FileAccess.open(DATA,FileAccess.READ)
		index=JSON.parse_string(f.get_buffer(f.get_32()).get_string_from_utf8())
		base=f.get_position()
	var row=index[source].get(str(offset))
	if row==null:return false
	var count=int(row[3])
	if count*12!=g[0].size():
		push_error("Snow source topology changed at %s %s" % [source,offset])
		return false
	if not f:f=FileAccess.open(DATA,FileAccess.READ)
	f.seek(base+int(row[0]))
	var raw=f.get_buffer(int(row[1])).decompress(int(row[2]),FileAccess.COMPRESSION_DEFLATE)
	g[0]=raw.slice(0,count*12)
	if row[4]:return false
	if heated:
		if heated.record.is_valid():heated.record.call(source,offset,g)
		heated.sink(source,offset,g)
	if not batches.has(slot):
		batches[slot]=[PackedByteArray(),PackedByteArray(),PackedByteArray(),PackedByteArray(),PackedByteArray()]
	var b=batches[slot]
	for j in 3:b[j].append_array(g[j])
	b[3].append_array(raw.slice(count*12,count*20))
	b[4].append_array(raw.slice(count*20,count*28))
	var crest=(raw.size()-count*28)/24
	if crest>0:
		b[0].append_array(raw.slice(count*28,count*28+crest*12))
		b[1].append_array(raw.slice(count*28+crest*12))
		var white=PackedColorArray()
		white.resize(crest)
		white.fill(Color.WHITE)
		b[2].append_array(white.to_byte_array())
		var uv=PackedVector2Array()
		uv.resize(crest)
		b[3].append_array(uv.to_byte_array())
		uv.fill(Vector2(4,1))
		b[4].append_array(uv.to_byte_array())
	return true
