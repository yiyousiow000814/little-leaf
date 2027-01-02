extends RefCounted
## One immutable half-metre layer. The terrain vertex pass and foot probe
## sample identical metre vertices; tint keeps the half-metre detail.
const ORIGIN := Vector2i(21384,5820)
const LIMIT := Vector2i(22416,6810)
const SIZE := (LIMIT-ORIGIN)*2+Vector2i.ONE
var pixels := PackedByteArray()

func install(material:ShaderMaterial):
	var blob := FileAccess.get_file_as_bytes("res://terrain/places/kasa_snow.bin")
	pixels = blob.decompress(2*SIZE.x*SIZE.y, FileAccess.COMPRESSION_DEFLATE)
	assert(pixels.size()==2*SIZE.x*SIZE.y)
	var mask:=Image.create_from_data(SIZE.x,SIZE.y,false,Image.FORMAT_RG8,pixels)
	material.set_shader_parameter("kasa_snow", ImageTexture.create_from_image(mask))

func depth(x:float,z:float)->float:
	if x<=ORIGIN.x or x>=LIMIT.x or z<=ORIGIN.y or z>=LIMIT.y or pixels.is_empty():return 0.
	x-=ORIGIN.x
	z-=ORIGIN.y
	var i:=floori(x)
	var j:=floori(z)
	var u:=x-i
	var v:=z-j
	var a:=(j*SIZE.x+i)*4
	var b:=a+4
	var c:=a+SIZE.x*4
	if u+v<=1.:
		return .005*(pixels[a]*(1.-u-v)+pixels[b]*u+pixels[c]*v)
	return .005*(pixels[c+4]*(u+v-1.)+pixels[b]*(1.-v)+pixels[c]*(1.-u))
