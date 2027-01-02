extends RefCounted
# 把一节车厢的 glb 装好材质：装车厢.装(节点)。灯 0 到 1 用 RenderingServer.global_shader_parameter_set("train_lamp", x)
# Only the actual interior metals share the satin shader. The mirror
# also has metallic=1 in the GLB but must keep its own finish.
const ALLOYS={"brass":1,"brassd":2,"cu":3,"cop":3,"steel":4,"stl":4}
const 灯=["glow","glows","lamp","paper"]
const 布=["cream","linA","sheet","sea","linen","plas","nkA","nkB","sun","coral","rope","边","carpet","rug","tat","壁","壁2","纸"]
const 绒=["velT","velP","velG","curt","teal"]
const 木=["wal","walz","waly","ash","ashz","ashy","floor","rat","ratd"]
const 石=["marb","ivory","tile","milk","cel","clay","wht","terr","black","lac","水"]
static func 类(n:String)->int:
	if n in 灯:return 7
	if n in 布:return 2
	if n in 绒:return 3
	if n in 木:return 4
	if n in 石:return 5
	if n.begins_with("leaf") or n.begins_with("petal"):return 6
	if n=="sheer":return 8
	return 0
# 浅：第二列（浅木）用 true
# Low lamps in #740's interior models, in carriage-local metres.
static var reading=JSON.parse_string(FileAccess.get_file_as_string("res://terrain/sleeper/reading_lights.json"))

static func 装(根:Node, 浅:=false, 天:=Color(.80,.86,.95), 地:=Color(.55,.50,.48), car:=0)->void:
	var sh:Shader=load("res://terrain/sleeper/che.gdshader"); var 纱:Shader=load("res://terrain/sleeper/sha.gdshader"); var 有:={}
	var pool:=PackedVector4Array()
	if not 浅 and car>=0 and car<reading.size():
		for light in reading[car]:pool.append(Vector4(light[0],light[1],light[2],light[3]))
	var count=pool.size()
	pool.resize(12)
	for m in 根.find_children("*","MeshInstance3D",true,false):
		var 软:float=1.0 if m.name.begins_with("动_窗帘") or m.name.begins_with("动_叶子") or m.name.begins_with("动_束带") else 0.0
		for i in m.mesh.get_surface_count():
			var o=m.mesh.surface_get_material(i) as StandardMaterial3D
			if o==null:continue
			var n:String=o.resource_name.trim_prefix("p_").get_slice(".",0); var k:String=o.resource_name+str(软)
			if not 有.has(k):
				if n in ["glass","gls"]:
					var g:=StandardMaterial3D.new(); g.albedo_color=Color(.92,.97,.98,.07 if n=="glass" else .26); g.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA; g.roughness=.05; g.metallic_specular=.35; g.cull_mode=BaseMaterial3D.CULL_DISABLED; 有[k]=g
				else:
					var s:=ShaderMaterial.new(); s.shader=纱 if 类(n)==8 else sh; s.set_shader_parameter("car",car); s.set_shader_parameter("base",o.albedo_color); s.set_shader_parameter("kind",1 if o.metallic>.5 else 类(n)); s.set_shader_parameter("sway",软); s.set_shader_parameter("axis",1 if n in ["walz","ashz"] else (2 if n in ["waly","ashy"] else 0)); s.set_shader_parameter("grain",.025 if 浅 else .076); s.set_shader_parameter("fill",.80); s.set_shader_parameter("shade",Color(.80,.72,.70) if 浅 else Color(.67,.58,.68)); s.set_shader_parameter("sky",天); s.set_shader_parameter("ground",地)
					if o.metallic>.5:s.set_shader_parameter("alloy",ALLOYS.get(n,0))
					# Balance the evening bounce by fabric. Keep the imported weave and AO.
					if 类(n)!=8:
						if count>0:
							s.set_shader_parameter("read_count",count)
							s.set_shader_parameter("read_lights",pool)
						s.set_shader_parameter("oak_door",n=="walz")
						s.set_shader_parameter("lacquer",n=="lac")
						s.set_shader_parameter("nook",n in ["nkA","nkB"])
					if 浅:
						if n=="plas":s.set_shader_parameter("lining",true)
						if n=="paper":s.set_shader_parameter("lantern",true)
						if car==7 and n in ["壁","壁2"]:
							s.set_shader_parameter("partition",true)
							if n=="壁":s.set_shader_parameter("base",Color(.857,.751,.548))
							else:s.set_shader_parameter("base",Color(.661,.765,.605))
						elif car==7 and n=="paper":
							s.set_shader_parameter("base",Color(1.,.68,.28))
						elif car==7 and n=="leaf":s.set_shader_parameter("base",Color(.341,.55,.232))
						elif car==7 and n=="rug":s.set_shader_parameter("base",Color(1.,.99,.76))
						elif n=="tat":s.set_shader_parameter("base",Color(.625,.648,.48))
						elif n in ["ash","ashy","ashz"]:s.set_shader_parameter("base",Color(.802,.717,.49))
						elif car==9 and n=="nkA":s.set_shader_parameter("base",Color(.542,.711,.632))
						elif car==9 and n=="nkB":s.set_shader_parameter("base",Color(.92,.65,.48))
						elif n=="floor":s.set_shader_parameter("base",Color(.738,.593,.425))
						elif n=="sea":s.set_shader_parameter("base",Color(.34,.655,.565))
						elif n=="coral":s.set_shader_parameter("base",Color(.84,.50,.379))
					else:
						if n=="carpet":
							s.set_shader_parameter("base",Color(1.,.87,.73))
							s.set_shader_parameter("bounce",Vector3(.73,.48,.41))
							s.set_shader_parameter("pile",.32)
						elif n=="velT":
							s.set_shader_parameter("base",Color(.157,.31,.30))
							s.set_shader_parameter("bounce",Vector3(.31,.39,.34))
						elif n in ["curt","velP"]:
							s.set_shader_parameter("base",Color(.415,.198,.251))
							s.set_shader_parameter("bounce",Vector3(.28,.205,.18))
						elif n=="teal":
							s.set_shader_parameter("base",Color(.23,.385,.355))
							s.set_shader_parameter("bounce",Vector3(.84,.74,.69))
						elif n=="sheet" and car in [3,4,5]:
							s.set_shader_parameter("base",Color(.99,.81,.659))
						elif n=="linA":
							s.set_shader_parameter("bounce",Vector3(.56,.31,.135))
						elif n in 木 or n in 绒:
							s.set_shader_parameter("bounce",Vector3(.29,.235,.21))
					if o.albedo_texture:s.set_shader_parameter("tex",o.albedo_texture); s.set_shader_parameter("has_tex",true)
					有[k]=s
			m.set_surface_override_material(i,有[k])
