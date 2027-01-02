extends RefCounted
## Builds one of the four new lamps from its glb. DIR = folder with glb, shaders and pictures.
static var DIR := OS.get_environment("LAMP4")   # 改成这个文件夹在你那边的路径
static var cache := {}
static var SUB := "模型"   # 远的用 "模型/远"
static var LIFT := []
static func tex(n: String, mip := true) -> ImageTexture:
	if not cache.has(n):
		var i := Image.load_from_file(DIR+"/"+n); if mip: i.generate_mipmaps()
		cache[n] = ImageTexture.create_from_image(i)
	return cache[n]
static func sh(n: String, p := {}) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	if not cache.has(n): var s := Shader.new(); s.code = FileAccess.get_file_as_string(DIR+"/sh/"+n+".gdshader"); cache[n] = s
	m.shader = cache[n]
	for k in p: m.set_shader_parameter(k,p[k])
	return m
static func grain() -> Texture2D:
	if not cache.has("_g"):
		var f := FastNoiseLite.new(); f.frequency = .03; var i := f.get_seamless_image(128,128); i.generate_mipmaps(); cache["_g"] = ImageTexture.create_from_image(i)
	return cache["_g"]
static func col(c: String) -> Color: return Color(c)
static func stuff(place: String, n: String) -> Material:
	if place.begins_with("小叶") and n=="铁": return sh("stuff",{kind=1,base=col("2c5a40"),dark=col("142c24"),wash=col("ffe08c"),sky=col("8fa8e8")})
	if place.begins_with("小叶") and n=="光_叶": return sh("sprout",{kind=0,fibre=grain(),power=1.5 if place.ends_with("墙上") else 1.})
	if place.begins_with("小叶") and n=="光_滴": return sh("sprout",{kind=1,fibre=grain()})
	if place.begins_with("森林") and n=="木": return sh("stuff",{kind=3,base=col("8a5a38"),dark=col("4a2e20"),wash=col("ffb04c"),sky=col("7f8ad8")})
	if n=="光_芯" and (place.begins_with("小村子") or place.begins_with("樱花") or place.begins_with("热带")): return sh("light",{hue=col("ffe9bf"),power=1.9,melt=1.,heart=Vector3(1.62,1.24,.74),edge=Vector3(1.22,.76,.32)})
	if n=="光_槽" and place.begins_with("雾泉"): return sh("light",{hue=col("ffd79a"),power=1.7,melt=1.,heart=Vector3(1.36,.94,.48),edge=Vector3(1.10,.60,.22)})
	if n=="光_白" and place.begins_with("星川"): return sh("light",{hue=col("ffe9c6"),power=1.75,melt=1.,heart=Vector3(1.50,1.24,.86),edge=Vector3(1.12,.82,.48)})
	if n=="光_背" and place.begins_with("星川"): return sh("light",{hue=col("ffe9c6"),power=1.1,melt=1.,heart=Vector3(1.50,1.24,.86),edge=Vector3(1.12,.82,.48)})
	if place.begins_with("小村子") and n=="木": return sh("stuff",{kind=3,base=col("a07a58"),dark=col("5e4436"),wash=col("ffa858"),sky=col("7f8ad8")})
	if place.begins_with("红") and n=="石": return sh("stuff",{kind=5,base=col("a8705a"),dark=col("6a4038"),wash=col("ffb060"),sky=col("8d86d0")})
	match n:
		"金属": return sh("stuff",{kind=6,base=col("b9b2a8"),dark=col("6c6c78"),wash=col("ffe6c4"),sky=col("8fa8e8")})
		"铁": return sh("stuff",{kind=1,base=col("2f5a5c"),dark=col("163238"),wash=col("ffc27a"),sky=col("7f9ce0")})
		"铜": return sh("stuff",{kind=2,base=col("c79a55"),dark=col("7a5430"),wash=col("ffc27a"),sky=col("b7b0dc")})
		"木": return sh("stuff",{kind=3,base=col("6a4632"),dark=col("35221c"),wash=col("ff9d50"),sky=col("7f8ad8")})
		"瓦": return sh("stuff",{kind=4,base=col("5c6078"),dark=col("2f3246"),wash=col("ff9d50"),sky=col("a99be0")})
		"石": return sh("stuff",{kind=5,base=col("a39f9c"),dark=col("6d6a72"),wash=col("ffb870"),sky=col("8f98d8")})
		"陶": return sh("stuff",{kind=0,base=col("d97a58"),dark=col("b85f47"),wash=col("ffb060"),sky=col("8d86d0"),through=.45 if place.ends_with("墙上") else .75})   # 灯光透过陶壁多少，0 是不透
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
		"土": return sh("stuff",{kind=13,base=col("dda566"),dark=col("93633c"),wash=col("ffbe72"),sky=col("8f98d8")})
		"旧木": return sh("stuff",{kind=3,base=col("8a6546"),dark=col("4a3426"),wash=col("ffb060"),sky=col("7f8ad8")})
		"瓷砖甲": return sh("stuff",{kind=14,base=col("2f8f8a"),dark=col("175058"),wash=col("ffd9a0"),sky=col("9fc8f0")})
		"瓷砖乙": return sh("stuff",{kind=14,base=col("3aa59a"),dark=col("1c6064"),wash=col("ffd9a0"),sky=col("9fc8f0")})
		"瓷砖丙": return sh("stuff",{kind=14,base=col("287f88"),dark=col("144656"),wash=col("ffd9a0"),sky=col("9fc8f0")})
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
		"光_纸": return sh("paper",{span=2.4+(LIFT[2] if LIFT.size() else 0.),wall=place.ends_with("檐下"),leaves=tex("paper.png"),fibre=grain()})
		"光_玻璃":
			var b: Array[Vector4] = [Vector4(0,3.46,0,1.12)]
			if place.ends_with("墙上"): b = [Vector4(0,.03,.225,.92)]
			else: for i in 3: var t := TAU*i/3.+PI/6.; b.append(Vector4(.43*sin(t),3.20,.43*cos(t),.86))
			for i in b.size():
				if LIFT.size(): var v := lifted(Vector3(b[i].x,b[i].y,b[i].z)); b[i] = Vector4(v.x,v.y,v.z,b[i].w*LIFT[3])
			return sh("glass",{buds=b,fibre=grain()})
	return StandardMaterial3D.new()
