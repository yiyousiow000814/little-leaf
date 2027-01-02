extends RefCounted
## Material rules supplied with #740 b88a68fa. Each bank owns its textures.
var LIFT := []
var cache := {}
var paper: ImageTexture
const SHADERS = {
	"glass": preload("res://terrain/petals/district/glass.gdshader"),
	"glow2": preload("res://terrain/petals/v3/glow2.gdshader"),
	"glow2_legacy": preload("res://terrain/petals/district/glow2.gdshader"),
	"glow3": preload("res://terrain/petals/district/glow3.gdshader"),
	"light": preload("res://terrain/petals/v3/light.gdshader"),
	"light_legacy": preload("res://terrain/petals/district/light.gdshader"),
	"sprout": preload("res://terrain/petals/v3/sprout.gdshader"),
	"paper": preload("res://terrain/petals/district/paper.gdshader"),
	"pierced": preload("res://terrain/petals/district/pierced.gdshader"),
	"shaft": preload("res://terrain/petals/district/shaft.gdshader"),
	"b20_stuff": preload("res://terrain/petals/district/b20_stuff.gdshader"),
	"stuff": preload("res://terrain/petals/district/stuff.gdshader"),
}

func _init():
	var image = Image.new()
	image.load_png_from_buffer(FileAccess.get_file_as_bytes("res://terrain/petals/district/paper.bin"))
	image.generate_mipmaps()
	paper = ImageTexture.create_from_image(image)

func sh(n: String, params := {}) -> ShaderMaterial:
	var material = ShaderMaterial.new()
	material.shader = SHADERS[n]
	for k in params:material.set_shader_parameter(k,params[k])
	return material

func grain() -> Texture2D:
	if not cache.has("_g"):
		var f := FastNoiseLite.new(); f.frequency = .03; var i := f.get_seamless_image(128,128); i.generate_mipmaps(); cache["_g"] = ImageTexture.create_from_image(i)
	return cache["_g"]
func col(c: String) -> Color: return Color(c)
static func star_core() -> Dictionary:
	return {melt=1.,heart=Vector3(1.50,1.24,.86),edge=Vector3(1.12,.82,.48)}

