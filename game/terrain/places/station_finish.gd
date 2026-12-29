extends RefCounted
## Four layers shared by the twelve storefronts, in post-cut triangle order.
const MAP="res://terrain/places/station_finish.bin"
const FLAGS=(Mesh.ARRAY_CUSTOM_RGB_FLOAT<<Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT)|(Mesh.ARRAY_CUSTOM_RGB_FLOAT<<Mesh.ARRAY_FORMAT_CUSTOM1_SHIFT)
var streets:Dictionary
var spans:Dictionary
var file:FileAccess
var start:int
var maps:Texture2DArray

func _init():
	file=FileAccess.open(MAP,FileAccess.READ)
	var meta=JSON.parse_string(file.get_buffer(file.get_32()).get_string_from_utf8())
	spans=meta[0]
	streets=meta[1]
	start=file.get_position()
	var at=0
	for row in spans.values():at=maxi(at,int(row[0])+int(row[1]))
	file.seek(start+at)
	var stride=512*512*4
	var bytes=file.get_buffer(file.get_length()-file.get_position()).decompress(stride*6,FileAccess.COMPRESSION_DEFLATE)
	var layers=[]
	for i in 6:
		var layer=Image.create_from_data(512,512,false,Image.FORMAT_RGBA8,bytes.slice(i*stride,(i+1)*stride))
		layer.generate_mipmaps()
		layers.append(layer)
	maps=Texture2DArray.new()
	maps.create_from_images(layers)

func append(batch,offset,count):
	var block=spans.get(str(int(offset)))
	if not block or int(block[2])!=count:
		push_error("Rebake station finish after changing archive row "+str(offset))
		return
	file.seek(start+int(block[0]))
	var raw=file.get_buffer(int(block[1])).decompress(count*40,FileAccess.COMPRESSION_DEFLATE)
	var bounds=[0,8,16,28,40]
	for j in 4:
		batch[j+3].append_array(raw.slice(count*bounds[j],count*bounds[j+1]))

func apply(arr,batch):
	if batch[3].size()!=arr[Mesh.ARRAY_VERTEX].size()*8:return
	arr[Mesh.ARRAY_TEX_UV]=batch[3].to_vector2_array()
	arr[Mesh.ARRAY_TEX_UV2]=batch[4].to_vector2_array()
	arr[Mesh.ARRAY_CUSTOM0]=batch[5].to_float32_array()
	arr[Mesh.ARRAY_CUSTOM1]=batch[6].to_float32_array()