static func lifted(v: Vector3) -> Vector3: # the same change that raise.py made to the model
	if LIFT.is_empty(): return v
	var a: float = LIFT[0]; var b: float = LIFT[1]; var t := clampf((v.y-a)/(b-a),0.,1.); var k: float = lerpf(1.,LIFT[3],t*t*(3.-2.*t))
	return Vector3(v.x*k,v.y if v.y<a else (a+(v.y-a)*(1.+LIFT[2]/(b-a)) if v.y<b else b+LIFT[2]+(v.y-b)*LIFT[3]),v.z*k)
static func make(full: String, lights := true, black := false) -> Node3D:
	var place := full.trim_suffix("_高").trim_suffix("_低"); var raw := FileAccess.get_file_as_bytes(DIR+"/"+SUB+"/"+full+".glb"); var j = JSON.parse_string(raw.slice(20,20+raw.decode_u32(12)).get_string_from_utf8()); LIFT = []
	for n in j.nodes:
		if n.has("extras") and n.extras.has("lift"): LIFT = n.extras.lift
	var d := GLTFDocument.new(); var st := GLTFState.new(); d.append_from_file(DIR+"/"+SUB+"/"+full+".glb",st)
	var o: Node3D = d.generate_scene(st)
	for c in o.find_children("*","ImporterMeshInstance3D",true,false)+o.find_children("*","MeshInstance3D",true,false):
		for s in c.mesh.get_surface_count():
			var n: String = c.mesh.surface_get_material(s).resource_name
			if black: var k := StandardMaterial3D.new(); k.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; k.albedo_color = Color("15171d"); k.cull_mode = BaseMaterial3D.CULL_DISABLED; c.mesh.surface_set_material(s,k)
			else: c.mesh.surface_set_material(s,stuff(place,n))
		c.layers = 2
		c.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if black: return o
	var H := {"星川_步行街":[],"灯河港_街上":[[Vector3(0,3.72,0),"ffb868",.34,Vector2(2.6,2.6)]],"枫林城_大街":[[Vector3(0,1.6,0),"ff9a48",.26,Vector2(2.2,3.6)]],"星川_墙上":[],"灯河港_墙上":[[Vector3(0,.25,.25),"ffb868",.25,Vector2(1.5,1.5)]],"枫林城_巷子檐下":[[Vector3(0,0,.2),"ff9a48",.18,Vector2(1.3,1.8)]],"红岩村_墙上":[[Vector3(0,.3,.15),"ff9a48",.2,Vector2(1.4,1.4)]],"红岩村_路边":[[Vector3(0,.8,0),"ff7a3c",.22,Vector2(2.2,2.6)]]}
	for k in {"小叶镇_大街":[[Vector3(0,3.42,0),"ffd890",.22,Vector2(2.2,2.2)]],"海边小镇_大街和海边":[[Vector3(0,3.27,0),"ffc880",.34,Vector2(2.6,2.2)]],"森林小镇_街上":[[Vector3(0,3.0,0),"ff9e3c",.26,Vector2(2.2,2.4)]],"白鹤城_大街":[[Vector3(0,2.85,0),"fff0d8",.10,Vector2(2.2,2.2)]],"小叶镇_墙上":[],"海边小镇_巷子墙上":[[Vector3(0,.05,.2),"ffc880",.2,Vector2(1.4,1.4)]],"森林小镇_廊子和巷子":[[Vector3(0,0,.1),"ff9e3c",.18,Vector2(1.3,1.4)]],"白鹤城_墙上":[]}: H[k] = {"小叶镇_大街":[[Vector3(0,3.42,0),"ffd890",.22,Vector2(2.2,2.2)]],"海边小镇_大街和海边":[[Vector3(0,3.27,0),"ffc880",.34,Vector2(2.6,2.2)]],"森林小镇_街上":[[Vector3(0,3.0,0),"ff9e3c",.26,Vector2(2.2,2.4)]],"白鹤城_大街":[[Vector3(0,2.85,0),"fff0d8",.10,Vector2(2.2,2.2)]]}.get(k,[])
	H.merge({"旧城区_大街":[[Vector3(0,3.0,.03),"ffb868",.26,Vector2(2.4,2.2)]],"雪山村庄_大街":[[Vector3(0,2.7,0),"ff8c3a",.26,Vector2(2.2,2.4)]],"云端城市_街和台阶":[[Vector3(0,3.12,0),"ffe6c4",.14,Vector2(2.8,2.4)]],"雾泉乡_坡上":[[Vector3(0,3.0 if full.ends_with("低") else 4.1,0),"ffb868",.22,Vector2(2.,2.2)]],"雪笠村_村口和路口":[[Vector3(0,1.5,.1),"ffa850",.15,Vector2(2.,2.)]],"鹿鸣原_街上":[[Vector3(0,2.4,0),"ffb868",.16,Vector2(2.8,1.8)]],"千层湾_梯田路和街上":[[Vector3(0,2.75,0),"ffb868",.20,Vector2(2.,2.6)]],"长桥镇_大街":[[Vector3(0,3.1,0),"ffc078",.18,Vector2(2.8,1.8)]],"热带岛屿_路边":[[Vector3(0,2.75,0),"ffb060",.22,Vector2(2.4,2.4)]],"贝壳岛_路边":[[Vector3(0,3.0,0),"e6c8ff",.18,Vector2(2.2,2.6)]],"樱花小镇_大街":[[Vector3(0,2.85,.06),"ffb8a0",.20,Vector2(2.6,2.)]],"小村子_路口和村口":[[Vector3(0,2.4,0),"ffb868",.24,Vector2(1.9,1.9)]],"沙漠绿洲_大街":[[Vector3(0,2.75,0),"ffaa50",.17,Vector2(2.6,2.4)]]})
	for h in H.get(place,[]):
		var q := MeshInstance3D.new(); var m := QuadMesh.new(); m.size = Vector2.ONE; q.mesh = m; q.position = lifted(h[0]); q.material_override = sh("halo",{hue=col(h[1]),power=h[2],size=h[3]*(LIFT[3] if LIFT.size() else 1.)}); q.custom_aabb = AABB(-Vector3.ONE*3,Vector3.ONE*6); o.add_child(q)
	if lights:
		for n in j.nodes:
			if not n.has("extras") or not n.extras.has("p"): continue
			var e = n.extras; var l := OmniLight3D.new(); l.position = Vector3(e.p[0],e.p[1],e.p[2]); l.light_color = Color(e.c); l.light_energy = e.e; l.omni_range = e.r; l.omni_attenuation = 1.15; l.light_specular = .3; l.light_cull_mask = 1 if place.begins_with("红") or place.begins_with("云端") or place.begins_with("樱花") or place.begins_with("长桥") or place.begins_with("雾泉") or place.begins_with("雪笠") or place.begins_with("千层") or place.begins_with("贝壳") or place.begins_with("小村子") else 0xFFFFF
			if place.begins_with("沙漠") and e.e!=.4: l.light_projector = tex("slit.png"); l.shadow_enabled = true; l.light_energy *= 1.35
			if place.begins_with("枫"): l.light_projector = tex("cast.png"); l.shadow_enabled = true; l.light_energy *= 1.25
			o.add_child(l)
	return o