func stuff(place: String, n: String) -> Material:
	# B19 v4. These values are linear. The light shader defaults to the village pair.
	if n=="光_芯" and place.get_slice("_",0) in ["小村子","樱花小镇","热带岛屿"]:
		return sh("light",{hue=col("ffe9bf"),power=1.9,melt=1.})
	if n=="光_槽" and place.begins_with("雾泉乡_"):
		return sh("light",{hue=col("ffd79a"),power=1.7,melt=1.,heart=Vector3(1.36,.94,.48),edge=Vector3(1.10,.60,.22)})
	if n in ["光_白","光_背"] and place.begins_with("星川_"):
		var core:=star_core()
		core.merge({hue=col("ffe9c6"),power=1.75 if n=="光_白" else 1.1})
		return sh("light",core)
	# Two exact boundary duplicates retain the original White Crane-low glass.
	if place=="b19_hold:白鹤城_大街" and n=="光_月": return sh("glow2_legacy",{kind=3,fibre=grain(),power=1.})
	# B20 holds retain their previous glass, including the shared light shader.
	if place.begins_with("沙漠绿洲") and n=="光_芯": return sh("light_legacy",{hue=col("ffe9bf"),power=1.9})
	if place.begins_with("小叶") and n=="铁": return sh("stuff",{kind=1,base=col("2c5a40"),dark=col("142c24"),wash=col("ffe08c"),sky=col("8fa8e8")})
	if place.begins_with("小叶") and n=="光_叶": return sh("sprout",{kind=0,fibre=grain(),power=1.5 if place.ends_with("墙上") else 1.})
	if place.begins_with("小叶") and n=="光_滴": return sh("sprout",{kind=1,fibre=grain()})
	if place.begins_with("森林") and n=="木": return sh("stuff",{kind=3,base=col("8a5a38"),dark=col("4a2e20"),wash=col("ffb04c"),sky=col("7f8ad8")})
	if place.begins_with("小村子") and n=="木": return sh("stuff",{kind=3,base=col("a07a58"),dark=col("5e4436"),wash=col("ffa858"),sky=col("7f8ad8")})
	if place.begins_with("红") and n=="石": return sh("stuff",{kind=5,base=col("a8705a"),dark=col("6a4038"),wash=col("ffb060"),sky=col("8d86d0")})
	match n:
		"金属": return sh("stuff",{kind=6,base=col("b9b2a8"),dark=col("6c6c78"),wash=col("ffe6c4"),sky=col("8fa8e8")})
		"铁": return sh("stuff",{kind=1,base=col("2f5a5c"),dark=col("163238"),wash=col("ffc27a"),sky=col("7f9ce0")})
		"铜": return sh("stuff",{kind=2,base=col("c79a55"),dark=col("7a5430"),wash=col("ffc27a"),sky=col("b7b0dc")})
		"木": return sh("stuff",{kind=3,base=col("6a4632"),dark=col("35221c"),wash=col("ff9d50"),sky=col("7f8ad8")})
		"瓦": return sh("stuff",{kind=4,base=col("5c6078"),dark=col("2f3246"),wash=col("ff9d50"),sky=col("a99be0")})
		"石": return sh("stuff",{kind=5,base=col("a39f9c"),dark=col("6d6a72"),wash=col("ffb870"),sky=col("8f98d8")})
		"陶": return sh("stuff",{kind=0,base=col("d97a58"),dark=col("b85f47"),wash=col("ffb060"),sky=col("8d86d0"),through=.45 if place.ends_with("墙上") else .75})
		"漆白": return sh("stuff",{kind=7,base=col("e9e6dc"),dark=col("9ba4b8"),wash=col("ffd9a0"),sky=col("8fa8e8")})
		"漆蓝": return sh("stuff",{kind=7,base=col("2f77a6"),dark=col("1d4468"),wash=col("ffd9a0"),sky=col("8fa8e8")})
		"竹": return sh("stuff",{kind=10,base=col("b99a52"),dark=col("6f5a34"),wash=col("ffb860"),sky=col("8f9ae0")})
		"绳": return sh("stuff",{kind=11,base=col("c0986a"),dark=col("7a5a40"),wash=col("ffb860"),sky=col("8f9ae0")})
		"草": return sh("stuff",{kind=11,base=col("cfa864"),dark=col("80603c"),wash=col("ffae58"),sky=col("8f9ae0")})
		"河石": return sh("stuff",{kind=12,base=col("8f959c"),dark=col("555c6c"),wash=col("ffb45e"),sky=col("9fb2ea")})
		"黑石": return sh("stuff",{kind=5,base=col("57535a"),dark=col("302e3a"),wash=col("ffb870"),sky=col("8f98d8")})
		"木漆": return sh("stuff",{kind=3,base=col("5a3430"),dark=col("2c1c20"),wash=col("ffb088"),sky=col("7f8ad8")})
		"漆朱": return sh("stuff",{kind=7,base=col("c4453a"),dark=col("702832"),wash=col("ffb088"),sky=col("8fa8e8")})
		"铁钉": return sh("stuff",{kind=1,base=col("3a383c"),dark=col("1b1a20"),wash=col("ffbe70"),sky=col("8f98d8")})
		"光_帆": return sh("glow2",{kind=8,fibre=grain()})
		"光_贝": return sh("glow2",{kind=9,fibre=grain()})
		"光_伞": return sh("glow2",{kind=10,fibre=grain()})
		"光_纸筒": return sh("glow2",{kind=13,fibre=grain()})
		"光_穗": return sh("glow2",{kind=11,fibre=grain()})
		"穗杆": return sh("stuff",{kind=2,base=col("a8834a"),dark=col("5e4630"),wash=col("ffb860"),sky=col("8f9ae0")})
		"青瓷": return sh("stuff",{kind=7,base=col("8fb8ac"),dark=col("4e7470"),wash=col("ffc27a"),sky=col("9fb2ea")})
		"铆铁": return sh("stuff",{kind=1,base=col("6e3430"),dark=col("341d24"),wash=col("ffc27a"),sky=col("8f98d8")})
		"光_拱": return sh("glow2",{kind=12,fibre=grain()})
		"旧铁": return sh("stuff",{kind=1,base=col("4a4648"),dark=col("211f26"),wash=col("ffbe70"),sky=col("8f98d8")})
		"劈木": return sh("stuff",{kind=8,base=col("c98f56"),dark=col("8a5634"),wash=col("ff9a3e"),sky=col("7f8ad8")})
		"树皮": return sh("stuff",{kind=9,base=col("7a4c38"),dark=col("3f2a2a"),wash=col("ff9d50"),sky=col("8f9ae0")})
		"白石": return sh("stuff",{kind=5,base=col("e4e2e6"),dark=col("9a9cb8"),wash=col("ffe6c4"),sky=col("9fb2ea")})
		"砂岩": return sh("stuff",{kind=5,base=col("d8a878"),dark=col("94684e"),wash=col("ffb870"),sky=col("8f98d8")})
		"土": return sh("b20_stuff",{kind=13,base=col("dda566"),dark=col("93633c"),wash=col("ffbe72"),sky=col("8f98d8")})
		"旧木": return sh("stuff",{kind=3,base=col("8a6546"),dark=col("4a3426"),wash=col("ffb060"),sky=col("7f8ad8")})
		"瓷砖甲": return sh("b20_stuff",{kind=14,base=col("2f8f8a"),dark=col("175058"),wash=col("ffd9a0"),sky=col("9fc8f0")})
		"瓷砖乙": return sh("b20_stuff",{kind=14,base=col("3aa59a"),dark=col("1c6064"),wash=col("ffd9a0"),sky=col("9fc8f0")})
		"瓷砖丙": return sh("b20_stuff",{kind=14,base=col("287f88"),dark=col("144656"),wash=col("ffd9a0"),sky=col("9fc8f0")})
		"光_井": return sh("shaft",{fibre=grain()})
		"镂铜": return sh("pierced",{fibre=grain(),n=9. if place.ends_with("墙上") else 11.})
		"光_灯罩": return sh("glow3",{kind=4,fibre=grain()})
		"光_焰": return sh("glow2",{kind=5,fibre=grain()})
		"光_云": return sh("glow2",{kind=6,fibre=grain()})
		"光_炭": return sh("glow2",{kind=7,fibre=grain()})
		"黑铁": return sh("stuff",{kind=1,base=col("2b2d34"),dark=col("15161c"),wash=col("ffe6c4"),sky=col("8fa8e8")})
		"光_叶": return sh("glow2",{kind=0,fibre=grain(),power=1.5 if place.ends_with("墙上") else 1.})
		"光_透镜": return sh("glow2",{kind=1,fibre=grain()})
		"光_蜜": return sh("glow2",{kind=2,fibre=grain()})
		"光_月": return sh("glow2",{kind=3,fibre=grain(),power=1.45 if place.ends_with("墙上") else 1.})
		"光_白": return sh("light",{hue=col("ffe9c6"),power=1.75})
		"光_芯": return sh("light",{hue=col("ffe9bf"),power=1.9})
		"光_背": return sh("light",{hue=col("ffe9c6"),power=1.1})
		"光_缝": return sh("light",{hue=col("ffa447"),power=1.25,glass=col("e8a65c")})
		"光_槽": return sh("light",{hue=col("ffd79a"),power=1.7})
		"光_纸": return sh("paper",{span=2.4+(LIFT[2] if LIFT.size() else 0.),wall=place.ends_with("檐下"),leaves=paper,fibre=grain()})
		"光_玻璃":
			var b: Array[Vector4] = [Vector4(0,3.46,0,1.12)]
			if place.ends_with("墙上"): b = [Vector4(0,.03,.225,.92)]
			else: for i in 3: var t := TAU*i/3.+PI/6.; b.append(Vector4(.43*sin(t),3.20,.43*cos(t),.86))
			for i in b.size():
				if LIFT.size(): var v := lifted(Vector3(b[i].x,b[i].y,b[i].z)); b[i] = Vector4(v.x,v.y,v.z,b[i].w*LIFT[3])
			return sh("glass",{buds=b,fibre=grain()})
	push_error("Unmapped street material "+place+" "+n)
	return StandardMaterial3D.new()
func lifted(v: Vector3) -> Vector3: # the same change that raise.py made to the model
	if LIFT.is_empty(): return v
	var a: float = LIFT[0]; var b: float = LIFT[1]; var t := clampf((v.y-a)/(b-a),0.,1.); var k: float = lerpf(1.,LIFT[3],t*t*(3.-2.*t))
	return Vector3(v.x*k,v.y if v.y<a else (a+(v.y-a)*(1.+LIFT[2]/(b-a)) if v.y<b else b+LIFT[2]+(v.y-b)*LIFT[3]),v.z*k)
